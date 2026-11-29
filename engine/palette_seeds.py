#!/usr/bin/env python3
"""engine/palette_seeds.py — fresh palette SEEDS for the colorist, and the editor's colour shelf (editor 2026-11-29: "improve the
colorist choice of colour … connect it to colour palette website … use coolors for now since its fresh and trendy").

    python3 engine/palette_seeds.py fetch <dir|slug> [--tags navy,dark] [--n 24] [--hex 0B1F3A]
        → <dir>/palette-seeds.json + palette-seeds.jpg (contact sheet the colorist views). Source: Coolors trending
          (coolors.co/palettes/trending and /trending/<tag>), read in a headless browser; cached per day in studio/palettes/cache/.
          If Coolors can't be reached, falls back to Colormind (seeded with --hex); if both fail it writes an empty seed set —
          seeds never block a post.
    python3 engine/palette_seeds.py daily [--n 20] [--force]
        → the day's top 20 Coolors trending palettes (coolors.co/palettes/trending, page order = trending rank) saved to
          studio/palettes/daily/<IST date>.json + .jpg and merged into the permanent library studio/palettes/library.json
          (editor 2026-11-29: "everyday it should go on coolors website … download top 20 trending palettes and save it. Over
          time every post should choose from it"). Once a day; run by engine/kick.sh (the RM kick cloud sessions reach Coolors,
          GitHub runners time out) and tried by schedule.yml. Exit 2 = Coolors unreachable, nothing saved.
    python3 engine/palette_seeds.py library [--tags maroon,dark]   the library, ranked as a post's fetch would rank it
    python3 engine/palette_seeds.py upload <image> [--name "…"] [--note "…"] [--hex 0B1F3A,…]
        → the editor's own palette from a screenshot (editor 2026-11-29: "a button that i can ss a palette and upload for it to be
          considered in the palette choices"): studio/palettes/uploads/<id>/ (shot + palette.json), joined to the library at
          once. RM Inbox → Artwork → Palettes writes the same folder; every engine run (lib_load) joins new uploads to the
          library, reads the colours off the shot if the page sent none, and drops a removed upload no post has used.
          Editor palettes rank above trending ones for every post.
    python3 engine/palette_seeds.py remove <id> [--note "…"]   take a palette off the shelf for good (editor 2026-11-29: "option if i
          want to delete a pallate shortlisted by agent"): studio/palettes/removed.json (RM Inbox → Palettes → Delete writes the
          same file) — the library drops it (kept, flagged `removed`, if a post already used it), the daily/search runs never
          save it again and no post is offered it.
    python3 engine/palette_seeds.py tidy [--dry-run]   clean the library (editor 2026-11-29): merge near-duplicates (every colour
          within ΔE 10 of the other's — the first-saved copy stays and takes over the other's posts, pages and rank; the old id
          is kept in `merged` so a post's seeds.used still resolves) and drop one-hue palettes (see below; kept, flagged
          `one_hue`, if a post used them). Saving never adds either again.
    python3 engine/palette_seeds.py check <dir|slug>      exit 1 = a seed copied whole, a palette the editor called wrong,
                                                          or no library palette used (when the seeds came from the library)
    python3 engine/palette_seeds.py shelf add <dir|slug> --verdict loved|fine|wrong [--note "the editor's words"]
    python3 engine/palette_seeds.py shelf list [--verdict loved|fine|wrong]
    python3 engine/palette_seeds.py tags                  the Coolors tags (colours + moods) the colorist can ask for

Library quality (editor 2026-11-29: "some palettes are of same colour … I would usually want at least one colour to be different or
of contrast … if we use this for carousel slides it will not look good"): a palette is saved only if it has a CONTRASTING colour —
two of its colours ≥ 60° apart in hue (OKLCH) and clearly apart (ΔE ≥ 30), or one or two strong colours set against a neutral ≥ 30
lightness away (black/white + red); an all-dark set with no light colour and little lightness range fails too. Nine shades of blue,
a ladder of browns, a grey ramp or five muddy darks fail and are never saved (the editor's own uploads are exempt). A
palette whose colours are all within ΔE 10 of one already saved IS that palette (refreshed, not added). A post's tag page keeps
its top 10 qualifying palettes, the trending page its top 20. A post's seed set skips any palette that shares ≥ 3 close colours
(ΔE 10) with one already in the set, so the sheet shows directions, not ten copies of one.

Seeds are RAW MATERIAL, never the answer (COLOR.md, the colorist's "choose" step 0): the colorist reads the story's signals, picks
2–4 tags, views the sheet, takes 1–3 seeds and reshapes them with the house grammar (60/30/10, one spike arriving last, true blacks,
contrast ≥ 4.5:1 for text). The check fails a palette that IS a seed (≥ 3 of its core tokens within ΔE 6 of one seed's colours),
and a palette that repeats one the editor rated "wrong" on the shelf (accent and ground both within ΔE 10). color.json records
`"seeds": {"used": ["c03", …], "how": "…"}` — a prose field: seed hexes approve nothing (engine/color_gate.py PROSE).

The shelf (studio/palettes/shelf.json) holds every palette the editor rated in /rate: loved = a direction to grow, wrong = never
again (its accent+ground pair), fine = neutral evidence. The learner adds to it; the colorist reads it before choosing.
"""
import argparse, json, math, re, shutil, subprocess, sys, urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "studio/palettes/cache"
SHELF = ROOT / "studio/palettes/shelf.json"
LIB = ROOT / "studio/palettes/library.json"
DAILY = ROOT / "studio/palettes/daily"
UPLOADS = ROOT / "studio/palettes/uploads"
REMOVED = ROOT / "studio/palettes/removed.json"
IST = timezone(timedelta(hours=5, minutes=30))
CORE = ("accent", "counter", "ground", "base", "type", "gain", "loss")
COLOURS = ["red", "orange", "brown", "yellow", "green", "turquoise", "blue", "violet", "pink", "gray", "black", "white",
           "navy", "teal", "mint", "olive", "gold", "beige", "maroon", "coral", "lime", "cyan", "purple", "magenta", "peach"]
MOODS = ["dark", "warm", "cold", "pastel", "bright", "vintage", "retro", "neon", "gradient", "monochromatic", "earth", "night",
         "summer", "winter", "autumn", "spring", "sunset", "sky", "sea", "nature", "space", "kids", "wedding", "christmas", "halloween"]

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
            b = p.chromium.launch(); pg = b.new_page()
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


def coolors(tags):
    day = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    cdir = CACHE / day; cdir.mkdir(parents=True, exist_ok=True)
    pages = ["trending"] + [f"trending/{t}" for t in tags]
    got, todo = {}, []
    for pgn in pages:
        f = cdir / (pgn.replace("/", "-") + ".json")
        if f.exists(): got[pgn] = json.loads(f.read_text())
        else: todo.append(pgn)
    if todo:
        res = scrape([f"https://coolors.co/palettes/{p}" for p in todo])
        for pgn in todo:
            cards = res.get(f"https://coolors.co/palettes/{pgn}", [])
            got[pgn] = cards
            if cards: (cdir / (pgn.replace("/", "-") + ".json")).write_text(json.dumps(cards) + "\n")
    for old in sorted(CACHE.glob("*"))[:-3]: shutil.rmtree(old, ignore_errors=True)   # keep three days
    return got


# ── the library: every trending palette ever saved, one entry per palette (editor 2026-11-29) ─────────────────────────────
NAMED = {"red": "d62828", "maroon": "6a040f", "coral": "ff7f50", "orange": "f77f00", "peach": "ffcba4", "brown": "7f4f24",
         "beige": "e9dcc9", "gold": "d4a017", "yellow": "ffd60a", "olive": "6b705c", "lime": "a7c957", "green": "2d6a4f",
         "mint": "95d5b2", "teal": "1b998b", "turquoise": "40e0d0", "cyan": "00b4d8", "blue": "0077b6", "navy": "0b1f3a",
         "violet": "7b2cbf", "purple": "5a189a", "magenta": "c9184a", "pink": "ff8fab", "gray": "8d99ae", "black": "111111",
         "white": "f8f9fa"}


def today_ist():
    return datetime.now(IST).strftime("%Y-%m-%d")


def auto_tags(hexes):
    """colour words (nearest named colour of each swatch) + moods (dark / pastel / bright / warm / cold / monochromatic)"""
    tags, labs = set(), [lab(h) for h in hexes]
    for h in hexes:
        tags.add(min(NAMED, key=lambda n: de(h, NAMED[n])))
    L = sum(l[0] for l in labs) / len(labs)
    C = [math.hypot(l[1], l[2]) for l in labs]
    if L < 38: tags.add("dark")
    if L > 72 and max(C) < 40: tags.add("pastel")
    if max(C) > 70: tags.add("bright")
    if max(C) > 85 and min(l[0] for l in labs) < 25: tags.add("neon")
    warm = sum(1 for l, c in zip(labs, C) if c > 15 and l[1] + l[2] > 0)
    cold = sum(1 for l, c in zip(labs, C) if c > 15 and l[1] + l[2] <= 0)
    if warm >= 3: tags.add("warm")
    if cold >= 3: tags.add("cold")
    hues = [math.degrees(math.atan2(l[2], l[1])) % 360 for l, c in zip(labs, C) if c > 15]
    if len(hues) >= 3 and max(hues) - min(hues) < 40: tags.add("monochromatic")
    return sorted(tags)


def coolors_source(page, via):
    """where a Coolors palette was saved from (editor 2026-11-29: "in the palette library mention the source of it")"""
    tag = page.split("/", 1)[1] if "/" in page else None
    return {"name": "Coolors", "page": "Trending" + (f" / {tag}" if tag else ""), "url": f"https://coolors.co/palettes/{page}",
            "via": via}


def backfill_sources(lib):
    n = 0
    for p in lib["palettes"]:
        if p.get("source"): continue
        pages = p.get("pages") or ["trending"]
        pg = "trending" if "trending" in pages else pages[0]
        p["source"] = coolors_source(pg, "daily top 20" if pg == "trending" else "palette search for a post"); n += 1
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
             "tags": sorted(set(auto_tags(hx)) | {"editor"}), "url": "https://coolors.co/palette/" + "-".join(h[1:].lower() for h in hx),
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
    else: lib = {"about": "every Coolors trending palette saved by engine/palette_seeds.py daily (top 20 a day) and by post fetches, "
                          "plus the editor's own palettes uploaded as screenshots (RM Inbox → Artwork → Palettes); each palette's "
                          "`source` says where it was saved from; each post's colorist draws its seeds from here (editor 2026-11-29)",
                 "next": 1, "palettes": []}
    if backfill_sources(lib) + ingest_uploads(lib) + apply_removed(lib): lib_save(lib)
    return lib


def lib_save(lib):
    LIB.parent.mkdir(parents=True, exist_ok=True)
    LIB.write_text(json.dumps(lib, indent=1, ensure_ascii=False) + "\n")


def lib_merge(lib, cards, page, day, rank=False, via=None, limit=None):
    """add/refresh cards in the library → [(rank on the page, id)] in card order, at most `limit` of them. Skipped: < 3 colours,
    one-hue (no contrasting colour), deleted by the editor (or a near-copy of one). A near-copy of a saved palette refreshes it."""
    by_key = {tuple(p["hex"]): p for p in lib["palettes"]}
    gone = removed_keys()
    out = []
    for i, c in enumerate(cards):
        if limit is not None and len(out) >= limit: break
        hx = ["#" + norm(h).upper() for h in c.get("hex", []) if norm(h)]
        if len(hx) < 3 or tuple(hx) in gone or one_hue(hx): continue
        if any(near_dup(hx, list(g)) for g in gone): continue
        p = by_key.get(tuple(hx)) or next((q for q in lib["palettes"] if not q.get("editor") and near_dup(hx, q["hex"])), None)
        if p and (p.get("removed") or p.get("one_hue")): continue
        if not p:
            p = {"id": f"p{lib['next']:04d}", "name": c.get("name") or "untitled", "hex": hx, "tags": auto_tags(hx),
                 "url": "https://coolors.co/palette/" + "-".join(h[1:].lower() for h in hx), "first_seen": day,
                 "last_seen": day, "days_trending": 0, "best_rank": None, "pages": [], "likes": "", "used_by": [],
                 "source": coolors_source(page, via or ("daily top 20" if page == "trending" else "palette search for a post"))}
            lib["next"] += 1; lib["palettes"].append(p); by_key[tuple(hx)] = p
        if c.get("likes"): p["likes"] = c["likes"]
        if page not in p["pages"]: p["pages"].append(page)
        tag = page.split("/", 1)[1] if "/" in page else None
        if tag and tag not in p["tags"]: p["tags"].append(tag)
        if rank:
            if p.get("last_trending") != day: p["days_trending"] = p.get("days_trending", 0) + 1
            p["last_trending"] = day
            p["best_rank"] = min(i + 1, p["best_rank"] or 999)
        p["last_seen"] = max(p["last_seen"], day)
        if p["id"] not in (pid for _, pid in out): out.append((i + 1, p["id"]))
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


def lib_rank(lib, tags, exclude=None):
    """score: tag fit · trending today/recently · days on the trending list · not used by the last 5 posts"""
    day = today_ist()
    recent = recent_used(lib)
    def age(d_):
        try: return (datetime.strptime(day, "%Y-%m-%d") - datetime.strptime(d_, "%Y-%m-%d")).days
        except Exception: return 99
    out = []
    for p in lib["palettes"]:
        if (exclude and p["id"] in exclude) or p.get("removed") or p.get("one_hue"): continue
        hit = sum(1 for t in tags if t in p.get("tags", []))
        sc = 3 * hit + (2 if age(p.get("last_trending", "")) == 0 else 1 if age(p.get("last_seen", "")) <= 7 else 0)
        sc += min(p.get("days_trending", 0), 5) * 0.3 - (4 if p["id"] in recent else 0) + (4 if p.get("editor") else 0)
        out.append((sc, likes(p.get("likes")), p))
    return [p for _, _, p in sorted(out, key=lambda t: (-t[0], -t[1]))]


def daily(a):
    day = today_ist()
    f = DAILY / f"{day}.json"
    if f.exists() and not a.force:
        print(f"– palettes daily · {day} already saved ({len(json.loads(f.read_text())['palettes'])}) · library "
              f"{len(lib_load()['palettes'])}"); return
    cards = scrape(["https://coolors.co/palettes/trending"]).get("https://coolors.co/palettes/trending", [])
    if not cards:
        print(f"✗ palettes daily · {day} · Coolors unreachable — nothing saved (library keeps {len(lib_load()['palettes'])})")
        sys.exit(2)
    lib = lib_load()
    before = len(lib["palettes"])
    got = lib_merge(lib, cards, "trending", day, rank=True, via="daily top 20", limit=a.n)   # top 20 that qualify (contrast, not deleted)
    lib_save(lib)
    byid = {p["id"]: p for p in lib["palettes"]}
    rows = [{"rank": rk, **{k: byid[pid][k] for k in ("id", "name", "hex", "tags", "url")}, "likes": byid[pid].get("likes", "")}
            for rk, pid in got]
    DAILY.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps({"date": day, "source": "https://coolors.co/palettes/trending", "fetched": datetime.now(IST).isoformat(timespec="minutes"),
                             "palettes": rows}, indent=1, ensure_ascii=False) + "\n")
    sheet(rows, DAILY / f"{day}.jpg")
    print(f"✓ palettes daily · {day} · top {len(rows)} trending saved (of {len(cards)} on the page; one-hue and deleted skipped) · "
          f"{len(lib['palettes']) - before} new · library {len(lib['palettes'])}")


def library_cmd(a):
    lib = lib_load()
    tags = [t.strip().lower() for t in (a.tags or "").split(",") if t.strip()]
    for p in lib_rank(lib, tags)[:a.n]:
        print(f"{p['id']} · {' '.join(p['hex'])} · {p['name'][:24]:<24} · trending {p.get('days_trending', 0)}d · "
              f"tags {','.join(p.get('tags', []))} · used {len(p.get('used_by', []))} · from {p['source']['name']} {p['source']['page']}")
    print(f"– {len(lib['palettes'])} palettes in the library")


def record_use(d, spec):
    """color.json seeds.used → the library's used_by (idempotent)"""
    used = (spec.get("seeds") or {}).get("used") if isinstance(spec.get("seeds"), dict) else None
    if not used or not LIB.exists(): return
    lib, changed = lib_load(), False
    used = {lib.get("merged", {}).get(u, u) for u in used}
    day = datetime.fromtimestamp((d / "color.json").stat().st_mtime, IST).strftime("%Y-%m-%d")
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
        dr.text((x0 + 6, y0 + 90), f"{s['id']}  {'★ yours · ' if s.get('editor') else ''}{s['name'][:32]}", fill=(30, 30, 30), font=font)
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
    """seeds for one post: the story's tag pages live (merged into the library), then the whole library ranked for the tags"""
    d = resolve(a.dir)
    tags = [t.strip().lower() for t in (a.tags or "").split(",") if t.strip()]
    day = today_ist()
    pages = coolors(tags)
    lib = lib_load()
    for pgn, cards in pages.items():
        if cards: lib_merge(lib, cards, pgn, day, rank=(pgn == "trending"), via=f"palette search for {d.name}",
                            limit=20 if pgn == "trending" else 10)       # top 10 per tag page, top 20 trending (editor 2026-11-29)
    source = "studio/palettes/library.json (Coolors trending, saved daily)"
    live = sum(len(c) for c in pages.values())
    if lib["palettes"]:
        lib_save(lib)
        picked = []
        for p in lib_rank(lib, tags):                 # variety: no seed shares ≥ 3 close colours with one already in the set
            if len(picked) >= a.n: break
            if any(close_shared(p["hex"], q["hex"]) >= 3 for q in picked): continue
            picked.append(dict(p))
        from_lib = True
    else:
        picked = colormind(a.hex)
        for i, s_ in enumerate(picked): s_["hex"] = ["#" + h for h in s_["hex"]]; s_["id"] = f"c{i + 1:02d}"
        source, from_lib = "colormind.io (Coolors unreachable, library empty)", False
    shelf = json.loads(SHELF.read_text()) if SHELF.exists() else {"palettes": []}
    brief = {v: [{k: p.get(k) for k in ("slug", "date", "accent", "ground", "note")} for p in shelf["palettes"] if p.get("verdict") == v][-6:]
             for v in ("loved", "wrong")}
    recent = recent_used(lib) if from_lib else set()
    out = {"fetched": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%MZ"), "source": source, "library": from_lib,
           "live_today": live, "tags": tags,
           "rule": "draw on ≥ 1 library palette (ids p…); raw material, never the answer: reshape 1–3 with COLOR.md; "
                   "≥ 3 tokens within ΔE 6 of one seed fails",
           "seeds": [{k: s_[k] for k in ("id", "name", "hex", "tags", "likes", "days_trending", "last_seen", "url", "editor", "note", "source") if k in s_}
                     | ({"used_recently": True} if s_["id"] in recent else {}) for s_ in picked], "shelf": brief}
    (d / "palette-seeds.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n")
    sh = sheet(picked, d / "palette-seeds.jpg") if picked else None
    try: where = (d / "palette-seeds.json").relative_to(ROOT)
    except ValueError: where = d / "palette-seeds.json"
    print(f"{'✓' if picked else '✗'} palette seeds · {len(picked)} from {source} · live today {live} · tags {', '.join(tags) or '(trending only)'} · "
          f"{where}" + (f" + {Path(sh).name}" if sh else "") + f" · shelf: {len(brief['loved'])} loved, {len(brief['wrong'])} wrong")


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
        for t in p.get("tags", []):
            if t not in k.setdefault("tags", []): k["tags"].append(t)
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


# ── check ────────────────────────────────────────────────────────────────────────────────────────────────────────────────
def check_rows(d):
    """→ [(ok, line)] — used by `check`, engine/color_gate.py and engine/color_check.py"""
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
            if hit >= 3: copied.append(f"{s['id']} {s['name']} ({hit} tokens)")
        meta = json.loads(sf.read_text())
        used = (spec.get("seeds") or {}).get("used") if isinstance(spec.get("seeds"), dict) else None
        if meta.get("library") and seeds:
            lb = lib_load() if LIB.exists() else {"palettes": []}
            ids = {s["id"] for s in seeds} | {p["id"] for p in lb["palettes"]} | set(lb.get("merged", {}))
            ok_used = [u for u in (used or []) if u in ids]
            rows.append((bool(ok_used), f"✓ Library palette used · {', '.join(ok_used)}" if ok_used else
                         "✗ No library palette used · every post draws on ≥ 1 palette from studio/palettes/library.json — put its id "
                         "(p…) in color.json seeds.used and reshape it (editor 2026-11-29)"))
            if ok_used: record_use(d, spec)
        rows.append((not copied, ("✗ Seed copied whole · " + ", ".join(copied) + " — reshape it: keep at most 2 of its colours, build the rest from the story")
                     if copied else f"✓ Seeds reshaped, not copied · {len(seeds)} seeds · used {', '.join(used) if used else 'none'}"))
        if used is None:
            rows.append((True, "· color.json has no \"seeds\": {\"used\": […], \"how\": \"…\"} — record which seeds you drew on (or [] for none)"))
    if SHELF.exists():
        acc, gnd = norm(spec.get("accent") or ""), first_ground(spec)
        wrong = []
        for p in json.loads(SHELF.read_text()).get("palettes", []):
            if p.get("verdict") != "wrong" or p.get("slug") == d.name or not acc or not p.get("accent"): continue
            pg = norm((p.get("ground") or [None])[0] or "") if p.get("ground") else None
            if de(acc, p["accent"]) < 10 and (not gnd or not pg or de(gnd, pg) < 10):
                wrong.append(f"{p['slug']} ({p.get('note') or 'no note'})")
        rows.append((not wrong, ("✗ Editor called this palette wrong · " + "; ".join(wrong) + " — accent and ground both within ΔE 10")
                     if wrong else "✓ Not a palette the editor called wrong"))
    return rows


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
    f = sp.add_parser("fetch"); f.add_argument("dir"); f.add_argument("--tags", default=""); f.add_argument("--n", type=int, default=24); f.add_argument("--hex")
    c = sp.add_parser("check"); c.add_argument("dir")
    s = sp.add_parser("shelf"); ss = s.add_subparsers(dest="sub", required=True)
    sa = ss.add_parser("add"); sa.add_argument("dir"); sa.add_argument("--verdict", required=True, choices=("loved", "fine", "wrong")); sa.add_argument("--note")
    sl = ss.add_parser("list"); sl.add_argument("--verdict", choices=("loved", "fine", "wrong"))
    sp.add_parser("tags")
    dl = sp.add_parser("daily"); dl.add_argument("--n", type=int, default=20); dl.add_argument("--force", action="store_true")
    lb = sp.add_parser("library"); lb.add_argument("--tags", default=""); lb.add_argument("--n", type=int, default=30)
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
    elif a.cmd == "tags": print("colours:", ", ".join(COLOURS)); print("moods:  ", ", ".join(MOODS))
    elif a.sub == "add": shelf_add(a)
    else: shelf_list(a)


if __name__ == "__main__":
    main()
