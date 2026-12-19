#!/usr/bin/env python3
"""engine/assets.py — fetch fresh, real assets for a reel and show them on one contact sheet.

    python engine/assets.py <slug> [--article URL] [--logo "Company name" …] [--photo "commons search" …]
                                   [--person "Name" …] [--cutout ID …] [--headline-from news/inbox/<slug>/01.jpg]

Inputs are saved to studio/reels/<slug>/assets.json (the director may write that file directly), then:
  logos     Wikipedia → Wikidata P154 (logo image) on Commons, SVG preferred; else the company site's SVG logo.
            Must be SVG or ≥ 800 px.
  photos    Wikimedia Commons search (--photo), a person's Wikidata P18 image (--person), or a press photo URL the
            director found (--photo-url id=URL). Short side ≥ 1200 px.
            Never a photo another reel already used (studio/asset-ledger.json, perceptual hash).
  cutout    rembg background removal + the launch treatment (trimmed cutout, soft shadow; the engine animates the
            sheen through <id>-mask.png).
  headline  Playwright opens the article, clears overlays, crops the headline + standfirst at 2×, and records the
            first headline line as the highlight rect (→ HeadlineProof props).
Writes assets/sources.json (URL, licence, size, hashes for every file) and assets/contact.jpg.
Any failure is named and the exit code is 1. Nothing is ever replaced by a placeholder.
"""
import argparse, hashlib, html, io, json, re, sys, time, urllib.parse, urllib.request
from datetime import datetime, timezone
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parent.parent
LEDGER = ROOT / "studio/asset-ledger.json"
FONT = ROOT / "engine/runtime/fonts/Inter-Variable.woff2"
UA = "RupeeMagazineStudio/1.0 (+https://github.com/Arcbha/rm-inbox)"
LOGO_MIN, PHOTO_MIN = 800, 1200
PHASH_SAME = 8          # Hamming distance at or below which two photos count as the same picture


class Fail(Exception):
    pass


# ------------------------------------------------------------------ http
WAITED = [0.0]          # total seconds spent obeying Retry-After this run
MAX_WAIT = 60


# press sites (newsrooms, leadership pages) refuse unknown agents; Wikimedia asks for a descriptive one — so the
# descriptive UA goes first everywhere, and a browser UA is the fallback only off Wikimedia
BROWSER_UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"


def get(url, binary=True, tries=3):
    wiki = re.search(r"(wikimedia|wikipedia|wikidata)\.org$", urllib.parse.urlparse(url).netloc or "")
    for i in range(tries):
        ua = UA if (wiki or i == 0) else BROWSER_UA
        req = urllib.request.Request(url, headers={"User-Agent": ua, "Accept": "*/*"})
        try:
            with urllib.request.urlopen(req, timeout=40) as r:
                b = r.read()
                return b if binary else b.decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            ra = int(e.headers.get("Retry-After") or 5 * (i + 1)) if e.code in (429, 503) else 0
            if ra and i < tries - 1 and WAITED[0] + ra <= MAX_WAIT:
                WAITED[0] += ra; time.sleep(ra); continue
            if e.code in (401, 403) and not wiki and i < tries - 1:
                continue                                   # retry with the browser UA
            if e.code == 429:
                raise Fail(f"{urllib.parse.urlparse(url).netloc} is rate-limiting this machine (HTTP 429, retry after {ra}s) — run again in a few minutes") from None
            raise Fail(f"{url} → HTTP {e.code}") from None
        except (urllib.error.URLError, TimeoutError, OSError, __import__("http.client").client.HTTPException) as e:  # incl. dropped connections
            if i < tries - 1:
                time.sleep(3 * (i + 1)); continue
            raise Fail(f"{url} → {getattr(e, 'reason', e)}") from None


def jget(url):
    return json.loads(get(url, binary=False))


def commons_url(filename, width=None):
    """Direct upload.wikimedia.org URL (no API call). width → a standard thumbnail, which Wikimedia prefers bots use."""
    name = filename.replace(" ", "_")
    h = hashlib.md5(name.encode()).hexdigest()
    if width:
        return f"https://upload.wikimedia.org/wikipedia/commons/thumb/{h[0]}/{h[:2]}/{urllib.parse.quote(name)}/{width}px-{urllib.parse.quote(name)}"
    return f"https://upload.wikimedia.org/wikipedia/commons/{h[0]}/{h[:2]}/{urllib.parse.quote(name)}"


def commons_licence(filename):
    try:
        raw = get(f"https://commons.wikimedia.org/w/index.php?title=File:{urllib.parse.quote(filename.replace(' ', '_'))}&action=raw", binary=False, tries=1)
    except Fail:
        return {"licence": "see file page", "author": ""}
    lic = re.findall(r"\{\{\s*((?:PD|CC|cc|GFDL|Self|self|Attribution|FAL|Trademarked)[^|}]*)", raw)
    auth = re.search(r"\|\s*[Aa]uthor\s*=\s*(.+)", raw)
    return {"licence": ", ".join(dict.fromkeys(x.strip() for x in lic)) or "see file page", "author": re.sub(r"\[\[|\]\]|\{\{|\}\}", "", auth.group(1)).strip()[:120] if auth else ""}


def slugify(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")[:40]


# ------------------------------------------------------------------ wikidata
def wiki_entity(name):
    """name → (wikidata entity dict, wikipedia page title)"""
    s = jget(f"https://api.wikimedia.org/core/v1/wikipedia/en/search/page?q={urllib.parse.quote(name)}&limit=3")
    if not s.get("pages"):
        raise Fail(f"'{name}': no Wikipedia page found")
    key = s["pages"][0]["key"]
    summ = jget(f"https://en.wikipedia.org/api/rest_v1/page/summary/{urllib.parse.quote(key)}")
    q = summ.get("wikibase_item")
    if not q:
        raise Fail(f"'{name}': Wikipedia page {key} has no Wikidata item")
    ent = jget(f"https://www.wikidata.org/wiki/Special:EntityData/{q}.json")["entities"][q]
    return ent, key, summ


def claim_values(ent, prop):
    return [c["mainsnak"]["datavalue"]["value"] for c in ent.get("claims", {}).get(prop, []) if "datavalue" in c["mainsnak"]]


# ------------------------------------------------------------------ images
def dhash(im, n=8):
    g = im.convert("L").resize((n + 1, n), Image.LANCZOS)
    px = list(g.get_flattened_data()) if hasattr(g, 'get_flattened_data') else list(g.getdata())
    bits = 0
    for r in range(n):
        for c in range(n):
            bits = (bits << 1) | (px[r * (n + 1) + c] > px[r * (n + 1) + c + 1])
    return f"{bits:016x}"


def hamming(a, b):
    return bin(int(a, 16) ^ int(b, 16)).count("1")


def launch(p):
    """sync Playwright launch; falls back to the machine's Chromium when Playwright's own revision is missing (cloud sessions)"""
    try:
        return p.chromium.launch()
    except Exception:  # noqa: BLE001
        import glob, os
        for exe in sorted(glob.glob("/opt/pw-browsers/chromium-*/chrome-linux*/chrome")) + [os.environ.get("STUDIO_CHROME", "")]:
            if exe and Path(exe).exists():
                return p.chromium.launch(executable_path=exe, args=["--no-sandbox"])
        raise


def raster_svg(svg_path, png_path, width=1600):
    from playwright.sync_api import sync_playwright
    svg = svg_path.read_text(errors="replace")
    with sync_playwright() as p:
        b = launch(p)
        pg = b.new_page(viewport={"width": width, "height": width})
        pg.set_content(f"<html><body style='margin:0;background:transparent'><img id=i src='data:image/svg+xml;base64,{__import__('base64').b64encode(svg.encode()).decode()}' style='width:{width}px;height:auto;display:block'></body></html>")
        pg.wait_for_function("document.getElementById('i').complete")
        box = pg.eval_on_selector("#i", "e => [e.naturalWidth, e.naturalHeight, e.getBoundingClientRect().height]")
        if not box[2]:
            b.close(); raise Fail(f"{svg_path.name}: SVG does not render")
        pg.set_viewport_size({"width": width, "height": max(1, int(box[2]))})
        pg.locator("#i").screenshot(path=str(png_path), omit_background=True)
        b.close()


def cutout(src, out_cut, out_mask, out_launch):
    from rembg import new_session, remove
    im = Image.open(src).convert("RGB")
    im.thumbnail((2000, 2000))               # plenty for a 1080-wide frame; keeps rembg fast
    rgba = remove(im, session=new_session("isnet-general-use"), post_process_mask=True)  # crisp, solid mask
    a = rgba.getchannel("A")
    bbox = a.point(lambda v: 255 if v > 24 else 0).getbbox()
    if not bbox:
        raise Fail(f"{src.name}: background removal found no subject")
    rgba = rgba.crop(bbox)
    rgba.save(out_cut)
    rgba.getchannel("A").save(out_mask)
    # launch treatment: transparent canvas, soft shadow (0 4% 5% rgba(10,20,60,.35) — the chip's drop shadow), subject on top
    w, h = rgba.size
    pad = int(max(w, h) * 0.14)
    can = Image.new("RGBA", (w + 2 * pad, h + 2 * pad), (0, 0, 0, 0))
    sh_a = Image.new("L", can.size, 0)
    sh_a.paste(rgba.getchannel("A"), (pad, pad + int(h * 0.04)))
    sh_a = sh_a.filter(ImageFilter.GaussianBlur(max(4, h * 0.05))).point(lambda v: int(v * .35))
    can.paste(Image.new("RGBA", can.size, (10, 20, 60, 255)), (0, 0), sh_a)
    can.alpha_composite(rgba, (pad, pad))
    can.save(out_launch)
    return {"cutout": out_cut.name, "mask": out_mask.name, "launch": out_launch.name, "trim": list(bbox), "launch_pad": pad}


# ------------------------------------------------------------------ fetchers
class Ctx:
    def __init__(self, reel, slug):
        self.reel, self.slug, self.dir = reel, slug, reel / "assets"
        self.dir.mkdir(parents=True, exist_ok=True)
        self.sources, self.fails = [], []
        self.ledger = json.loads(LEDGER.read_text()) if LEDGER.exists() else {"entries": []}

    def add(self, **kw):
        p = self.dir / kw["file"]
        kw["sha256"] = hashlib.sha256(p.read_bytes()).hexdigest()
        kw["fetched"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
        self.sources = [s for s in self.sources if s["file"] != kw["file"]] + [kw]

    def used_elsewhere(self, ph):
        for e in self.ledger["entries"]:
            if e["slug"] != self.slug and e.get("kind") == "photo" and e.get("phash") and hamming(e["phash"], ph) <= PHASH_SAME:
                return e
        return None


def tone(im):
    """'light' when the visible pixels are mostly white (needs a dark plate), else 'dark'."""
    im = im.convert("RGBA"); im.thumbnail((256, 256))
    px = [(r, g, b) for r, g, b, a in im.getdata() if a > 128]
    if not px:
        return "dark"
    return "light" if sum(0.2126 * r + 0.7152 * g + 0.0722 * b for r, g, b in px) / len(px) > 200 else "dark"


def keep_svg(c, base, name, **meta):
    raster_svg(c.dir / f"{base}.svg", c.dir / f"{base}.png")
    c.add(file=f"{base}.svg", kind="logo", name=name, format="svg", tone=tone(Image.open(c.dir / f"{base}.png")), **meta)
    c.add(file=f"{base}.png", kind="logo-raster", name=name, format="png", derived_from=f"{base}.svg", width=Image.open(c.dir / f"{base}.png").width)
    return f"{base}.svg"


def fetch_logo(c, name):
    base = f"logo-{slugify(name)}"
    ent, key, _ = wiki_entity(name)
    tried = []
    for fn in claim_values(ent, "P154"):
        url = commons_url(fn)
        try:
            data = get(url)
        except Fail as e:
            tried.append(str(e)); continue
        if fn.lower().endswith(".svg"):
            (c.dir / f"{base}.svg").write_bytes(data)
            return keep_svg(c, base, name, source_url=url, page_url=f"https://commons.wikimedia.org/wiki/File:{fn.replace(' ', '_')}", wikipedia=key, **commons_licence(fn))
        im = Image.open(io.BytesIO(data))
        ext = (im.format or "png").lower().replace("jpeg", "jpg")
        (c.dir / f"{base}.{ext}").write_bytes(data)
        if max(im.size) < LOGO_MIN:          # small logo: upscaled and used (studio/UPSCALE.md, editor 2026-12-01)
            sys.path.insert(0, str(Path(__file__).resolve().parent)); from upscale import upscale as _up
            _up(c.dir / f"{base}.{ext}", c.dir / f"{base}.{ext}", scale=min(4.0, LOGO_MIN / max(im.size)))
            im = Image.open(c.dir / f"{base}.{ext}"); im.load()
        c.add(file=f"{base}.{ext}", kind="logo", name=name, format=ext, tone=tone(im), width=im.size[0], height=im.size[1], source_url=url, page_url=f"https://commons.wikimedia.org/wiki/File:{fn.replace(' ', '_')}", wikipedia=key, **commons_licence(fn))
        return f"{base}.{ext}"
    # company website: an SVG logo in the header
    for site in claim_values(ent, "P856")[:1]:
        try:
            page = get(site, binary=False)
        except Fail as e:
            tried.append(str(e)); continue
        cands = re.findall(r"<img[^>]+src=[\"']([^\"']+\.svg[^\"']*)[\"'][^>]*>", page, re.I)
        cands = [u for u in cands if re.search(r"logo|brand", u, re.I)] or []
        inline = re.search(r"<svg[^>]*(?:logo|brand)[^>]*>.*?</svg>", page, re.I | re.S)
        for u in cands:
            u = urllib.parse.urljoin(site, html.unescape(u))
            try:
                data = get(u)
            except Fail as e:
                tried.append(str(e)); continue
            (c.dir / f"{base}.svg").write_bytes(data)
            return keep_svg(c, base, name, source_url=u, page_url=site, licence="trademark — editorial use", wikipedia=key)
        if inline:
            (c.dir / f"{base}.svg").write_text(inline.group(0) if "xmlns" in inline.group(0) else inline.group(0).replace("<svg", '<svg xmlns="http://www.w3.org/2000/svg"', 1))
            return keep_svg(c, base, name, source_url=site + " (inline header SVG)", page_url=site, licence="trademark — editorial use", wikipedia=key)
        tried.append(f"{site}: no SVG logo in the page")
    raise Fail(f"logo '{name}': no SVG or ≥{LOGO_MIN}px logo found ({'; '.join(tried) or 'Wikidata has no logo (P154) or website (P856)'})")


def take_photo(c, pid, filename, origin, cut, direct_url=None):
    if direct_url:
        url = direct_url
        data = get(url)
    else:
        url = commons_url(filename, 1920)    # standard thumbnail step; smaller originals come back as an error → original
        try:
            data = get(url)
        except Fail as e:
            if "rate-limiting" in str(e):
                raise
            url = commons_url(filename)
            data = get(url)
    try:
        im = Image.open(io.BytesIO(data))
    except Exception:
        raise Fail(f"{url}: not an image") from None
    # a small photo is upscaled and used, never rejected for another online search (editor 2026-12-01: "Don't spend tokens
    # going online finding something", studio/UPSCALE.md) — the upscale runs after the file is saved, below
    small = min(im.size) < PHOTO_MIN
    ph = dhash(im)
    used = c.used_elsewhere(ph)
    if used:
        return f"{filename or url}: already used in {used['slug']} ({used['file']})"
    ext = "png" if (im.format or "").upper() == "PNG" else "jpg"
    f = f"photo-{pid}.{ext}"
    # EXIF orientation (crude-oil-sensex-nifty, BSE tower shown sideways): Chrome rotates by the tag, PIL doesn't, so the
    # contact sheet and the render disagreed. Bake the rotation into the pixels and drop the tag — what contact.jpg
    # shows is then exactly what renders. Tags can be wrong: check the photo is upright on contact.jpg.
    orient = im.getexif().get(274, 1)
    if orient != 1:
        im = ImageOps.exif_transpose(im)
        print(f"  ⚠ photo-{pid}: EXIF orientation {orient} baked into the pixels — check it is upright on contact.jpg")
    if orient != 1 or (ext == "jpg" and (im.format or "JPEG").upper() != "JPEG"):
        (im.convert("RGB").save(c.dir / f, quality=92) if ext == "jpg" else im.save(c.dir / f))
    else:
        (c.dir / f).write_bytes(data)
    if small:
        sys.path.insert(0, str(Path(__file__).resolve().parent)); from upscale import upscale as _up
        w0, h0 = im.size
        _up(c.dir / f, c.dir / f, min_short=PHOTO_MIN)
        im = Image.open(c.dir / f); im.load()
        print(f"  ↑ photo-{pid}: {w0}×{h0} upscaled to {im.size[0]}×{im.size[1]} (studio/UPSCALE.md)")
    extra = {}
    if cut:
        extra = cutout(c.dir / f, c.dir / f"photo-{pid}-cutout.png", c.dir / f"photo-{pid}-mask.png", c.dir / f"photo-{pid}-launch.png")
    lic = {"licence": "press / editorial use — check the source page", "author": ""} if direct_url else commons_licence(filename)
    c.add(file=f, kind="photo", id=pid, width=im.size[0], height=im.size[1], phash=ph, source_url=url,
          page_url=direct_url or f"https://commons.wikimedia.org/wiki/File:{filename.replace(' ', '_')}", origin=origin, **lic, **extra)
    for k in ("cutout", "mask", "launch"):
        if k in extra:
            c.add(file=extra[k], kind=f"photo-{k}", id=pid, derived_from=f)
    return None


def fetch_photo_search(c, query, pid, cut):
    s = jget(f"https://api.wikimedia.org/core/v1/commons/search/page?q={urllib.parse.quote(query + ' filetype:bitmap')}&limit=12")
    reasons = []
    for pg in s.get("pages", [])[:6]:
        fn = pg["key"].removeprefix("File:")
        if not re.search(r"\.(jpe?g|png|webp|tiff?)$", fn, re.I):
            continue
        try:
            why = take_photo(c, pid, fn, f"commons search: {query}", cut)
        except Fail as e:
            if "rate-limiting" in str(e):
                raise
            why = str(e)
        if why is None:
            return
        reasons.append(why)
    raise Fail(f"photo '{query}': no usable Commons photo ({'; '.join(reasons[:4]) or 'no results'})")


def fetch_photo_url(c, url, pid, cut):
    why = take_photo(c, pid, None, f"direct: {url}", cut, direct_url=url)
    if why:
        raise Fail(f"photo {pid}: {why}")


def fetch_person(c, name, pid, cut):
    ent, key, _ = wiki_entity(name)
    imgs = claim_values(ent, "P18")
    reasons = []
    for fn in imgs:
        try:
            why = take_photo(c, pid, fn, f"Wikidata P18 of {key}", cut)
        except Fail as e:
            why = str(e)
        if why is None:
            return
        reasons.append(why)
    raise Fail(f"person '{name}': {'; '.join(reasons) or 'Wikidata has no image (P18)'}")


OVERLAYS = """() => {
  for (const el of [...document.querySelectorAll('body *')]) {
    const s = getComputedStyle(el);
    if ((s.position === 'fixed' || s.position === 'sticky') && el.offsetHeight < innerHeight * 0.9) el.remove();
    else if (/cookie|consent|subscribe|paywall|modal|popup|newsletter/i.test(el.id + ' ' + el.className) && s.position !== 'static') el.remove();
  }
  document.documentElement.style.overflow = 'auto'; document.body.style.overflow = 'auto';
}"""


def fetch_headline(c, url):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = launch(p)
        pg = b.new_page(viewport={"width": 1100, "height": 1600}, device_scale_factor=2, user_agent="Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/141.0 Safari/537.36")
        try:
            resp = pg.goto(url, wait_until="domcontentloaded", timeout=45000)
        except Exception as e:
            b.close(); raise Fail(f"headline: could not open {url} ({str(e).splitlines()[0]})")
        if resp and resp.status >= 400:
            b.close(); raise Fail(f"headline: {url} → HTTP {resp.status} (bot wall or paywall). Use --headline-from with your screenshot.")
        pg.wait_for_timeout(2500)
        pg.evaluate(OVERLAYS)
        info = pg.evaluate("""() => {
          const hs = [...document.querySelectorAll('h1, h2')].filter(h => h.offsetHeight > 0 && h.innerText.trim().length > 20);
          hs.sort((a, b) => parseFloat(getComputedStyle(b).fontSize) - parseFloat(getComputedStyle(a).fontSize));
          const h = hs[0]; if (!h) return null;
          h.scrollIntoView({block: 'center'});
          const r = h.getBoundingClientRect(), range = document.createRange(); range.selectNodeContents(h);
          const lines = [...range.getClientRects()].filter(q => q.width > 4);
          let sub = h.nextElementSibling; while (sub && !sub.innerText.trim()) sub = sub.nextElementSibling;
          const sr = sub && sub.innerText.length < 400 ? sub.getBoundingClientRect() : null;
          return {title: h.innerText.trim(), x: r.left, y: r.top, w: r.width, h: r.height,
                  line: lines.length ? {x: lines[0].left, y: lines[0].top, w: Math.max(...lines.filter(l => Math.abs(l.top - lines[0].top) < 4).map(l => l.right)) - lines[0].left, h: lines[0].height} : null,
                  subBottom: sr && sr.top - r.bottom < 120 ? sr.bottom : r.bottom};
        }""")
        if not info:
            b.close(); raise Fail(f"headline: no headline found on {url} (page may be blocked). Use --headline-from with your screenshot.")
        pad = 24
        clip = {"x": max(0, info["x"] - pad), "y": max(0, info["y"] - pad), "width": min(1100 - max(0, info["x"] - pad), info["w"] + 2 * pad), "height": info["subBottom"] - info["y"] + pad + 12}
        pg.screenshot(path=str(c.dir / "headline.png"), clip=clip)
        b.close()
    ln = info["line"] or {"x": info["x"], "y": info["y"], "w": info["w"], "h": info["h"]}
    hl = [round((ln["x"] - clip["x"]) * 2), round((ln["y"] - clip["y"]) * 2), round(ln["w"] * 2), round(ln["h"] * 2)]
    im = Image.open(c.dir / "headline.png")
    (c.dir / "headline.json").write_text(json.dumps({"image": "assets/headline.png", "highlight": hl, "title": info["title"], "url": url}, indent=1, ensure_ascii=False) + "\n")
    c.add(file="headline.png", kind="headline", width=im.width, height=im.height, source_url=url, title=info["title"], highlight=hl, licence="screenshot of the cited article (editorial use)")


def headline_from(c, path):
    src = ROOT / path
    if not src.exists():
        raise Fail(f"headline: {path} not found")
    im = Image.open(src).convert("RGB")
    im.save(c.dir / "headline.png")
    (c.dir / "headline.json").write_text(json.dumps({"image": "assets/headline.png", "highlight": None, "url": None, "note": f"from {path}; set highlight by hand"}, indent=1) + "\n")
    c.add(file="headline.png", kind="headline", width=im.width, height=im.height, source_url=f"user screenshot: {path}", licence="screenshot supplied by the editor")


# ------------------------------------------------------------------ contact sheet
def font(px):
    try:
        return ImageFont.truetype(str(FONT), px)
    except OSError:
        return ImageFont.load_default(px)


def checker(w, h, s=16):
    im = Image.new("RGB", (w, h), (236, 238, 243))
    d = ImageDraw.Draw(im)
    for y in range(0, h, s):
        for x in range((y // s % 2) * s, w, 2 * s):
            d.rectangle((x, y, x + s - 1, y + s - 1), fill=(247, 248, 251))
    return im


def contact(c):
    tiles = [s for s in c.sources if s["kind"] in ("logo-raster", "photo", "photo-launch") or (s["kind"] == "logo" and s.get("format") != "svg")]
    head = next((s for s in c.sources if s["kind"] == "headline"), None)
    tw, th, lab = 360, 300, 92
    cols = 3
    rows = (len(tiles) + cols - 1) // cols
    hh = 0
    if head:
        hi = Image.open(c.dir / head["file"]).convert("RGB")
        hh = int(hi.height * (cols * tw - 32) / hi.width) + lab
    sheet = Image.new("RGB", (cols * tw, 64 + hh + rows * (th + lab) + 40 * len(c.fails) + 24), (13, 18, 34))
    d = ImageDraw.Draw(sheet)
    d.text((16, 18), f"{c.slug} · assets", font=font(26), fill="white")
    y = 64
    if head:
        w = cols * tw - 32
        hi = hi.resize((w, hh - lab))
        if head.get("highlight"):
            x0, y0, x1, y1 = [v * w / head["width"] for v in (head["highlight"][0], head["highlight"][1], head["highlight"][0] + head["highlight"][2], head["highlight"][1] + head["highlight"][3])]
            ov = Image.new("RGBA", hi.size, (0, 0, 0, 0)); ImageDraw.Draw(ov).rectangle((x0, y0, x1, y1), fill=(10, 92, 255, 60))
            hi = Image.alpha_composite(hi.convert("RGBA"), ov).convert("RGB")
        sheet.paste(hi, (16, y))
        d.text((16, y + hh - lab + 10), f"headline.png · {head['width']}×{head['height']} · highlight = blue", font=font(16), fill="white")
        d.text((16, y + hh - lab + 34), head["source_url"][:110], font=font(14), fill=(170, 180, 200))
        y += hh
    for k, s in enumerate(tiles):
        x0, y0 = (k % cols) * tw, y + (k // cols) * (th + lab)
        im = ImageOps.exif_transpose(Image.open(c.dir / s["file"])).convert("RGBA")   # as the browser shows it
        im.thumbnail((tw - 24, th - 24))
        orig = next((o for o in c.sources if o["file"] == s.get("derived_from")), s)
        bg = checker(tw - 8, th - 8) if orig.get("tone") != "light" else Image.new("RGB", (tw - 8, th - 8), (13, 18, 34))
        bg.paste(im, ((tw - 8 - im.width) // 2, (th - 8 - im.height) // 2), im)
        sheet.paste(bg, (x0 + 4, y0 + 4))
        size = "SVG" if orig.get("format") == "svg" else f"{orig.get('width')}×{orig.get('height')}"
        d.text((x0 + 10, y0 + th + 4), f"{s['file']} · {size}", font=font(15), fill="white")
        d.text((x0 + 10, y0 + th + 26), urllib.parse.urlparse(orig.get("page_url") or orig.get("source_url") or "").netloc + " · " + (orig.get("licence") or "")[:34], font=font(13), fill=(170, 180, 200))
        d.text((x0 + 10, y0 + th + 46), (orig.get("author") or orig.get("origin") or "")[:44], font=font(13), fill=(170, 180, 200))
    fy = y + rows * (th + lab) + 8
    for f in c.fails:
        d.text((16, fy), "FAILED  " + f[:150], font=font(15), fill=(255, 120, 110)); fy += 40
    sheet.save(c.dir / "contact.jpg", quality=88)


# ------------------------------------------------------------------ main
def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("slug")
    ap.add_argument("--article"); ap.add_argument("--headline-from")
    ap.add_argument("--logo", action="append", default=[]); ap.add_argument("--photo", action="append", default=[]); ap.add_argument("--person", action="append", default=[])
    ap.add_argument("--photo-url", action="append", default=[], help="id=https://… a real press photo found by the director")
    ap.add_argument("--cutout", action="append", default=[], help="photo id(s) to cut out (default: people)")
    a = ap.parse_args()
    reel = ROOT / "studio/reels" / a.slug
    spec_p = reel / "assets.json"
    spec = json.loads(spec_p.read_text()) if spec_p.exists() else {}
    if a.article: spec["article"] = a.article
    if a.headline_from: spec["headlineFrom"] = a.headline_from
    if a.logo: spec["logos"] = a.logo
    new = []
    if a.photo or a.person or a.photo_url:
        # add / replace by id — photos fetched earlier stay in the spec and on disk (re-running never drops them)
        new = [{"id": slugify(q), "query": q, "cutout": slugify(q) in a.cutout} for q in a.photo] + \
              [{"id": slugify(n), "person": n, "cutout": True} for n in a.person] + \
              [{"id": slugify(u.split("=", 1)[0]), "url": u.split("=", 1)[1], "cutout": slugify(u.split("=", 1)[0]) in a.cutout} for u in a.photo_url]
        ids = {p["id"] for p in new}
        spec["photos"] = [p for p in spec.get("photos", []) if p["id"] not in ids] + new
    only_new = bool(a.photo or a.person or a.photo_url or a.logo or a.article or a.headline_from)
    if not spec:
        sys.exit("nothing to fetch — give --logo/--photo/--person/--article or write assets.json")
    reel.mkdir(parents=True, exist_ok=True)
    spec_p.write_text(json.dumps(spec, indent=1, ensure_ascii=False) + "\n")

    c = Ctx(reel, a.slug)
    jobs = []
    # with arguments: fetch only what was named; with none: refresh everything in assets.json
    if a.headline_from or (not only_new and spec.get("headlineFrom")): jobs.append(("headline", lambda: headline_from(c, spec["headlineFrom"])))
    elif a.article or (not only_new and spec.get("article")): jobs.append(("headline", lambda: fetch_headline(c, spec["article"])))
    for n in (a.logo if only_new else spec.get("logos", [])): jobs.append((f"logo {n}", lambda n=n: fetch_logo(c, n)))
    for ph in (new if only_new else spec.get("photos", [])):
        if "url" in ph: jobs.append((f"photo {ph['id']}", lambda ph=ph: fetch_photo_url(c, ph["url"], ph["id"], ph.get("cutout", False))))
        elif "person" in ph: jobs.append((f"person {ph['person']}", lambda ph=ph: fetch_person(c, ph["person"], ph["id"], ph.get("cutout", True))))
        else: jobs.append((f"photo {ph['query']}", lambda ph=ph: fetch_photo_search(c, ph["query"], ph["id"], ph.get("cutout", False))))
    for label, fn in jobs:
        try:
            fn()
            print(f"✓ {label}")
        except Fail as e:
            c.fails.append(str(e)); print(f"✗ {e}")
    old_p = c.dir / "sources.json"
    if old_p.exists():                                     # keep provenance of files this run didn't touch
        mine = {x["file"] for x in c.sources}
        c.sources = [x for x in json.loads(old_p.read_text()).get("assets", []) if x["file"] not in mine and (c.dir / x["file"]).exists()] + c.sources
    old_p.write_text(json.dumps({"slug": a.slug, "assets": c.sources, "failed": c.fails}, indent=1, ensure_ascii=False) + "\n")
    contact(c)
    # ledger: photos this reel uses can't be another reel's hero
    c.ledger["entries"] = [e for e in c.ledger["entries"] if e["slug"] != a.slug] + \
        [{"slug": a.slug, "file": s["file"], "kind": "photo", "phash": s["phash"], "source": s["source_url"]} for s in c.sources if s["kind"] == "photo" and s.get("phash")]
    LEDGER.write_text(json.dumps(c.ledger, indent=1) + "\n")
    print(f"→ {(c.dir / 'contact.jpg').relative_to(ROOT)} · {len(c.sources)} files · {len(c.fails)} failed")
    if c.fails:
        print("STOP: fix or replace the failed fetches above — no placeholders are used.")
        sys.exit(1)


if __name__ == "__main__":
    main()
