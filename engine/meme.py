#!/usr/bin/env python3
"""engine/meme.py — the meme library: suggest a format for a story, keep formats rotating, fetch templates.

    python3 engine/meme.py suggest <slug> [--brief "text"] [--top 3]   → formats ranked for the story (story tags from the
                                                                          carousel/reel/news text, engine/film_style.py vocabulary),
                                                                          resting formats listed apart
    python3 engine/meme.py record <slug> <format>                       → studio/memes/used.json (a format rests REST posts)
    python3 engine/meme.py list                                         → id · layout · use_when · template?
    python3 engine/meme.py commons <format> "<search>" | "File:<exact>"  → a freely licensed photo from Wikimedia Commons as
                                                                          studio/memes/<format>/template.jpg (+ credit in format.json)

Editor 2026-11-17: one meme in every post; everything allowed; Claude suggests, the editor grows the library
(studio/memes/README.md, studio/VISUAL-MATRIX.md slot `meme`).
"""
import argparse, json, sys, urllib.parse, urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LIB = ROOT / "studio/memes"
USED = LIB / "used.json"
REST = 6
sys.path.insert(0, str(ROOT / "engine"))


def formats():
    out = {}
    for p in sorted(LIB.glob("*/format.json")):
        f = json.loads(p.read_text()); f["_dir"] = p.parent
        f["_template"] = next((q for q in p.parent.glob("template.*") if q.suffix.lower() in (".jpg", ".jpeg", ".png", ".webp")), None)
        out[f["id"]] = f
    return out


def used():
    return json.loads(USED.read_text()) if USED.exists() else {}


def resting(exclude=None):
    """format → posts since it was used, for formats inside REST (newest use wins)."""
    u = [(k, v) for k, v in used().items() if k != exclude]
    u.sort(key=lambda kv: kv[1]["date"])
    order = [v["format"] for k, v in u][::-1]
    out = {}
    for back, f in enumerate(order, 1):
        if back <= REST:
            out.setdefault(f, back)
    return out


def cmd_suggest(a):
    import film_style as fs
    key = "carousel:" + a.slug if (ROOT / "studio/carousels" / a.slug).exists() else a.slug
    text = fs.story_text(key, a.brief or "")
    if (ROOT / "studio/carousels" / a.slug / "storyboard.md").exists():
        text += (ROOT / "studio/carousels" / a.slug / "storyboard.md").read_text()[:20000]
    tags, hits = fs.tags_from(text, fs.STORY)
    F, rest = formats(), resting(exclude=a.slug)
    rows = []
    for fid, f in F.items():
        m = [t for t in f.get("use_when", []) if t in tags]
        sc = sum(hits.get(t, 0) for t in m) + 2 * len(m) + (1 if f["_template"] else 0)
        rows.append((sc, fid, m))
    rows.sort(key=lambda r: (-r[0], r[1]))
    print(f"Meme · {a.slug} · story {', '.join(tags) or '—'}")
    n = 0
    for sc, fid, m in rows:
        if fid in rest:
            continue
        f = F[fid]; n += 1
        print(f"{n}. {f['name']} [{fid}] · {f['layout']} · fits {', '.join(m) or '—'} · {'template ✓' if f['_template'] else 'template NEEDED (' + f.get('find', '') + ')'}\n   {f['origin']}")
        if n >= a.top:
            break
    for fid, back in rest.items():
        print(f"  · resting: {fid} (used {back} post(s) ago, back in {REST - back + 1})")


def cmd_record(a):
    F = formats()
    if a.format not in F:
        sys.exit(f"✗ unknown format '{a.format}' — python3 engine/meme.py list")
    u = used(); u[a.slug] = {"format": a.format, "date": datetime.now(timezone.utc).strftime("%Y-%m-%d")}
    USED.write_text(json.dumps(u, indent=1, ensure_ascii=False) + "\n")
    print(f"✓ {a.slug}: {a.format} recorded (rests {REST} posts)")


def cmd_list(a):
    for fid, f in formats().items():
        print(f"{fid:24} {f['layout']:12} {','.join(f.get('use_when', [])):40} {'✓ ' + f['_template'].name if f['_template'] else '— needs template'}")


def curl(url):
    """Wikimedia answers Python's urllib with 429 from this proxy while curl gets 200 (assets.py saw the same with Flickr)."""
    import subprocess
    r = subprocess.run(["curl", "-sSL", "-m", "120", "-A", "RMStudioMemeFetch/1.0 (Wikimedia Commons template fetch; low volume)", url], capture_output=True)
    if r.returncode:
        raise SystemExit(f"✗ curl failed: {r.stderr.decode()[:200]}")
    return r.stdout


def cmd_commons(a):
    F = formats()
    if a.format not in F:
        sys.exit(f"✗ unknown format '{a.format}'")
    base = {"prop": "imageinfo", "iiprop": "url|size|extmetadata", "iiurlwidth": 1600, "format": "json", "action": "query"}
    q = urllib.parse.urlencode({**base, "titles": a.search} if a.search.startswith("File:") else
                               {**base, "generator": "search", "gsrsearch": f"filetype:bitmap {a.search}", "gsrnamespace": 6, "gsrlimit": 30})
    pages = json.loads(curl("https://commons.wikimedia.org/w/api.php?" + q)).get("query", {}).get("pages", {})
    best = None
    for p in sorted(pages.values(), key=lambda p: p.get("index", 99)):
        ii = (p.get("imageinfo") or [{}])[0]; md = ii.get("extmetadata", {})
        lic = md.get("LicenseShortName", {}).get("value", "")
        if ii.get("width", 0) >= 1000 and ii.get("height", 0) >= 1000 * .6 and any(x in lic for x in ("CC BY", "CC0", "Public domain", "GODL")):
            best = (p["title"], ii, lic, md); break
    if not best:
        sys.exit("✗ no freely licensed image ≥ 1000 px found — try another search")
    title, ii, lic, md = best
    url = ii.get("thumburl") or ii["url"]
    data = curl(url)
    d = F[a.format]["_dir"]; (d / "template.jpg").write_bytes(data)
    fj = json.loads((d / "format.json").read_text())
    artist = urllib.parse.unquote(md.get("Artist", {}).get("value", "")).replace("\n", " ")
    import re
    fj["credit"] = f"{title} · {re.sub('<[^>]+>', '', artist).strip()} · {lic} · {ii.get('descriptionurl', '')}"
    (d / "format.json").write_text(json.dumps(fj, indent=1, ensure_ascii=False) + "\n")
    print(f"✓ {d.relative_to(ROOT)}/template.jpg · {fj['credit']}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    s = sp.add_parser("suggest"); s.add_argument("slug"); s.add_argument("--brief"); s.add_argument("--top", type=int, default=3)
    s = sp.add_parser("record"); s.add_argument("slug"); s.add_argument("format")
    sp.add_parser("list")
    s = sp.add_parser("commons"); s.add_argument("format"); s.add_argument("search")
    a = ap.parse_args()
    {"suggest": cmd_suggest, "record": cmd_record, "list": cmd_list, "commons": cmd_commons}[a.cmd](a)


if __name__ == "__main__":
    main()
