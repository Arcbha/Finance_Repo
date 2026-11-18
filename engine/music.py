#!/usr/bin/env python3
"""engine/music.py — the music library (studio/music/<id>/track.mp3 + meta.json), licence-checked so posts stay boostable.

    python3 engine/music.py list
    python3 engine/music.py ia <archive.org identifier> [--id <slug>] [--file <name in the item>]   → fetch + meta.json
    python3 engine/music.py scan <id>                                                              → loudness every 6 s

Allowed: CC0 · public domain · CC BY · CC BY-SA (commercial use + edits). Refused: NC, ND, missing licence. (studio/music/README.md)
"""
import argparse, json, re, subprocess, sys, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LIB = ROOT / "studio/music"
OK = ("cc0", "pdm", "by", "by-sa")


def lic_of(url):
    u = (url or "").lower()
    if "publicdomain/zero" in u: return "cc0", "1.0"
    if "publicdomain/mark" in u: return "pdm", "1.0"
    m = re.search(r"licenses/([a-z-]+)/([\d.]+)", u)
    return (m.group(1), m.group(2)) if m else (None, None)


def get(url, out=None):
    r = subprocess.run(["curl", "-sSL", "-m", "180", "-A", "Mozilla/5.0"] + (["-o", str(out)] if out else []) + [url], capture_output=True)
    if r.returncode:
        sys.exit(f"✗ {url}: {r.stderr.decode()[:200]}")
    return r.stdout


def loud(path, step=6):
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)], capture_output=True, text=True).stdout)
    out = {}
    for s in range(0, int(dur), step):
        r = subprocess.run(["ffmpeg", "-v", "info", "-ss", str(s), "-t", str(step), "-i", str(path), "-af", "volumedetect", "-f", "null", "-"], capture_output=True, text=True)
        m = re.search(r"mean_volume: ([-\d.]+)", r.stderr)
        if m: out[str(s)] = float(m.group(1))
    return round(dur, 2), out


def cmd_ia(a):
    md = json.loads(get(f"https://archive.org/metadata/{a.identifier}"))
    m = md.get("metadata", {})
    lic, ver = lic_of(m.get("licenseurl"))
    if lic not in OK:
        sys.exit(f"✗ licence '{m.get('licenseurl')}' is not boostable (need CC0 / public domain / CC BY / CC BY-SA)")
    if re.search(r"vinyl rip|rip\b", str(m.get("title", "")), re.I):
        sys.exit("✗ looks like a rip of a commercial release (mislabelled licence) — not usable")
    files = [f for f in md.get("files", []) if f["name"].lower().endswith((".mp3", ".ogg", ".flac", ".wav"))]
    f = next((x for x in files if x["name"] == a.file), None) if a.file else (files[0] if files else None)
    if not f:
        sys.exit("✗ no audio file in that item")
    slug = a.id or re.sub(r"[^a-z0-9]+", "-", a.identifier.lower()).strip("-")
    d = LIB / slug; d.mkdir(parents=True, exist_ok=True)
    src = d / ("track" + Path(f["name"]).suffix.lower())
    get(f"https://archive.org/download/{a.identifier}/{urllib.request.quote(f['name'])}", src)
    dur, lm = loud(src)
    creator = m.get("creator") or "unknown"
    meta = {"id": slug, "title": m.get("title"), "creator": creator, "license": lic, "license_version": ver, "license_url": m.get("licenseurl"),
            "source": f"https://archive.org/details/{a.identifier}", "uploader": m.get("uploader"), "description": str(m.get("description", ""))[:400],
            "credit": f"Music: \"{m.get('title')}\" by {creator} ({lic.upper()} {ver})" if lic in ("by", "by-sa") else "", "duration": dur,
            "loudness_6s": lm, "boostable": True}
    (d / "meta.json").write_text(json.dumps(meta, indent=1, ensure_ascii=False) + "\n")
    print(f"✓ {src.relative_to(ROOT)} · {meta['title']} · {lic.upper()} {ver} · {dur}s · check the uploader really is the artist's channel: {meta['uploader']}")


def cmd_scan(a):
    d = LIB / a.id; src = next(d.glob("track.*"))
    dur, lm = loud(src)
    print(f"{a.id} · {dur}s · mean dB every 6 s: " + "  ".join(f"{k}:{v}" for k, v in lm.items()))


def cmd_list(a):
    for p in sorted(LIB.glob("*/meta.json")):
        m = json.loads(p.read_text())
        print(f"{m['id']:28} {m.get('creator', ''):18} {m['license']}-{m.get('license_version', '')}  {m.get('duration')}s  {'boostable' if m['license'] in OK else 'NOT boostable'}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    sp.add_parser("list")
    s = sp.add_parser("ia"); s.add_argument("identifier"); s.add_argument("--id"); s.add_argument("--file")
    s = sp.add_parser("scan"); s.add_argument("id")
    a = ap.parse_args()
    {"list": cmd_list, "ia": cmd_ia, "scan": cmd_scan}[a.cmd](a)


if __name__ == "__main__":
    main()
