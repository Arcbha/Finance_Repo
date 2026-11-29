#!/usr/bin/env python3
"""engine/palette_seeds.py — fresh palette SEEDS for the colorist, and the editor's colour shelf (editor 2026-11-29: "improve the
colorist choice of colour … connect it to colour palette website … use coolors for now since its fresh and trendy").

    python3 engine/palette_seeds.py fetch <dir|slug> [--tags navy,dark] [--n 24] [--hex 0B1F3A]
        → <dir>/palette-seeds.json + palette-seeds.jpg (contact sheet the colorist views). Source: Coolors trending
          (coolors.co/palettes/trending and /trending/<tag>), read in a headless browser; cached per day in studio/palettes/cache/.
          If Coolors can't be reached, falls back to Colormind (seeded with --hex); if both fail it writes an empty seed set —
          seeds never block a post.
    python3 engine/palette_seeds.py check <dir|slug>      exit 1 = a seed copied whole, or a palette the editor called wrong
    python3 engine/palette_seeds.py shelf add <dir|slug> --verdict loved|fine|wrong [--note "the editor's words"]
    python3 engine/palette_seeds.py shelf list [--verdict loved|fine|wrong]
    python3 engine/palette_seeds.py tags                  the Coolors tags (colours + moods) the colorist can ask for

Seeds are RAW MATERIAL, never the answer (COLOR.md, the colorist's "choose" step 0): the colorist reads the story's signals, picks
2–4 tags, views the sheet, takes 1–3 seeds and reshapes them with the house grammar (60/30/10, one spike arriving last, true blacks,
contrast ≥ 4.5:1 for text). The check fails a palette that IS a seed (≥ 3 of its core tokens within ΔE 6 of one seed's colours),
and a palette that repeats one the editor rated "wrong" on the shelf (accent and ground both within ΔE 10). color.json records
`"seeds": {"used": ["c03", …], "how": "…"}` — a prose field: seed hexes approve nothing (engine/color_gate.py PROSE).

The shelf (studio/palettes/shelf.json) holds every palette the editor rated in /rate: loved = a direction to grow, wrong = never
again (its accent+ground pair), fine = neutral evidence. The learner adds to it; the colorist reads it before choosing.
"""
import argparse, json, math, re, shutil, subprocess, sys, urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "studio/palettes/cache"
SHELF = ROOT / "studio/palettes/shelf.json"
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


def de(a, b):
    return math.dist(lab(a), lab(b))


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
        dr.text((x0 + 6, y0 + 90), f"{s['id']}  {s['name'][:32]}", fill=(30, 30, 30), font=font)
    img.save(out, quality=90)
    return out


def fetch(a):
    d = resolve(a.dir)
    tags = [t.strip().lower() for t in (a.tags or "").split(",") if t.strip()]
    pages = coolors(tags)
    seen, seeds = set(), []
    for pgn in [f"trending/{t}" for t in tags] + ["trending"]:          # the asked-for tags first, then the overall trend
        for c in sorted(pages.get(pgn, []), key=lambda c: -likes(c.get("likes"))):
            hx = [norm(h) for h in c.get("hex", []) if norm(h)]
            key = tuple(hx)
            if len(hx) < 3 or key in seen: continue
            seen.add(key)
            seeds.append({"name": c.get("name") or "untitled", "hex": ["#" + h.upper() for h in hx], "likes": c.get("likes", ""),
                          "page": pgn, "url": "https://coolors.co/palette/" + "-".join(hx)})
    source = "coolors.co"
    if not seeds:
        seeds, source = colormind(a.hex), "colormind.io (Coolors unreachable)"
        for s in seeds: s["hex"] = ["#" + h for h in s["hex"]]
    # keep the trend wide: at most n, the per-tag best first, then the overall trending list
    per = max(4, a.n // max(1, len(tags) + 1))
    picked, count = [], {}
    for s in seeds:
        if count.get(s["page"], 0) < per: picked.append(s); count[s["page"]] = count.get(s["page"], 0) + 1
    for s in seeds:
        if len(picked) >= a.n: break
        if s not in picked: picked.append(s)
    picked = picked[:a.n]
    for i, s in enumerate(picked): s["id"] = f"c{i + 1:02d}"
    shelf = json.loads(SHELF.read_text()) if SHELF.exists() else {"palettes": []}
    brief = {v: [{k: p.get(k) for k in ("slug", "date", "accent", "ground", "note")} for p in shelf["palettes"] if p.get("verdict") == v][-6:]
             for v in ("loved", "wrong")}
    out = {"fetched": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%MZ"), "source": source, "tags": tags,
           "rule": "raw material, never the answer: reshape 1–3 seeds with COLOR.md; a palette within ΔE 6 of a seed on ≥ 3 tokens fails",
           "seeds": [{k: s[k] for k in ("id", "name", "hex", "likes", "page", "url") if k in s} for s in picked], "shelf": brief}
    (d / "palette-seeds.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n")
    sh = sheet(picked, d / "palette-seeds.jpg") if picked else None
    print(f"{'✓' if picked else '–'} palette seeds · {len(picked)} from {source} · tags {', '.join(tags) or '(trending only)'} · "
          f"{(d / 'palette-seeds.json').relative_to(ROOT)}" + (f" + {Path(sh).name}" if sh else "")
          + f" · shelf: {len(brief['loved'])} loved, {len(brief['wrong'])} wrong")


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
        used = (spec.get("seeds") or {}).get("used") if isinstance(spec.get("seeds"), dict) else None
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
    a = ap.parse_args()
    if a.cmd == "fetch": fetch(a)
    elif a.cmd == "check": check(a)
    elif a.cmd == "tags": print("colours:", ", ".join(COLOURS)); print("moods:  ", ", ".join(MOODS))
    elif a.sub == "add": shelf_add(a)
    else: shelf_list(a)


if __name__ == "__main__":
    main()
