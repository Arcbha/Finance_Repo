#!/usr/bin/env python3
"""engine/grammar.py — the slide grammar, measured (editor 2026-12-14, E-101; spec studio/SLIDE-GRAMMAR.md).

The editor on the 11 December pre/post-market posts: "The spacing is going wrong in headers. Fix a pattern and location and
padding and follow that systematically" · "The bike is literally on text" · "05/08 is literally a failure slide … How do we
ensure our lighter models doesn't create such slides" · "The stage stays open is literally spelling something" · "This stone
crashing from ice … gets overused". Each of those is one check here, measured on the slide's own page and its pixels, so a
builder cannot pass by declaring a field:

  · Header band     no slide text starts inside the header band (0–HEADER px): the engine's wordmark lives there alone; the
                    cover's date label and every kicker sit at the content top (studio/SLIDE-GRAMMAR.md §1)
  · Headline + dek  every slide before the closing pair carries `dek`: 1–2 sentences, ≤ 26 words, ≤ 16 words a sentence, and
                    it is on the picture (§2)
  · Paragraphs      no body paragraph runs past 3 lines: facts go into rows / numbered / bullets (§3)
  · Text on clear ground  under every line of text the picture is calm and the type reads: contrast (10th percentile of
                    the pixels behind it, the text hidden) ≥ 4.5 for body, ≥ 3 for headings; busy picture under body text
                    fails — art never runs under the words (§4)
  · Script words only  every word on a slide comes from its public fields (heading, dek, kicker, copy, rows, items, bullets,
                    figures, line, cta, follow line, foot); briefs (art, artFact, look, motif, note, followCarrier …) never
                    reach the picture (§7)
  · One picture, one slide  no slide reuses another slide's picture, a crop of it included (measured: normalised
                    cross-correlation over scales), the cover's art included (§5)
  · Picture plan    every slide 2…n−1 declares `picture` {subject, kind, why}; metaphors only on the cover, slide 3 and the
                    wild slide; no subject twice (§5)
  · Picture sandwich  no full-width text plate across the middle that leaves the picture as two strips (§4)
  · Body block      every slide 2…n−2 declares its one body block — rows · numbered · bullets · para — with its items; a data
                    slide with two or more figures uses rows, one subject a row (§3)
  · Close format    post-market slide 6 = numbered (3–5 moves, a figure + one line each), slide 7 = bullets (3–5, bold lead +
                    one clause) — the 11 December slides 6 and 7, permanent (§6)

    python3 engine/grammar.py <carousel slug>          → report + exit 1 on a problem
    python3 engine/grammar.py <carousel slug> --json   → the measurements as JSON
"""
import json, os, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "engine"))
import spacing as SP  # noqa: E402

W, H = 1080, 1350
HEADER = 124            # the engine wordmark bar is 58–98 px (engine/carousel.py .bar) + 26 px air
FROM = "2026-12-15"     # posts dated from here (older posts keep their audits)
DEK_WORDS, DEK_SENT_WORDS, DEK_SENTS = 26, 16, 2
PARA_LINES = 3
SANDWICH = 160         # px of picture left both above and below a full-width text plate = a sandwich
BODY_CONTRAST, LARGE_CONTRAST = 4.5, 3.0
BUSY_BODY = 0.075       # share of pixels under body text with a luminance edge > EDGE (calibrated on the 2026-12-11 posts)
EDGE = 22
CROP_NCC = 0.85        # band-pass NCC of a crop against its source (true crops 0.95+, different pictures ≤ 0.87)
CROP_RGB = 16          # mean colour difference at the matched place (0–255)
PUBLIC = ("heading", "dek", "kicker", "title", "sub", "text", "copy", "rows", "items", "bullets", "figures", "line", "cta",
          "followLine", "labels", "foot", "label", "value", "name", "change", "lead", "detail", "left", "right", "vs")
PRIVATE = ("fact", "who", "note", "comparison", "art", "artFact", "look", "motif", "followCarrier", "coverEcho", "followStyle", "picture", "why", "cite", "source",
           "palette", "seedreamAssets", "src", "layout", "slot", "kind", "component", "medium", "textOn", "chromeInk")
BLOCKS = {"rows": "rows", "numbered": "items", "bullets": "bullets", "para": "copy"}
METAPHOR_OK = {"signature", "signature-follow", "wild"}


def picture_problem(s):
    """SLIDE-GRAMMAR §5 for one body slide (2…n−1, not the end slide) — the audit's "Picture plan" gate; the plan
    (editorial_coordinator.validate) and the slide words call (slide_build.problems) use the same rule so it fails before a render
    (2026-12-22 test 4: kind "object" and metaphors on body slides were found only after the render)"""
    pic = s.get("picture")
    if not isinstance(pic, dict) or not pic.get("subject") or pic.get("kind") not in KINDS or not pic.get("why"):
        return f"`picture` {{subject, kind ({'|'.join(sorted(KINDS))}), why}} missing"
    if pic["kind"] == "metaphor" and s.get("slot") not in METAPHOR_OK:
        return (f"a metaphor picture on a {s.get('slot') or 'body'} slide — body slides show the real thing "
                "(the market, the company, the place, the leader)")
    return ""
KINDS = {"literal", "place", "leader", "market", "product", "document", "metaphor"}
STOP = set("the a an and or of to in on at for from by with is are was were be been it its this that these those as up down into "
           "than then so but not no yes our your you we they he she his her their them out over under per vs via".split())

JS = r"""
(sel) => {
  const root = sel ? document.querySelector(sel) : document.body, base = root.getBoundingClientRect(), out = [], pics = [], plates = [];
  const vis = el => { const cs = getComputedStyle(el); return !(cs.display === 'none' || cs.visibility === 'hidden' || +cs.opacity === 0); };
  const walk = el => {
    if (!vis(el)) return;
    const cs = getComputedStyle(el);
    if (el.tagName === 'IMG') {
      const r = el.getBoundingClientRect();
      if (r.width > 40 && r.height > 40) pics.push({ src: el.currentSrc || el.src, x0: r.left - base.left, y0: r.top - base.top, x1: r.right - base.left, y1: r.bottom - base.top });
    }
    const bgi = cs.backgroundImage;
    if (bgi && bgi.startsWith('url(')) {
      const r = el.getBoundingClientRect(), m = bgi.match(/url\("?([^")]+)"?\)/);
      if (m && r.width > 40 && r.height > 40) pics.push({ src: m[1], x0: r.left - base.left, y0: r.top - base.top, x1: r.right - base.left, y1: r.bottom - base.top });
    }
    const bc = cs.backgroundColor.match(/[\d.]+/g);
    if (bc && (bc.length < 4 || +bc[3] >= 0.5) && el.innerText && el.innerText.trim()) {      // a ground behind words: a text plate
      const r = el.getBoundingClientRect();
      if (r.width > 300 && r.height > 120 && el !== root) plates.push({ x0: r.left - base.left, y0: r.top - base.top, x1: r.right - base.left, y1: r.bottom - base.top });
    }
    const own = [...el.childNodes].some(n => n.nodeType === 3 && n.textContent.trim());
    if (own && !['SCRIPT', 'STYLE'].includes(el.tagName)) {
      const r = el.getBoundingClientRect(), rg = document.createRange(); rg.selectNodeContents(el); const t = rg.getBoundingClientRect();
      let lh = parseFloat(cs.lineHeight); if (!lh) lh = parseFloat(cs.fontSize) * 1.2;
      if (r.width > 2 && r.height > 2) out.push({ text: el.innerText.trim().replace(/\s+/g, ' '), fs: parseFloat(cs.fontSize), lh,
        color: cs.color, x0: (t.width ? t.left : r.left) - base.left, x1: (t.width ? t.right : r.right) - base.left,
        y0: (t.height ? t.top : r.top) - base.top, y1: (t.height ? t.bottom : r.bottom) - base.top,
        lines: Math.max(1, Math.round((t.height || r.height) / lh)),
        art: !!(el.closest('[data-t="object"]') || el.closest('svg') || el.closest('[data-bleed]')) });
    }
    [...el.children].forEach(walk);
  };
  walk(root);
  const comparisons = [...root.querySelectorAll('.g-comparison>div')].filter(e=>e.offsetWidth).map(e=>{
    const bar=e.querySelector('i'), track=e.querySelector('span')?.getBoundingClientRect(), mark=bar?.getBoundingClientRect()
    const r=e.getBoundingClientRect(), kind=[...e.parentElement.classList].find(c=>c.startsWith('viz-'))
    const visible=el=>el && el.checkVisibility({opacityProperty:true,visibilityProperty:true}) && el.getBoundingClientRect().height>0
    return [e.querySelector('b')?.innerText, e.querySelector('strong')?.innerText,
            mark && track ? 100*(mark.left-track.left)/track.width : null,
            mark && track ? 100*mark.width/track.width : null,
            r.left>=base.left && r.right<=base.left+1080 && r.top>=base.top+124 && r.bottom<=base.top+1256 &&
            visible(e.querySelector('b')) && visible(e.querySelector('strong')) && (!bar || visible(bar)),
            kind?.slice(4)]
  })
  return { blocks: out, pics, plates, comparisons };
}
"""
HIDE = ("*{color:transparent!important;text-shadow:none!important;-webkit-text-stroke:0!important;caret-color:transparent!important;"
        "text-decoration-color:transparent!important} svg text,svg tspan{fill:transparent!important;stroke:transparent!important}")


def post_date(slug, spec):
    for v in (spec.get("postDate"), spec.get("date")):
        if v and re.match(r"\d{4}-\d\d-\d\d", str(v)):
            return str(v)[:10]
    m = re.search(r"(\d{4}-\d\d-\d\d)", slug)
    return m.group(1) if m else "9999-12-31"


RULES_FROM = "2026-12-22"       # the day the editorial coordinator began to plan posts


def rules_date(slug, spec):
    """the day whose writing rules judge a post. A post planned now about an older session is new work: postmarket-2026-12-16-v2, built on
    25 December, was read by the rules of 16 December, which skip the headline and dek and ask for no fresh reader (E-371)"""
    day = post_date(slug, spec)
    return max(day, RULES_FROM) if spec.get("plannedBy") == "editorial-coordinator" else day


def applies(slug, spec):
    return post_date(slug, spec) >= FROM and not spec.get("grammarGrandfathered")


def measure(slug):
    """per slide: text blocks, pictures, and two screenshots of the slide's own page (with text / text hidden)"""
    from playwright.sync_api import sync_playwright
    import io
    import numpy as np
    from PIL import Image
    d, src = SP.sources(slug)
    color = json.loads((d / "color.json").read_text()) if (d / "color.json").exists() else {}
    srv = SP.serve(); base = f"http://127.0.0.1:{srv.server_address[1]}/"
    res = []
    with sync_playwright() as p:
        try:
            b = p.chromium.launch(executable_path=os.environ.get("STUDIO_CHROME") or None)
        except Exception:
            import glob
            b = p.chromium.launch(executable_path=sorted(glob.glob("/opt/pw-browsers/chromium-*/chrome-linux*/chrome"))[0], args=["--no-sandbox"])
        for n, page, sec in src:
            if not page or not page.exists():
                res.append({"slide": n, "source": None, "blocks": [], "pics": []}); continue
            pg = b.new_page(viewport={"width": W, "height": H})
            pg.add_init_script(f"window.C={json.dumps(color)};")
            pg.goto(base + str(page.relative_to(ROOT)))
            pg.evaluate("async () => { await document.fonts.ready; if (window.posterReady) await window.posterReady(); }")
            sel = None
            if sec:
                pg.evaluate(f"typeof show === 'function' ? show({sec}) : document.querySelectorAll('section.page').forEach(e => {{ e.hidden = e.id !== 's{sec}'; }})")
                sel = f"#s{sec}"
            got = pg.evaluate(JS, sel)
            box = pg.evaluate("(sel) => { const e = sel ? document.querySelector(sel) : document.body; const r = e.getBoundingClientRect(); return [r.left, r.top]; }", sel)
            clip = {"x": box[0], "y": box[1], "width": W, "height": H}
            shot = lambda: np.asarray(Image.open(io.BytesIO(pg.screenshot(clip=clip))).convert("RGB"), dtype=float)
            full = shot()
            pg.add_style_tag(content=HIDE)
            pg.wait_for_timeout(60)
            bare = shot()
            pg.close()
            res.append({"slide": n, "source": str(page.relative_to(ROOT)) + (f"#s{sec}" if sec else ""), **got, "_full": full, "_bare": bare})
        b.close()
    srv.shutdown()
    return res


def _lin(a):
    import numpy as np
    a = a / 255.0
    return np.where(a <= 0.03928, a / 12.92, ((a + 0.055) / 1.055) ** 2.4)


def css_rgb(c):
    v = [float(x) for x in re.findall(r"[\d.]+", c)[:3]]
    return v if len(v) == 3 else [0, 0, 0]


def legibility(r):
    """(contrast 10th percentile, busy share) under each text block, on the page with its text hidden"""
    import numpy as np
    bare = r.get("_bare")
    if bare is None:
        return []
    Y = 0.2126 * bare[..., 0] + 0.7152 * bare[..., 1] + 0.0722 * bare[..., 2]
    gx = np.abs(np.diff(Y, axis=1, prepend=Y[:, :1])); gy = np.abs(np.diff(Y, axis=0, prepend=Y[:1, :]))
    edge = np.maximum(gx, gy) > EDGE
    Ll = 0.2126 * _lin(bare[..., 0]) + 0.7152 * _lin(bare[..., 1]) + 0.0722 * _lin(bare[..., 2])
    out = []
    for bl in r["blocks"]:
        if bl["art"] or not bl["text"]:
            continue
        x0, x1 = max(0, int(bl["x0"])), min(W, int(bl["x1"]))
        y0, y1 = max(0, int(bl["y0"])), min(H, int(bl["y1"]))
        if x1 - x0 < 4 or y1 - y0 < 4:
            continue
        bg = Ll[y0:y1, x0:x1]
        lt = 0.2126 * _lin(np.array(css_rgb(bl["color"])[0])) + 0.7152 * _lin(np.array(css_rgb(bl["color"])[1])) + 0.0722 * _lin(np.array(css_rgb(bl["color"])[2]))
        ratio = (np.maximum(lt, bg) + 0.05) / (np.minimum(lt, bg) + 0.05)
        out.append({"text": bl["text"][:40], "fs": bl["fs"], "contrast": round(float(np.percentile(ratio, 10)), 2),
                    "busy": round(float(edge[y0:y1, x0:x1].mean()), 3)})
    return out


def _band(im):
    """structure only: a band-pass (blur 1.5 − blur 6) keeps shapes and drops paper grain and flat fields"""
    import numpy as np
    from PIL import ImageFilter
    return np.asarray(im.filter(ImageFilter.GaussianBlur(1.5)), dtype=float) - np.asarray(im.filter(ImageFilter.GaussianBlur(6)), dtype=float)


def ncc_map(big, small):
    """normalised cross-correlation of `small` at every valid position inside `big` (numpy FFT)"""
    import numpy as np
    H_, W_ = big.shape; h, w = small.shape
    if h > H_ or w > W_ or h < 8 or w < 8:
        return None
    t = small - small.mean(); tn = np.sqrt((t ** 2).sum())
    if tn < 1e-6:
        return None
    F = np.fft.rfft2(big, s=(H_ + h, W_ + w)); T = np.fft.rfft2(t[::-1, ::-1], s=(H_ + h, W_ + w))
    corr = np.fft.irfft2(F * T, s=(H_ + h, W_ + w))[h - 1:H_, w - 1:W_]
    S = np.pad(big, ((1, 0), (1, 0))).cumsum(0).cumsum(1); S2 = np.pad(big ** 2, ((1, 0), (1, 0))).cumsum(0).cumsum(1)
    win = lambda A: A[h:, w:] - A[:-h, w:] - A[h:, :-w] + A[:-h, :-w]
    s, s2 = win(S), win(S2)
    var = np.maximum(s2 - s ** 2 / (h * w), 1e-6)
    return corr / (np.sqrt(var) * tn)


def same_picture(a, b, w0=240):
    """True when picture b is picture a or a crop/zoom of it (or the other way round): the structure matches (band-pass NCC)
    AND the colours at the matched place agree — two different pictures that share a paper grain or a straight edge do not"""
    import numpy as np
    from PIL import Image
    for big_p, small_p in ((a, b), (b, a)):
        bi = Image.open(big_p).convert("RGB"); bi = bi.resize((w0, max(8, round(bi.height * w0 / bi.width))))
        big = _band(bi.convert("L")); bigc = np.asarray(bi, dtype=float)
        si = Image.open(small_p).convert("RGB")
        for f in np.arange(0.5, 1.01, 0.04):
            w = int(w0 * f); h = max(8, round(si.height * w / si.width))
            s_ = si.resize((w, h)); ch, cw = int(h * 0.15), int(w * 0.15)
            t = _band(s_.convert("L"))[ch:h - ch, cw:w - cw]
            m = ncc_map(big, t)
            if m is None:
                continue
            y, x = np.unravel_index(int(m.argmax()), m.shape)
            if m[y, x] < CROP_NCC:
                continue
            tc = np.asarray(s_, dtype=float)[ch:h - ch, cw:w - cw]
            if np.abs(bigc[y:y + tc.shape[0], x:x + tc.shape[1]] - tc).mean() < CROP_RGB:
                return True
    return False


def words_of(x):
    out = []
    if isinstance(x, str):
        out.append(x)
    elif isinstance(x, list):
        for v in x:
            out += words_of(v)
    elif isinstance(x, dict):
        for k, v in x.items():
            if k in PUBLIC or k == "text":
                out += words_of(v)
    return out


def toks(s):
    s = re.sub(r"<[^>]+>|\*", " ", s or "").lower().replace("’", "'")
    return [t for t in re.findall(r"[a-z][a-z'&]+|\d[\d,.]*", s) if (len(t) >= 3 or t[0].isdigit()) and t not in STOP]


def public_tokens(s):
    pub = []
    for k in PUBLIC:
        if k in s:
            v = s[k]
            if k == "follow" and isinstance(v, dict):
                v = v.get("text")
            pub += words_of(v)
    f = s.get("follow")
    if s.get("seedreamAssets"):                         # the name the composer prints with a leader's photo
        import compose
        pub.append(compose.who_is_it(s["seedreamAssets"][0]))
    pub += [f] if isinstance(f, str) and f != "own" else [f.get("text", "")] if isinstance(f, dict) else []
    pool = set()
    for t in pub:
        for w in toks(str(t)):
            pool.add(w); pool.add(w.rstrip("s")); pool.add(re.sub(r"'s$", "", w))
    return pool


def dek_problems(n, s, rendered):
    dek = (s.get("dek") or "").strip()
    if not dek:
        return [f"slide {n}: no `dek` — the headline needs its one–two sentence context line (SLIDE-GRAMMAR §2)"]
    sents = [x for x in re.split(r"(?<=[.!?])\s+", dek) if x.strip()]
    nw = len(dek.split())
    out = []
    if len(sents) > DEK_SENTS or nw > DEK_WORDS:
        out.append(f"slide {n}: dek {len(sents)} sentences / {nw} words (≤ {DEK_SENTS} / ≤ {DEK_WORDS})")
    long = [len(x.split()) for x in sents if len(x.split()) > DEK_SENT_WORDS]
    if long:
        out.append(f"slide {n}: a dek sentence of {long[0]} words (≤ {DEK_SENT_WORDS}: a child reads it in one breath)")
    if rendered is not None and not dek_shown(dek, rendered):
        out.append(f"slide {n}: the dek “{dek[:40]}” is not on the slide")
    return out


def dek_shown(dek, rendered):
    want = toks(dek)
    have = set(toks(" ".join(rendered)))
    return not want or sum(w in have for w in want) >= 0.8 * len(want)


def problems(slug, res=None, spec=None):
    d = ROOT / "studio/carousels" / slug
    spec = spec if spec is not None else json.loads((d / "carousel.json").read_text())
    slides = spec["slides"]
    N = len(slides)
    res = res if res is not None else measure(slug)
    by = {r["slide"]: r for r in res}
    P = {k: [] for k in ("Body block", "Close format", "Picture sandwich", "Header band", "Headline + dek", "Paragraphs", "Text on clear ground", "Script words only",
                         "One picture, one slide", "Picture plan")}
    wm = "the rupee magazine"
    for n, s in enumerate(slides, 1):
        r = by.get(n) or {"blocks": [], "pics": []}
        bl = [b for b in r["blocks"] if not b["art"]]
        # §1 header band
        for b in bl:
            if b["y0"] < HEADER and b["text"].lower() != wm and not re.fullmatch(r"\d\d / \d\d", b["text"]):
                P["Header band"].append(f"slide {n}: “{b['text'][:28]}” starts at {round(b['y0'])} px, inside the header band (0–{HEADER})")
        # §2 headline + dek — every slide before the closing pair (cover included), engine end/follow slides excluded
        if n < N - 1 and s.get("type") != "end":
            P["Headline + dek"] += dek_problems(n, s, [b["text"] for b in r["blocks"]] if r.get("source") else None)
        # §3 paragraphs
        dek_t = set(toks(s.get("dek", "")))
        for b in bl:
            if 20 <= b["fs"] <= 60 and b["lines"] > PARA_LINES and b["text"] != b["text"].upper():
                t = set(toks(b["text"]))
                if dek_t and t and len(t & dek_t) >= 0.8 * len(t):
                    continue
                P["Paragraphs"].append(f"slide {n}: a {b['lines']}-line paragraph “{b['text'][:30]}…” (≤ {PARA_LINES}: rows · numbered · bullets)")
        # §4 text on clear ground
        for m in legibility(r):
            large = m["fs"] > 60
            need = LARGE_CONTRAST if large else BODY_CONTRAST
            if m["contrast"] < need:
                P["Text on clear ground"].append(f"slide {n}: “{m['text'][:24]}” {m['contrast']}:1 over the picture (≥ {need})")
            elif not large and m["busy"] > BUSY_BODY:
                P["Text on clear ground"].append(f"slide {n}: “{m['text'][:24]}” sits on busy picture ({m['busy']:.0%} edges, ≤ {BUSY_BODY:.0%}) — move the text to its plate or the art out from under it")
        # §7 script words only (the cover is the poster-artist's page: its own audit reads it)
        if n > 1 and r.get("source"):
            pool = public_tokens(s)
            for b in bl:
                t = b["text"]
                if t.lower() == wm or re.fullmatch(r"\d\d / \d\d|swipe.*", t.lower()):
                    continue
                tk = toks(t)
                if not tk:
                    continue
                miss = [w for w in tk if w not in pool and w.rstrip("s") not in pool]
                if len(miss) > 0.4 * len(tk):
                    P["Script words only"].append(f"slide {n}: “{t[:36]}” is not in the slide's script (heading/dek/kicker/copy/rows/figures/foot) — briefs never reach the picture")
        # §4 no sandwich: a plate across the middle that cuts the picture into two strips (premarket-2026-12-11 slide 4, the Tata file)
        pics = sorted(r.get("pics") or [], key=lambda p: -(p["x1"] - p["x0"]) * (p["y1"] - p["y0"]))
        if pics and n > 1:
            pic = pics[0]
            for pl in r.get("plates") or []:
                wide = (pl["x1"] - pl["x0"]) >= 0.85 * W
                above, below = pl["y0"] - max(0, pic["y0"]), min(H, pic["y1"]) - pl["y1"]
                if wide and above >= SANDWICH and below >= SANDWICH:
                    P["Picture sandwich"].append(f"slide {n}: a text plate across {round(pl['y0'])}–{round(pl['y1'])} px cuts the picture into a {round(above)} px strip above and {round(below)} px below — give the picture one whole zone (SLIDE-GRAMMAR §4)")
                    break
        # §5 picture plan
        if 1 < n < N:
            pic = s.get("picture")
            if s.get("type") == "end":
                pass
            else:
                pp = picture_problem(s)
                if pp:
                    P["Picture plan"].append(f"slide {n}: {pp}")
    # §3 the declared body block; §6 the Close format
    for n, s in enumerate(slides[:-2], 1):
        if n == 1 or s.get("type") == "end":
            continue
        blk = s.get("block")
        items = s.get(BLOCKS.get(blk, "")) if blk else None
        if not blk and (s.get("toldBy") or {}).get("said"):          # its lines stand in the page code drew (engine/told_pages.py)
            continue
        if blk not in BLOCKS:
            P["Body block"].append(f"slide {n}: `block` missing — one of rows · numbered · bullets · para")
        elif not isinstance(items, list) or not items:
            P["Body block"].append(f"slide {n}: block {blk} has no `{BLOCKS[blk]}` list")
        elif blk in ("numbered", "bullets") and not 3 <= len(items) <= 5:
            P["Body block"].append(f"slide {n}: {blk} with {len(items)} items (3–5)")
        elif blk == "rows" and not all(isinstance(x, dict) and x.get("name") and x.get("value") for x in items):
            P["Body block"].append(f"slide {n}: every row needs {{name, value[, change]}} — one subject a row")
        elif blk == "para" and len(" ".join(map(str, items)).split()) > 40:
            P["Body block"].append(f"slide {n}: para of {len(' '.join(map(str, items)).split())} words (≤ 40 — or rows/numbered/bullets)")
        if s.get("slot") == "data" and len(s.get("figures") or []) >= 2 and blk != "rows":
            P["Body block"].append(f"slide {n}: {len(s['figures'])} figures on a data slide — `block: rows`, one subject a row (Nifty 50 and Nifty Bank never share a paragraph)")
    if slug.startswith("postmarket-") and N == 8:
        if slides[5].get("block") != "numbered":
            P["Close format"].append("slide 6 is not `block: numbered` (3–5 moves of the day, a figure + one line each)")
        if slides[6].get("block") != "bullets":
            P["Close format"].append("slide 7 is not `block: bullets` (3–5 lines: the world and tomorrow, bold lead + one clause)")
    subj = {}
    for n, s in enumerate(slides, 1):
        p_ = s.get("picture") if isinstance(s.get("picture"), dict) else {}
        k = re.sub(r"\W+", " ", str(p_.get("subject", "")).lower()).strip()
        if k:
            if k in subj:
                P["Picture plan"].append(f"slides {subj[k]} and {n} show the same subject “{k[:30]}”")
            subj.setdefault(k, n)
    # §5 one picture, one slide: the biggest picture on each slide, compared pairwise (crops and zooms included)
    main = {}
    for r in res:
        pics = sorted(r.get("pics") or [], key=lambda p: -(p["x1"] - p["x0"]) * (p["y1"] - p["y0"]))
        for p in pics[:1]:
            f = _file(p["src"])
            if f and f.exists() and f.parent.name != "marks":          # a company's mark beside its name comes back on purpose (engine/marks.py)
                main[r["slide"]] = f
    seen = sorted(main.items())
    for i, (a, fa) in enumerate(seen):
        for b, fb in seen[i + 1:]:
            try:
                same = fa.resolve() == fb.resolve() or same_picture(fa, fb)
            except Exception:
                same = False
            if same:
                P["One picture, one slide"].append(f"slides {a} and {b} show the same picture ({fa.name} / {fb.name}) — every slide gets its own")
    return P


WANT = {
    "Header band": f"nothing but the wordmark in the top {HEADER} px; the date label and every kicker start at the content top (studio/SLIDE-GRAMMAR.md §1)",
    "Headline + dek": f"every headline followed by its dek: 1–2 sentences, ≤ {DEK_WORDS} words, ≤ {DEK_SENT_WORDS} a sentence, a child could repeat it (§2)",
    "Paragraphs": f"no paragraph past {PARA_LINES} lines: facts go into rows · numbered · bullets (§3)",
    "Body block": "each body slide declares one block (rows · numbered · bullets · para) with its items; data slides with ≥ 2 figures use rows (§3)",
    "Text on clear ground": f"every line ≥ {BODY_CONTRAST}:1 (headings ≥ {LARGE_CONTRAST}:1) against the pixels behind it, and no busy picture under body text — art never runs under the words (§4)",
    "Picture sandwich": "the picture keeps one whole zone: no full-width plate across the middle leaving two strips (§4)",
    "Script words only": "every word on a slide comes from its public fields; briefs (art, artFact, look, motif, note, followCarrier …) never reach the picture (§7)",
    "One picture, one slide": "no slide shows another slide's picture or a crop of it, the cover's included (§5)",
    "Picture plan": "every slide 2…n−1 declares picture {subject, kind, why}; metaphors only on the cover, slide 3 and the wild; no subject twice (§5)",
    "Close format": "post-market slide 6 = numbered, slide 7 = bullets (§6)",
}


def _file(src):
    from urllib.parse import urlparse, unquote
    u = urlparse(src)
    if u.scheme in ("http", "https") and u.hostname in ("127.0.0.1", "localhost"):
        return ROOT / unquote(u.path.lstrip("/"))
    if u.scheme == "file":
        return Path(unquote(u.path))
    return None


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a:
        print(__doc__); sys.exit(2)
    res = measure(a[0])
    if "--json" in a:
        print(json.dumps([{**{k: v for k, v in r.items() if not k.startswith("_")}, "legibility": legibility(r)} for r in res], indent=1)); sys.exit(0)
    P = problems(a[0], res)
    bad = 0
    for k, v in P.items():
        print(("✗ " if v else "✓ ") + k + (": " + "; ".join(v[:8]) + (f" (+{len(v) - 8} more)" if len(v) > 8 else "") if v else ""))
        bad += bool(v)
    sys.exit(1 if bad else 0)
