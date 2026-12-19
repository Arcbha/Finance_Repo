#!/usr/bin/env python3
"""engine/palette_seeds.py — fresh palette SEEDS for the colorist, and the editor's colour shelf (editor 2026-11-29: "improve the
colorist choice of colour … connect it to colour palette website … use coolors for now since its fresh and trendy"; "add color
hunt"; "this logic of noir darky earth etc is very shitty remove that tags logic").

    python3 engine/palette_seeds.py daily [--force]
        → once a day (IST) every source's lists are read and their best palettes saved into the permanent library
          studio/palettes/library.json, the day's record in studio/palettes/daily/<date>.json + .jpg:
            Coolors     coolors.co/palettes/trending — top 20 (headless browser; the page fills its cards with JavaScript)
            Color Hunt  colorhunt.co popular this week (7) · popular this month (top 10) · New (top 5)
          Self-balancing (editor 2026-11-29: "no one source palettes are more or less"): a source holding > fair share + 30 % of
          the library takes half its quota; one below fair share takes extra from its back catalogue (Color Hunt popular this
          year, Coolors deeper trending) up to the gap, ≤ 60 a day. Run by engine/kick.sh (the RM kick cloud sessions reach both
          sites) and tried by schedule.yml. Exit 2 = every source unreachable, nothing saved.
    python3 engine/palette_seeds.py audit [--force]   every 3 days (kick.sh calls it daily; it skips until 3 days passed):
          each source fetched in the window, new palettes arriving, the library's mix by source within fair share ± 30 %,
          no one-hue palette and no near-duplicate left → studio/palettes/audit.json; exit 1 = a ✗ (engine/rules_check.py
          and RM Inbox → Palettes show it).
    python3 engine/palette_seeds.py fetch <dir|slug> [--n 24] [--hex 0B1F3A]
        → <dir>/palette-seeds.json + palette-seeds.jpg (the sheet the colorist views): the library ranked by freshness,
          popularity and not-used-lately — NO tags, no mood words (editor 2026-11-29) — dealt evenly across the sources, the
          editor's own palettes first, no two palettes sharing ≥ 3 close colours. The colorist chooses by eye. If the library
          is empty, falls back to Colormind (seeded with --hex); seeds never block a post.
    python3 engine/palette_seeds.py library [--n 30]   the library, ranked as a post's fetch would rank it
    python3 engine/palette_seeds.py upload <image> [--name "…"] [--note "…"] [--hex 0B1F3A,…]
        → the editor's own palette from a screenshot (editor 2026-11-29: "a button that i can ss a palette and upload for it to be
          considered in the palette choices"): studio/palettes/uploads/<id>/ (shot + palette.json), joined to the library at
          once. RM Inbox → Artwork → Palettes writes the same folder; every engine run (lib_load) joins new uploads to the
          library, reads the colours off the shot if the page sent none, and drops a removed upload no post has used.
    python3 engine/palette_seeds.py remove <id> [--note "…"]   take a palette off the shelf for good (editor 2026-11-29: "option if i
          want to delete a pallate shortlisted by agent"): studio/palettes/removed.json (RM Inbox → Palettes → Delete writes the
          same file) — the library drops it (kept, flagged `removed`, if a post already used it), the daily run never saves it
          again and no post is offered it.
    python3 engine/palette_seeds.py tidy [--dry-run]   merge near-duplicates (every colour within ΔE 10 of the other's — the
          first-saved copy stays and takes over the other's posts and rank; the old id is kept in `merged` so a post's
          seeds.used still resolves) and drop one-hue palettes (kept, flagged `one_hue`, if a post used them).
    python3 engine/palette_seeds.py check <dir|slug>      exit 1 = a seed copied whole, a palette the editor called wrong,
                                                          or no library palette used (when the seeds came from the library)
    python3 engine/palette_seeds.py shelf add <dir|slug> --verdict loved|fine|wrong [--note "the editor's words"]
    python3 engine/palette_seeds.py shelf list [--verdict loved|fine|wrong]

Library quality (editor 2026-11-29: "some palettes are of same colour … I would usually want at least one colour to be different or
of contrast … if we use this for carousel slides it will not look good"): a palette is saved only if it has a CONTRASTING colour —
two of its colours ≥ 60° apart in hue (OKLCH) and clearly apart (ΔE ≥ 30), or one or two strong colours set against a neutral ≥ 30
lightness away (black/white + red); an all-dark set with no light colour and little lightness range fails too. Nine shades of blue,
a ladder of browns, a grey ramp or five muddy darks fail and are never saved (the editor's own uploads are exempt). A palette whose
colours are all within ΔE 10 of one already saved IS that palette (refreshed, not added). Untitled palettes are named by their
colours ("Navy · Gold · Cream").

Seeds are RAW MATERIAL, never the answer (COLOR.md, the colorist's "choose" step 0): the colorist reads the story, views the sheet,
takes 1–3 seeds and reshapes them with the house grammar (60/30/10, one spike arriving last, true blacks, contrast ≥ 4.5:1 for
text). The check fails a palette that IS a seed (≥ 3 of its core tokens within ΔE 6 of one seed's colours), and a palette that
repeats one the editor rated "wrong" on the shelf (accent and ground both within ΔE 10). color.json records
`"seeds": {"used": ["p0012", …], "how": "…"}` — a prose field: seed hexes approve nothing (engine/color_gate.py PROSE).

The shelf (studio/palettes/shelf.json) holds every palette the editor rated in /rate: loved = a direction to grow, fine = neutral
evidence, wrong = scoped (editor 2026-12-01: "the palette I had said no via app earlier was for that artwork and not in general — it
can be used in certain other way"): `scope: "art"` (the default) blocks the accent+ground pair only on that artwork / that post and its
redos; `scope: "global"` (only when the editor's words fault the colour itself — "its violet blue was v bad") blocks it everywhere.
The learner adds to it; the colorist reads it before choosing.
"""
import argparse, json, math, re, shutil, subprocess, sys, urllib.parse, urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SHELF = ROOT / "studio/palettes/shelf.json"
LIB = ROOT / "studio/palettes/library.json"
DAILY = ROOT / "studio/palettes/daily"
UPLOADS = ROOT / "studio/palettes/uploads"
REMOVED = ROOT / "studio/palettes/removed.json"
AUDIT = ROOT / "studio/palettes/audit.json"
IST = timezone(timedelta(hours=5, minutes=30))
CORE = ("accent", "counter", "ground", "base", "type", "gain", "loss")

SCRAPE_JS = r"""() => [...document.querySelectorAll('.palette-card')].map(c => ({
  name: ((c.querySelector('.palette-card_name') || {}).textContent || '').trim(),
  hex: [...c.querySelectorAll('.palette-card_colors span')].map(s => s.textContent.trim()),
  likes: ((c.querySelector('.palette-card_btns') || {}).innerText || '').replace(/\s+/g, ' ').trim() }))"""


# ── colour maths (CIE76 in Lab, pure python) ─────────────────────────────────────────────────────────────────────────────
def norm(h):
    h = str(h).strip().lstrip("#").lower()
    if len(h) == 3: h = "".join(c * 2 for c in h)
    return h if re.fullmatch(r"[0-9a-f]{6}", h) else None


def lab(h):
    h = norm(h)
    def lin(v):
        v /= 255
        return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
    r, g, b = (lin(int(h[i:i + 2], 16)) for i in (0, 2, 4))
    x, y, z = (r * .4124 + g * .3576 + b * .1805) / .95047, r * .2126 + g * .7152 + b * .0722, (r * .0193 + g * .1192 + b * .9505) / 1.08883
    f = lambda t: t ** (1 / 3) if t > 0.008856 else 7.787 * t + 16 / 116
    fx, fy, fz = f(x), f(y), f(z)
    return (116 * fy - 16, 500 * (fx - fy), 200 * (fy - fz))


_LAB = {}


def de(a, b):
    la = _LAB.get(a) or _LAB.setdefault(a, lab(a))
    lb = _LAB.get(b) or _LAB.setdefault(b, lab(b))
    return math.dist(la, lb)


def oklch(h):
    """(L 0–100, C 0–~0.37, hue°) in OKLCH — hue families hold together better than in Lab (navy → cyan is one family)"""
    h = norm(h)
    def lin(v):
        v /= 255
        return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
    r, g, b = (lin(int(h[i:i + 2], 16)) for i in (0, 2, 4))
    l_, m_, s_ = ((0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b) ** (1 / 3),
                  (0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b) ** (1 / 3),
                  (0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b) ** (1 / 3))
    L = 0.2104542553 * l_ + 0.7936177850 * m_ - 0.0040720468 * s_
    A = 1.9779984951 * l_ - 2.4285922050 * m_ + 0.4505937099 * s_
    B = 0.0259040371 * l_ + 0.7827717662 * m_ - 0.8086757660 * s_
    return L * 100, math.hypot(A, B), math.degrees(math.atan2(B, A)) % 360


CHROMA, HUED, ACCENT = 0.045, 0.06, 0.12   # OKLCH chroma: < CHROMA reads as a neutral; a hue pair needs ≥ HUED; a lone accent ≥ ACCENT


def one_hue(hexes):
    """True = no contrasting colour (editor 2026-11-29: "at least one colour to be different or of contrast"):
    · no two colours (chroma ≥ HUED) ≥ 60° apart in hue AND ≥ ΔE 30 apart, and no real colour (1–2 coloured swatches,
      chroma ≥ ACCENT) set against a neutral ≥ 30 lightness away, or
    · everything dark (no colour above L 50) with < 25 lightness between darkest and lightest — nothing stands out.
    Nine blues, a ladder of browns, a grey ramp, five muddy darks → True; navy + gold, black/white + red, pastel pink + blue → False"""
    c = [(oklch(h), h) for h in hexes if norm(h)]
    if not c: return True
    Ls = [x[0][0] for x in c]
    if max(Ls) < 50 and max(Ls) - min(Ls) < 25: return True
    hued = [x for x in c if x[0][1] >= HUED]
    hd = lambda a, b: min(abs(a - b) % 360, 360 - abs(a - b) % 360)
    if any(hd(p[0][2], q[0][2]) >= 60 and de(p[1], q[1]) >= 30 for i, p in enumerate(hued) for q in hued[i + 1:]): return False
    coloured = [x for x in c if x[0][1] >= CHROMA]
    if 1 <= len(coloured) <= 2 and any(x[0][1] >= ACCENT and any(n[0][1] < CHROMA and abs(n[0][0] - x[0][0]) >= 30 for n in c)
                                       for x in coloured):
        return False
    return True


def near_dup(a, b, t=10):
    """two palettes are the same palette: sizes within 1 and every colour of each has a partner within ΔE t in the other"""
    if abs(len(a) - len(b)) > 1: return False
    return all(min(de(x, y) for y in b) < t for x in a) and all(min(de(x, y) for x in a) < t for y in b)


def close_shared(a, b, t=10):
    """how many colours of palette a sit within ΔE t of some colour of palette b"""
    return sum(1 for x in a if any(de(x, y) < t for y in b))


# ── folders ──────────────────────────────────────────────────────────────────────────────────────────────────────────────
def resolve(arg):
    p = Path(arg)
    if p.is_dir(): return p.resolve()
    for base in ("studio/reels", "studio/carousels", "studio/posters", "reels"):
        q = ROOT / base / arg
        if q.is_dir(): return q
    sys.exit(f"✗ palette seeds: no folder {arg}")


def core_tokens(spec):
    out = []
    for k in CORE:
        v = spec.get(k)
        for h in (v if isinstance(v, list) else [v]):
            if isinstance(h, str) and norm(h) and norm(h) not in out: out.append(norm(h))
    return out


def first_ground(spec):
    g = spec.get("ground") or spec.get("base")
    g = g[0] if isinstance(g, list) and g else g
    return norm(g) if isinstance(g, str) else None


# ── Coolors (headless browser: the page fills its cards with JavaScript) ─────────────────────────────────────────────────
def scrape(urls):
    """{url: [cards]} — python Playwright if installed (CI), else node's (cloud container)"""
    try:
        from playwright.sync_api import sync_playwright
        out = {}
        with sync_playwright() as p:
            try:
                b = p.chromium.launch()
            except Exception:  # noqa: BLE001 — cloud machines ship a different Chromium revision (poster.py does the same)
                import glob
                exe = next(iter(sorted(glob.glob("/opt/pw-browsers/chromium-*/chrome-linux*/chrome"))), None)
                if not exe:
                    raise
                b = p.chromium.launch(executable_path=exe, args=["--no-sandbox"])
            pg = b.new_page()
            for u in urls:
                try:
                    pg.goto(u, wait_until="domcontentloaded", timeout=60000)
                    pg.wait_for_selector(".palette-card_colors span", timeout=30000)
                    for _ in range(2): pg.mouse.wheel(0, 6000); pg.wait_for_timeout(1200)
                    out[u] = pg.evaluate(SCRAPE_JS)
                except Exception as e:
                    print(f"  · {u}: {str(e).splitlines()[0][:120]}", file=sys.stderr); out[u] = []
            b.close()
        return out
    except ImportError:
        pass
    if not shutil.which("node"): return {u: [] for u in urls}
    js = f"""const {{ chromium }} = require('playwright');
(async () => {{ const b = await chromium.launch(); const p = await b.newPage(); const out = {{}};
  for (const u of {json.dumps(urls)}) {{ try {{
    await p.goto(u, {{waitUntil: 'domcontentloaded', timeout: 60000}});
    await p.waitForSelector('.palette-card_colors span', {{timeout: 30000}});
    for (let i = 0; i < 2; i++) {{ await p.mouse.wheel(0, 6000); await p.waitForTimeout(1200); }}
    out[u] = await p.evaluate({SCRAPE_JS});
  }} catch (e) {{ console.error('  · ' + u + ': ' + String(e).split('\\n')[0].slice(0, 120)); out[u] = []; }} }}
  console.log(JSON.stringify(out)); await b.close(); }})();"""
    r = subprocess.run(["node", "-e", js], capture_output=True, text=True, timeout=60 + 75 * len(urls))
    if r.stderr.strip(): print(r.stderr.strip()[-600:], file=sys.stderr)
    try: return json.loads(r.stdout.strip().splitlines()[-1])
    except Exception: return {u: [] for u in urls}


# ── sources (editor 2026-11-29): Coolors trending + Color Hunt. Adobe Color was tried and left out: its public page serves only the
# newest uploads (test themes, 0 likes) and ignores its own "most popular" filter without a sign-in.
UA = {"User-Agent": "Mozilla/5.0", "Content-Type": "application/x-www-form-urlencoded"}
CH_PAGES = {"popular/week": ("popular", 7, "Popular · this week"), "popular/month": ("popular", 30, "Popular · this month"),
            "new": ("new", 30, "New"), "popular/year": ("popular", 365, "Popular · this year")}
SOURCES = {"Coolors": [("trending", 20)], "Color Hunt": [("popular/week", 7), ("popular/month", 10), ("new", 5)]}
BACKFILL = {"Coolors": "trending", "Color Hunt": "popular/year"}


def src_info(source, page, via="daily run"):
    if source == "Coolors":
        return {"name": "Coolors", "page": "Trending", "url": "https://coolors.co/palettes/trending", "via": via}
    return {"name": "Color Hunt", "page": CH_PAGES[page][2], "url": f"https://colorhunt.co/palettes/{page}", "via": via}


def colorhunt(page, steps=1):
    """Color Hunt's own feed (the page loads it the same way) → cards in its order"""
    sort, tf, _ = CH_PAGES[page]
    out = []
    for step in range(steps):
        body = urllib.parse.urlencode({"step": step, "sort": sort, "tags": "", "timeframe": tf}).encode()
        try:
            rows = json.loads(urllib.request.urlopen(urllib.request.Request("https://colorhunt.co/php/feed.php", data=body, headers=UA),
                                                     timeout=30).read())
        except Exception as e:
            print(f"  · colorhunt {page}: {str(e)[:120]}", file=sys.stderr); break
        if not rows: break
        for r in rows:
            code = str(r.get("code", ""))
            if len(code) % 6: continue
            out.append({"name": "", "hex": [code[i:i + 6] for i in range(0, len(code), 6)], "likes": str(r.get("likes", "")),
                        "url": f"https://colorhunt.co/palette/{code}"})
    return out


def source_cards(source, page, need=0):
    """→ cards from one source list; `need` > a page's size pages further back (Color Hunt year list)"""
    if source == "Coolors":
        return scrape(["https://coolors.co/palettes/trending"]).get("https://coolors.co/palettes/trending", [])
    return colorhunt(page, steps=min(8, max(1, math.ceil(need * 3 / 40))) if page == "popular/year" else 1)   # ~1 in 3 passes the contrast rule


# ── the library: every trending palette ever saved, one entry per palette (editor 2026-11-29) ─────────────────────────────
NAMED = {"red": "d62828", "maroon": "6a040f", "coral": "ff7f50", "orange": "f77f00", "peach": "ffcba4", "brown": "7f4f24",
         "beige": "e9dcc9", "gold": "d4a017", "yellow": "ffd60a", "olive": "6b705c", "lime": "a7c957", "green": "2d6a4f",
         "mint": "95d5b2", "teal": "1b998b", "turquoise": "40e0d0", "cyan": "00b4d8", "blue": "0077b6", "navy": "0b1f3a",
         "violet": "7b2cbf", "purple": "5a189a", "magenta": "c9184a", "pink": "ff8fab", "gray": "8d99ae", "black": "111111",
         "white": "f8f9fa", "cream": "fdf0d5", "sand": "d8c3a5", "sky": "8ecae6", "rose": "e5989b", "plum": "6d2e46"}


def today_ist():
    return datetime.now(IST).strftime("%Y-%m-%d")


def colour_name(hexes):
    """a name for an untitled palette from its colours: 'Navy · Gold · Cream' (nearest named colours, up to 3 distinct)"""
    names = []
    for h in sorted(hexes, key=lambda h: -oklch(h)[1]):
        n = min(NAMED, key=lambda k: de(h, NAMED[k]))
        if n not in names: names.append(n)
    return " · ".join(n.capitalize() for n in names[:3])


def coolors_source(page, via):
    """where an older Coolors palette was saved from (editor 2026-11-29: "in the palette library mention the source of it")"""
    tag = page.split("/", 1)[1] if "/" in page else None
    return {"name": "Coolors", "page": "Trending" + (f" / {tag}" if tag else ""), "url": f"https://coolors.co/palettes/{page}",
            "via": via}


def backfill_sources(lib):
    """older entries: a source if missing; tags dropped (editor 2026-11-29: remove the tags logic); untitled ones named by colour"""
    n = 0
    for p in lib["palettes"]:
        if not p.get("source"):
            pages = p.get("pages") or ["trending"]
            pg = "trending" if "trending" in pages else pages[0]
            p["source"] = coolors_source(pg, "daily top 20" if pg == "trending" else "palette search for a post"); n += 1
        if "tags" in p: del p["tags"]; n += 1
        if not p.get("editor") and (not p.get("name") or p["name"] == "untitled"): p["name"] = colour_name(p["hex"]); n += 1
    return n


def shot_colours(img, k=6):
    """the main colours of a palette screenshot, left → right (Coolors-style stripes) — fallback when the page sent none"""
    try:
        from PIL import Image
    except ImportError:
        return []
    im = Image.open(img).convert("RGB"); im.thumbnail((160, 160))
    q = im.quantize(colors=k + 2, method=Image.Quantize.MEDIANCUT)
    pal, w, h = q.getpalette(), q.width, q.height
    px = list(q.get_flattened_data() if hasattr(q, "get_flattened_data") else q.getdata()); total = len(px)
    stats = {}
    for i, c in enumerate(px):
        s_ = stats.setdefault(c, [0, 0]); s_[0] += 1; s_[1] += i % w
    out = []
    for c, (cnt, xs) in sorted(stats.items(), key=lambda t: -t[1][0]):
        if cnt / total < 0.03: continue
        hx = "%02X%02X%02X" % tuple(pal[c * 3:c * 3 + 3])
        if any(de(hx, o[1]) < 8 for o in out): continue
        out.append((xs / cnt, hx))
        if len(out) >= k: break
    return ["#" + hx for _, hx in sorted(out)]


def ingest_uploads(lib):
    """studio/palettes/uploads/<id>/palette.json (RM Inbox or `upload`) → library entries; removed uploads leave unless used"""
    changed, have = 0, {p["upload"]: p for p in lib["palettes"] if p.get("upload")}
    live = set()
    for pj in sorted(UPLOADS.glob("*/palette.json")) if UPLOADS.is_dir() else []:
        try: u = json.loads(pj.read_text())
        except Exception: continue
        uid = u.get("id") or pj.parent.name
        live.add(uid)
        if uid in have: continue
        hx = ["#" + norm(h).upper() for h in u.get("hex", []) if norm(h)]
        shot = pj.parent / u["file"] if u.get("file") else None
        if len(hx) < 3 and shot and shot.exists(): hx = shot_colours(shot)
        if len(hx) < 3: continue
        day = str(u.get("added") or today_ist())[:10]
        p = {"id": f"p{lib['next']:04d}", "name": u.get("name") or "My palette", "hex": hx,
             "url": "https://coolors.co/palette/" + "-".join(h[1:].lower() for h in hx),
             "first_seen": day, "last_seen": day, "days_trending": 0, "best_rank": None, "pages": ["editor"], "likes": "",
             "used_by": [], "editor": True, "upload": uid, "note": u.get("note", ""),
             "source": {"name": "Your screenshot", "page": "RM Inbox upload", "url": None, "via": "editor upload",
                        "file": str(shot.relative_to(ROOT)) if shot else None}}
        lib["next"] += 1; lib["palettes"].append(p); changed += 1
    gone = [p for p in lib["palettes"] if p.get("upload") and p["upload"] not in live and not p.get("used_by")]
    for p in gone: lib["palettes"].remove(p); changed += 1
    return changed


def removed_keys():
    """studio/palettes/removed.json → set of hex tuples the editor deleted (RM Inbox or `remove`)"""
    try: rows = json.loads(REMOVED.read_text()).get("removed", []) if REMOVED.exists() else []
    except Exception: return set()
    return {tuple("#" + norm(h).upper() for h in r.get("hex", []) if norm(h)) for r in rows if r.get("hex")}


def apply_removed(lib):
    """deleted palettes leave the library; one a post already used stays for its record, flagged `removed` (never offered)"""
    keys, changed = removed_keys(), 0
    if not keys: return 0
    for p in list(lib["palettes"]):
        if tuple(p["hex"]) not in keys or p.get("removed"): continue
        if p.get("used_by"): p["removed"] = True
        else: lib["palettes"].remove(p)
        changed += 1
    return changed


def lib_load():
    if LIB.exists(): lib = json.loads(LIB.read_text())
    else: lib = {"about": "palettes saved by engine/palette_seeds.py daily from Coolors trending and Color Hunt, "
                          "plus the editor's own palettes uploaded as screenshots (RM Inbox → Artwork → Palettes); each palette's "
                          "`source` says where it was saved from; each post's colorist draws its seeds from here (editor 2026-11-29)",
                 "next": 1, "palettes": []}
    if backfill_sources(lib) + ingest_uploads(lib) + apply_removed(lib): lib_save(lib)
    return lib


def lib_save(lib):
    LIB.parent.mkdir(parents=True, exist_ok=True)
    LIB.write_text(json.dumps(lib, indent=1, ensure_ascii=False) + "\n")


def lib_merge(lib, cards, source, page, day, limit=None, via="daily run"):
    """add/refresh one source list's cards in the library → [(rank in the list, id, new?)] in list order, at most `limit`.
    Skipped: < 3 colours, one-hue (no contrasting colour), deleted by the editor (or a near-copy of one). A near-copy of a saved
    palette refreshes it (its rank and days on a list) instead of being added."""
    by_key = {tuple(p["hex"]): p for p in lib["palettes"]}
    gone = removed_keys()
    out, label = [], f"{source}: {src_info(source, page)['page']}"
    for i, c in enumerate(cards):
        if limit is not None and len(out) >= limit: break
        hx = ["#" + norm(h).upper() for h in c.get("hex", []) if norm(h)]
        if len(hx) < 3 or tuple(hx) in gone or one_hue(hx): continue
        if any(near_dup(hx, list(g)) for g in gone): continue
        p = by_key.get(tuple(hx)) or next((q for q in lib["palettes"] if not q.get("editor") and near_dup(hx, q["hex"])), None)
        if p and (p.get("removed") or p.get("one_hue")): continue
        new = not p
        if new:
            p = {"id": f"p{lib['next']:04d}", "name": c.get("name") or colour_name(hx), "hex": hx,
                 "url": c.get("url") or "https://coolors.co/palette/" + "-".join(h[1:].lower() for h in hx), "first_seen": day,
                 "last_seen": day, "days_trending": 0, "best_rank": None, "pages": [], "likes": "", "used_by": [],
                 "source": src_info(source, page, via)}
            lib["next"] += 1; lib["palettes"].append(p); by_key[tuple(hx)] = p
        if c.get("likes") and likes(c["likes"]) >= likes(p.get("likes")): p["likes"] = c["likes"]
        if label not in p["pages"]: p["pages"].append(label)
        if p.get("last_trending") != day: p["days_trending"] = p.get("days_trending", 0) + 1
        p["last_trending"] = day
        p["best_rank"] = min(i + 1, p["best_rank"] or 999)
        p["last_seen"] = max(p["last_seen"], day)
        if p["id"] not in (pid for _, pid, _ in out): out.append((i + 1, p["id"], new))
    return out


def recent_used(lib, posts=5):
    """palette ids used by the last `posts` posts"""
    uses = sorted(((u["date"], u["slug"], p["id"]) for p in lib["palettes"] for u in p.get("used_by", [])), reverse=True)
    slugs, ids = [], set()
    for d_, slug, pid in uses:
        if slug not in slugs:
            if len(slugs) >= posts: break
            slugs.append(slug)
        ids.add(pid)
    return ids


def src_of(p):
    return "yours" if p.get("editor") else (p.get("source") or {}).get("name", "Coolors")


def lib_rank(lib, exclude=None):
    """score (no tags — editor 2026-11-29): on a source's list today / this week · days on a list · likes · not used by the last
    5 posts · the editor's own first"""
    day = today_ist()
    recent = recent_used(lib)
    def age(d_):
        try: return (datetime.strptime(day, "%Y-%m-%d") - datetime.strptime(d_, "%Y-%m-%d")).days
        except Exception: return 99
    out = []
    for p in lib["palettes"]:
        if (exclude and p["id"] in exclude) or p.get("removed") or p.get("one_hue"): continue
        a = age(p.get("last_trending", "") or p.get("last_seen", ""))
        sc = (2 if a == 0 else 1 if a <= 7 else 0) + min(p.get("days_trending", 0), 5) * 0.3 + math.log10(likes(p.get("likes")) + 1) * 0.4
        sc += -(4 if p["id"] in recent else 0) + (4 if p.get("editor") else 0)
        out.append((sc, p))
    return [p for _, p in sorted(out, key=lambda t: -t[0])]


def deal(ranked, n):
    """the seed set: the editor's own first (≤ a third), then the sources dealt in turn so none dominates the sheet, skipping any
    palette that shares ≥ 3 close colours with one already picked"""
    picked, queues = [], {}
    for p in ranked: queues.setdefault(src_of(p), []).append(p)
    def take(p):
        if any(close_shared(p["hex"], q["hex"]) >= 3 for q in picked): return False
        picked.append(dict(p)); return True
    for p in queues.pop("yours", []):
        if len(picked) >= max(1, n // 3): break
        take(p)
    order = sorted(queues, key=lambda k: -len(queues[k]))
    while len(picked) < n and any(queues.values()):
        for k in order:
            while queues[k]:
                if take(queues[k].pop(0)): break
            if len(picked) >= n: break
    return picked


def mix(lib):
    """{source: count} of the palettes a post can be offered (the editor's own and flagged ones aside)"""
    out = {k: 0 for k in SOURCES}
    for p in lib["palettes"]:
        if p.get("editor") or p.get("removed") or p.get("one_hue"): continue
        out[src_of(p)] = out.get(src_of(p), 0) + 1
    return out


def quotas(lib):
    """{source: {page: n}} — base quotas, halved for a source over fair share + 30 %, plus a back-catalogue top-up (≤ 60) for
    one under fair share (editor 2026-11-29: "no one source palettes are more or less")"""
    m = mix(lib); total = sum(m.values()) or 1; fair = total / len(SOURCES)
    out = {}
    for src_, pages in SOURCES.items():
        q = {pg: n for pg, n in pages}
        if m.get(src_, 0) > fair * 1.3: q = {pg: max(1, n // 2) for pg, n in q.items()}
        gap = int(max(m.values()) - m.get(src_, 0))
        if m.get(src_, 0) < fair and gap > 0:
            bf = BACKFILL[src_]; q[bf] = q.get(bf, 0) + min(gap, 60)
        out[src_] = q
    return out


def daily(a):
    day = today_ist()
    f = DAILY / f"{day}.json"
    if f.exists() and not a.force:
        print(f"– palettes daily · {day} already saved · library {len(lib_load()['palettes'])} · mix {mix(lib_load())}"); return
    lib = lib_load()
    before = len(lib["palettes"])
    report, rows = {}, []
    for src_, q in quotas(lib).items():
        r = report[src_] = {"ok": False, "seen": 0, "saved": 0, "new": 0, "lists": {}}
        for page, n in q.items():
            cards = source_cards(src_, page, need=n)
            if not cards: r["lists"][page] = "unreachable"; continue
            got = lib_merge(lib, cards, src_, page, day, limit=n)
            r["ok"] = True; r["seen"] += len(cards); r["saved"] += len(got); r["new"] += sum(1 for *_, nw in got if nw)
            r["lists"][page] = f"{len(got)} of {len(cards)}"
            rows += [(src_, page, rk, pid) for rk, pid, _ in got]
    if not any(r["ok"] for r in report.values()):
        print(f"✗ palettes daily · {day} · every source unreachable — nothing saved (library keeps {before})"); sys.exit(2)
    lib_save(lib)
    byid = {p["id"]: p for p in lib["palettes"]}
    out = [{"source": s_, "list": src_info(s_, pg)["page"], "rank": rk, **{k: byid[pid][k] for k in ("id", "name", "hex", "url")},
            "likes": byid[pid].get("likes", "")} for s_, pg, rk, pid in rows]
    DAILY.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps({"date": day, "fetched": datetime.now(IST).isoformat(timespec="minutes"), "sources": report,
                             "mix": mix(lib), "palettes": out}, indent=1, ensure_ascii=False) + "\n")
    sheet(out, DAILY / f"{day}.jpg")
    print(f"✓ palettes daily · {day} · " + " · ".join(f"{k} {'✓' if r['ok'] else '✗'} {r['saved']} saved ({r['new']} new)" for k, r in report.items())
          + f" · library {len(lib['palettes'])} (+{len(lib['palettes']) - before}) · mix " + ", ".join(f"{k} {v}" for k, v in mix(lib).items()))


def library_cmd(a):
    lib = lib_load()
    for p in lib_rank(lib)[:a.n]:
        print(f"{p['id']} · {' '.join(p['hex'])} · {p['name'][:28]:<28} · on a list {p.get('days_trending', 0)}d · ♥ {p.get('likes') or '-'} · "
              f"used {len(p.get('used_by', []))} · from {p['source']['name']} {p['source']['page']}")
    print(f"– {len(lib['palettes'])} palettes in the library · mix " + ", ".join(f"{k} {v}" for k, v in mix(lib).items()))


def record_use(d, spec):
    """color.json seeds.used → the library's used_by (idempotent)"""
    used = (spec.get("seeds") or {}).get("used") if isinstance(spec.get("seeds"), dict) else None
    if not used or not LIB.exists() or spec.get("chosen_by") == "editor": return
    lib, changed = lib_load(), False
    used = {lib.get("merged", {}).get(u, u) for u in used}
    dated = re.search(r"\b20\d{2}-\d{2}-\d{2}\b", d.name)
    day = dated.group() if dated else datetime.fromtimestamp((d / "color.json").stat().st_mtime, IST).strftime("%Y-%m-%d")
    for p in lib["palettes"]:
        if p["id"] in used and not any(u["slug"] == d.name for u in p.get("used_by", [])):
            p.setdefault("used_by", []).append({"slug": d.name, "date": day}); changed = True
    if changed: lib_save(lib)


def likes(s):
    m = re.search(r"([\d.,]+)\s*([KkMm]?)", s or "")
    if not m: return 0
    n = float(m.group(1).replace(",", ""))
    return int(n * {"k": 1e3, "m": 1e6}.get(m.group(2).lower(), 1))


def colormind(seed_hex, n=6):
    out = []
    for i in range(n):
        body = {"model": "default"}
        if seed_hex and i % 2 == 0:
            h = norm(seed_hex); body["input"] = [[int(h[j:j + 2], 16) for j in (0, 2, 4)], "N", "N", "N", "N"]
        try:
            req = urllib.request.Request("http://colormind.io/api/", data=json.dumps(body).encode(), method="POST")
            rgb = json.loads(urllib.request.urlopen(req, timeout=15).read())["result"]
            out.append({"name": f"Colormind {i + 1}", "hex": ["%02X%02X%02X" % tuple(c) for c in rgb], "likes": "", "page": "colormind"})
        except Exception as e:
            print(f"  · colormind: {e}", file=sys.stderr); break
    return out


def sheet(seeds, out):
    try:
        from PIL import Image, ImageDraw, ImageFont
    except ImportError:
        return None
    cols, cw, ch = 3, 360, 120
    rows = max(1, math.ceil(len(seeds) / cols))
    img = Image.new("RGB", (cols * cw, rows * ch), (245, 245, 245)); dr = ImageDraw.Draw(img)
    font = None
    for fp in (ROOT / "engine/runtime/fonts").glob("Inter*.[ot]tf") if (ROOT / "engine/runtime/fonts").is_dir() else []:
        font = ImageFont.truetype(str(fp), 15); break
    font = font or ImageFont.load_default()
    for i, s in enumerate(seeds):
        x0, y0 = (i % cols) * cw, (i // cols) * ch
        w = (cw - 10) / max(1, len(s["hex"]))
        for j, h in enumerate(s["hex"]):
            h = norm(h)
            dr.rectangle([int(x0 + 5 + j * w), y0 + 5, int(x0 + 5 + (j + 1) * w), y0 + 80], fill=tuple(int(h[k:k + 2], 16) for k in (0, 2, 4)))
        # ids only — a name like "Earthy Tones" or "Autumn Harvest" works as a mood tag and steers the eye (editor 2026-11-30)
        dr.text((x0 + 6, y0 + 90), f"{s['id']}{'  ★ yours' if s.get('editor') else ''}", fill=(30, 30, 30), font=font)
    img.save(out, quality=90)
    return out


def upload(a):
    img = Path(a.image)
    if not img.is_file(): sys.exit(f"✗ palette upload: no file {img}")
    uid = datetime.now(IST).strftime("%Y%m%d-%H%M%S") + "-" + (re.sub(r"[^a-z0-9]+", "-", (a.name or "palette").lower()).strip("-")[:40] or "palette")
    d = UPLOADS / uid; d.mkdir(parents=True, exist_ok=True)
    name = "shot" + (img.suffix.lower() or ".jpg"); shutil.copy(img, d / name)
    hx = ["#" + norm(h).upper() for h in (a.hex or "").split(",") if norm(h)]
    (d / "palette.json").write_text(json.dumps({"id": uid, "name": a.name or "My palette", "note": a.note or "", "hex": hx, "file": name,
                                                "added": datetime.now(IST).isoformat(timespec="seconds"), "by": "chat"}, indent=1) + "\n")
    p = next((p for p in lib_load()["palettes"] if p.get("upload") == uid), None)
    if not p: sys.exit(f"✗ palette upload: couldn't read ≥ 3 colours off {img.name} — pass --hex")
    print(f"✓ palette upload · {p['id']} · {' '.join(p['hex'])} · studio/palettes/uploads/{uid}/")


def remove(a):
    lib = lib_load()
    p = next((p for p in lib["palettes"] if p["id"] == a.id or p.get("upload") == a.id), None)
    if not p: sys.exit(f"✗ palette remove: no palette {a.id} in the library")
    data = json.loads(REMOVED.read_text()) if REMOVED.exists() else {
        "about": "palettes the editor deleted (RM Inbox → Artwork → Palettes → Delete, or `palette_seeds.py remove`): never saved "
                 "again, never offered to a post (editor 2026-11-29)", "removed": []}
    data["removed"].append({"id": p["id"], "name": p.get("name", ""), "hex": p["hex"], "at": datetime.now(IST).isoformat(timespec="seconds"),
                            "by": "chat", "note": a.note or ""})
    REMOVED.parent.mkdir(parents=True, exist_ok=True)
    REMOVED.write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n")
    apply_removed(lib); lib_save(lib)
    print(f"✓ palette removed · {p['id']} · {' '.join(p['hex'])}{' · kept flagged (used by a post)' if p.get('used_by') else ''}")


def fetch(a):
    """seeds for one post: the library ranked (no tags), dealt evenly across sources, varied"""
    d = resolve(a.dir)
    if a.tags: print("· --tags is ignored: palettes are no longer chosen by tags (editor 2026-11-29)", file=sys.stderr)
    lib = lib_load()
    source = "studio/palettes/library.json (Coolors trending + Color Hunt, saved daily)"
    if lib["palettes"]:
        picked, from_lib = deal(lib_rank(lib), a.n), True
    else:
        picked = colormind(a.hex)
        for i, s_ in enumerate(picked): s_["hex"] = ["#" + h for h in s_["hex"]]; s_["id"] = f"c{i + 1:02d}"
        source, from_lib = "colormind.io (library empty)", False
    shelf = json.loads(SHELF.read_text()) if SHELF.exists() else {"palettes": []}
    brief = {v: [{k: p.get(k) for k in ("slug", "date", "accent", "ground", "note")} for p in shelf["palettes"] if p.get("verdict") == v][-6:]
             for v in ("loved", "wrong")}
    recent = recent_used(lib) if from_lib else set()
    dealt = {}
    for p in picked: dealt[src_of(p)] = dealt.get(src_of(p), 0) + 1
    out = {"fetched": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%MZ"), "source": source, "library": from_lib, "mix": dealt,
           "rule": "draw on ≥ 1 library palette (ids p…); raw material, never the answer: reshape 1–3 with COLOR.md; "
                   "≥ 3 tokens within ΔE 6 of one seed fails",
           "seeds": [{k: s_[k] for k in ("id", "hex", "likes", "days_trending", "last_seen", "url", "editor", "note", "source") if k in s_}   # no names: they act as mood tags (editor 2026-11-30)
                     | ({"used_recently": True} if s_["id"] in recent else {}) for s_ in picked], "shelf": brief}
    (d / "palette-seeds.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n")
    sh = sheet(picked, d / "palette-seeds.jpg") if picked else None
    try: where = (d / "palette-seeds.json").relative_to(ROOT)
    except ValueError: where = d / "palette-seeds.json"
    print(f"{'✓' if picked else '✗'} palette seeds · {len(picked)} from {source} · mix " + ", ".join(f"{k} {v}" for k, v in dealt.items())
          + f" · {where}" + (f" + {Path(sh).name}" if sh else "") + f" · shelf: {len(brief['loved'])} loved, {len(brief['wrong'])} wrong")


def tidy(a):
    """merge near-duplicates into the first-saved copy and drop one-hue palettes (editor 2026-11-29)"""
    lib = lib_load()
    pals = sorted(lib["palettes"], key=lambda p: p["id"])
    merged, kept = lib.setdefault("merged", {}), []
    n_dup = n_hue = n_flag = 0
    for p in pals:
        if p.get("editor"): kept.append(p); continue
        if one_hue(p["hex"]):
            if p.get("used_by"):
                if not p.get("one_hue"): p["one_hue"] = True; n_flag += 1
            else:
                n_hue += 1; continue
        k = next((k for k in kept if not k.get("editor") and near_dup(p["hex"], k["hex"])), None)
        if not k: kept.append(p); continue
        n_dup += 1
        merged[p["id"]] = k["id"]
        for old, new in list(merged.items()):
            if new == p["id"]: merged[old] = k["id"]
        for pg in p.get("pages", []):
            if pg not in k.setdefault("pages", []): k["pages"].append(pg)
        for u in p.get("used_by", []):
            if not any(x["slug"] == u["slug"] for x in k.setdefault("used_by", [])): k["used_by"].append(u)
        k["days_trending"] = max(k.get("days_trending", 0), p.get("days_trending", 0))
        if p.get("best_rank"): k["best_rank"] = min(k.get("best_rank") or 999, p["best_rank"])
        if likes(p.get("likes")) > likes(k.get("likes")): k["likes"] = p["likes"]
        k["last_seen"] = max(k.get("last_seen", ""), p.get("last_seen", ""))
        if p.get("last_trending", "") > k.get("last_trending", ""): k["last_trending"] = p["last_trending"]
        if k.get("removed") is None and p.get("removed"): k["removed"] = True
        if k.get("name", "untitled") == "untitled" and p.get("name", "untitled") != "untitled": k["name"] = p["name"]
    before = len(lib["palettes"])
    lib["palettes"] = kept
    print(f"{'– dry run · ' if a.dry_run else '✓ '}palette library tidy · {before} → {len(kept)} · {n_dup} near-duplicates merged · "
          f"{n_hue} one-hue dropped · {n_flag} one-hue kept flagged (used by a post)")
    if not a.dry_run: lib_save(lib)


# ── audit (editor 2026-11-29: "audit … once a week or after 3 days sourcing of palettes is working fine and in the existing library
# no one source palettes are more or less") ───────────────────────────────────────────────────────────────────────────────
AUDIT_EVERY, BALANCE = 3, 0.30


def audit(a):
    day = today_ist()
    last = json.loads(AUDIT.read_text()) if AUDIT.exists() else {}
    if last.get("date") and not a.force:
        try: since = (datetime.strptime(day, "%Y-%m-%d") - datetime.strptime(last["date"], "%Y-%m-%d")).days
        except Exception: since = 99
        if since < AUDIT_EVERY:
            print(f"– palette audit · last {last['date']} {'✓' if last.get('ok') else '✗'} · next in {AUDIT_EVERY - since} day(s)"); return
    lib, rows = lib_load(), []
    days = [(datetime.strptime(day, "%Y-%m-%d") - timedelta(days=i)).strftime("%Y-%m-%d") for i in range(AUDIT_EVERY)]
    recs = [json.loads((DAILY / f"{d_}.json").read_text()) for d_ in days if (DAILY / f"{d_}.json").exists()]
    rows.append((bool(recs), f"Daily run · {len(recs)} of the last {AUDIT_EVERY} days saved" if recs else
                 f"Daily run · nothing saved in {AUDIT_EVERY} days — is the RM kick running engine/palette_seeds.py daily?"))
    fresh_total = 0
    for src_ in SOURCES:
        got = [r.get("sources", {}).get(src_) for r in recs]
        ok_days = sum(1 for g in got if g and g.get("ok"))
        new = sum((g or {}).get("new", 0) for g in got); fresh_total += new
        rows.append((ok_days > 0, f"Sourcing {src_} · read on {ok_days} of {len(recs)} days · {new} new palettes"
                     + ("" if ok_days else " — unreachable: check the site and engine/palette_seeds.py " + ("scrape()" if src_ == "Coolors" else "colorhunt()"))))
    rows.append((fresh_total > 0 or not recs, f"Fresh palettes · {fresh_total} new in {len(recs)} days" if fresh_total or not recs else
                 "Fresh palettes · none new in the window — every source repeated itself; add or change a source list"))
    m = mix(lib); total = sum(m.values()); fair = total / len(SOURCES) if total else 0
    share = {k: (v / total if total else 0) for k, v in m.items()}
    lo, hi = (1 - BALANCE) / len(SOURCES), (1 + BALANCE) / len(SOURCES)
    bad = [k for k, v in share.items() if not lo <= v <= hi]
    rows.append((not bad, "Balance · " + ", ".join(f"{k} {v} ({share[k]:.0%})" for k, v in m.items())
                 + f" · each within {lo:.0%}–{hi:.0%}" + (f" — {', '.join(bad)} out of range: the daily run tops up the short source" if bad else "")))
    pals = [p for p in lib["palettes"] if not p.get("editor") and not p.get("removed") and not p.get("one_hue")]
    hue = [p["id"] for p in pals if one_hue(p["hex"])]
    dup = [f"{p['id']}≈{q['id']}" for i, p in enumerate(pals) for q in pals[i + 1:] if near_dup(p["hex"], q["hex"])]
    rows.append((not hue, f"Contrast · {len(pals) - len(hue)} of {len(pals)} palettes have a contrasting colour" + (f" — one-hue: {', '.join(hue[:8])} (run tidy)" if hue else "")))
    rows.append((not dup, "No near-duplicates" if not dup else f"Near-duplicates · {', '.join(dup[:8])} (run tidy)"))
    ok = all(o for o, _ in rows)
    AUDIT.write_text(json.dumps({"date": day, "ok": ok, "every_days": AUDIT_EVERY, "mix": m,
                                 "rows": [("✓ " if o else "✗ ") + t for o, t in rows]}, indent=1, ensure_ascii=False) + "\n")
    print("\n".join(("✓ " if o else "✗ ") + t for o, t in rows))
    print(f"{'✓' if ok else '✗'} palette audit · {day} · {sum(1 for o, _ in rows if not o)} problem(s)")
    sys.exit(0 if ok else 1)


# ── check ────────────────────────────────────────────────────────────────────────────────────────────────────────────────
def check_rows(d, record=True):
    """→ [(ok, line)] — used by `check`, engine/color_gate.py and engine/color_check.py. record=False: a draft being judged
    (creative_director's answer before it is accepted, a bench replay) never marks a library palette as used"""
    cj = d / "color.json"
    if not cj.exists(): return []
    spec = json.loads(cj.read_text())
    if spec.get("chosen_by") == "editor": return [(True, "✓ Palette seeds · the editor's palette — seed checks don't apply")]
    toks, rows = core_tokens(spec), []
    sf = d / "palette-seeds.json"
    if sf.exists():
        seeds = json.loads(sf.read_text()).get("seeds", [])
        copied = []
        for s in seeds:
            hit = sum(1 for t in toks if any(de(t, h) < 6 for h in s["hex"]))
            if hit >= 3: copied.append(f"{s['id']} ({hit} tokens)")
        meta = json.loads(sf.read_text())
        used = (spec.get("seeds") or {}).get("used") if isinstance(spec.get("seeds"), dict) else None
        from_art = isinstance(spec.get("seeds"), dict) and spec["seeds"].get("from") == "editor-art"
        if from_art:
            # editor 2026-12-01 (E-082): a post built on the editor's artwork is one artist's series — its palette is measured
            # from that picture (seeds.from = "editor-art", seeds.art = the file), so no trending library palette is required
            rows.append((True, f"✓ Palette from the editor's artwork · {spec['seeds'].get('art', '')} — library seed not required"))
        elif meta.get("library") and seeds:
            lb = lib_load() if LIB.exists() else {"palettes": []}
            ids = {s["id"] for s in seeds} | {p["id"] for p in lb["palettes"]} | set(lb.get("merged", {}))
            ok_used = [u for u in (used or []) if u in ids]
            rows.append((bool(ok_used), f"✓ Library palette used · {', '.join(ok_used)}" if ok_used else
                         "✗ No library palette used · every post draws on ≥ 1 palette from studio/palettes/library.json — put its id "
                         "(p…) in color.json seeds.used and reshape it (editor 2026-11-29)"))
            if ok_used and record: record_use(d, spec)
        rows.append((not copied, ("✗ Seed copied whole · " + ", ".join(copied) + " — reshape it: keep at most 2 of its colours, build the rest from the story")
                     if copied else f"✓ Seeds reshaped, not copied · {len(seeds)} seeds · used {', '.join(used) if used else 'none'}"))
        if used is None:
            rows.append((True, "· color.json has no \"seeds\": {\"used\": […], \"how\": \"…\"} — record which seeds you drew on (or [] for none)"))
    if SHELF.exists():
        acc, gnd = norm(spec.get("accent") or ""), first_ground(spec)
        wrong = []
        mine = post_arts(d)
        for p in json.loads(SHELF.read_text()).get("palettes", []):
            if p.get("verdict") != "wrong" or p.get("slug") == d.name or not acc or not p.get("accent"): continue
            # scoped verdicts (editor 2026-12-01): an art-scoped "wrong" binds only that artwork and that post's redos
            if p.get("scope", "global") != "global" and not (set(p.get("art") or []) & mine or p.get("slug", "").split("-cover")[0] in mine):
                continue
            pg = norm((p.get("ground") or [None])[0] or "") if p.get("ground") else None
            if de(acc, p["accent"]) < 10 and (not gnd or not pg or de(gnd, pg) < 10):
                wrong.append(f"{p['slug']} ({p.get('note') or 'no note'})")
        rows.append((not wrong, ("✗ Editor called this palette wrong · " + "; ".join(wrong) + " — accent and ground both within ΔE 10")
                     if wrong else "✓ Not a palette the editor called wrong"))
    return rows


ART_ID = re.compile(r"\d{8}-\d{6}-shots(?:-\d+)?")


def post_arts(d):
    """the editor artworks (bookmark ids) and post slugs a post dir is built on: its own slug, `replaces`, and every bookmark id
    named in its poster.json / carousel.json / the cover poster it uses — what an art-scoped "wrong" verdict binds to"""
    out = {d.name, d.name.split("-cover")[0]}
    texts = []
    for f in ("poster.json", "carousel.json"):
        q = d / f
        if q.exists():
            t = q.read_text(errors="ignore"); texts.append(t)
            try:
                j = json.loads(t)
                if j.get("replaces"): out.add(str(j["replaces"]))
                for s in (j.get("slides") or [])[:1]:
                    if isinstance(s.get("poster"), str):
                        pj = ROOT / "studio/posters" / s["poster"] / "poster.json"
                        if pj.exists(): texts.append(pj.read_text(errors="ignore"))
            except ValueError:
                pass
    for t in texts:
        out |= set(ART_ID.findall(t))
    return out


def check(a):
    rows = check_rows(resolve(a.dir))
    print("\n".join(r for _, r in rows) or "– no color.json")
    sys.exit(0 if all(ok for ok, _ in rows) else 1)


# ── shelf ────────────────────────────────────────────────────────────────────────────────────────────────────────────────
def shelf_add(a):
    d = resolve(a.dir)
    cj = d / "color.json"
    if not cj.exists(): sys.exit(f"✗ shelf: {d.name} has no color.json")
    spec = json.loads(cj.read_text())
    kind = d.parent.name.rstrip("s") if d.parent.name in ("reels", "carousels", "posters") else "post"
    gnd = spec.get("ground") if isinstance(spec.get("ground"), list) else [spec.get("ground") or spec.get("base")]
    entry = {"slug": d.name, "kind": kind, "date": datetime.now(timezone.utc).strftime("%Y-%m-%d"), "verdict": a.verdict,
             "note": a.note or "", "chosen_by": spec.get("chosen_by"), "accent": spec.get("accent"), "counter": spec.get("counter"),
             "ground": [g for g in gnd if g], "type": spec.get("type"), "idea": spec.get("idea") or spec.get("why", "")[:240],
             "seeds_used": (spec.get("seeds") or {}).get("used", []) if isinstance(spec.get("seeds"), dict) else []}
    if a.verdict == "wrong":                # editor 2026-12-01: a "wrong" is for that artwork unless the words fault the colour itself
        entry["scope"] = a.scope
        if a.scope == "art":
            entry["art"] = sorted(x for x in post_arts(d) if ART_ID.fullmatch(x)) or [d.name.split("-cover")[0]]
    SHELF.parent.mkdir(parents=True, exist_ok=True)
    shelf = json.loads(SHELF.read_text()) if SHELF.exists() else {"about": "the editor's colour verdicts from /rate (engine/palette_seeds.py)", "palettes": []}
    shelf["palettes"] = [p for p in shelf["palettes"] if p.get("slug") != d.name] + [entry]
    SHELF.write_text(json.dumps(shelf, indent=1, ensure_ascii=False) + "\n")
    print(f"✓ colour shelf · {d.name} · {a.verdict} · accent {entry['accent']} · ground {', '.join(entry['ground'][:2])} · {len(shelf['palettes'])} on the shelf")


def shelf_list(a):
    shelf = json.loads(SHELF.read_text()) if SHELF.exists() else {"palettes": []}
    for p in shelf["palettes"]:
        if a.verdict and p.get("verdict") != a.verdict: continue
        print(f"{p['date']} · {p['verdict']:<5} · {p['slug']} · accent {p.get('accent')} · ground {', '.join((p.get('ground') or [])[:2])} · {p.get('note', '')}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    f = sp.add_parser("fetch"); f.add_argument("dir"); f.add_argument("--n", type=int, default=24); f.add_argument("--hex")
    f.add_argument("--tags", default="", help=argparse.SUPPRESS)        # ignored since 2026-11-29 (no tags logic)
    c = sp.add_parser("check"); c.add_argument("dir")
    s = sp.add_parser("shelf"); ss = s.add_subparsers(dest="sub", required=True)
    sa = ss.add_parser("add"); sa.add_argument("dir"); sa.add_argument("--verdict", required=True, choices=("loved", "fine", "wrong")); sa.add_argument("--note")
    sa.add_argument("--scope", choices=("art", "global"), default="art", help="wrong only: art (default) = that artwork/post; global = the colour itself is bad")
    sl = ss.add_parser("list"); sl.add_argument("--verdict", choices=("loved", "fine", "wrong"))
    dl = sp.add_parser("daily"); dl.add_argument("--force", action="store_true")
    au = sp.add_parser("audit"); au.add_argument("--force", action="store_true")
    lb = sp.add_parser("library"); lb.add_argument("--n", type=int, default=30)
    up = sp.add_parser("upload"); up.add_argument("image"); up.add_argument("--name"); up.add_argument("--note"); up.add_argument("--hex")
    rm = sp.add_parser("remove"); rm.add_argument("id"); rm.add_argument("--note")
    td = sp.add_parser("tidy"); td.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    if a.cmd == "fetch": fetch(a)
    elif a.cmd == "check": check(a)
    elif a.cmd == "daily": daily(a)
    elif a.cmd == "library": library_cmd(a)
    elif a.cmd == "upload": upload(a)
    elif a.cmd == "remove": remove(a)
    elif a.cmd == "tidy": tidy(a)
    elif a.cmd == "audit": audit(a)
    elif a.sub == "add": shelf_add(a)
    else: shelf_list(a)


if __name__ == "__main__":
    main()
