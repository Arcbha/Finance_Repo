#!/usr/bin/env python3
"""engine/sfx_library.py — free sound effects from the Openverse API (CC0 / public domain only: no attribution, no credits).

    python3 engine/sfx_library.py search "whoosh" [--max-sec 3] [-n 10]
    python3 engine/sfx_library.py get <openverse id> <reel dir> --as sfx-03-whoosh     → <reel dir>/audio/sfx-03-whoosh.mp3
    python3 engine/sfx_library.py get <openverse id> <reel dir> --as sfx-03-whoosh --file ~/Downloads/x.mp3
        (when the host refuses servers — Freesound's CDN answers 403 to cloud machines — open the page link in a browser,
         download the file, and register it with --file: same normalising and licence log)

<reel dir> is a Remotion reel (reels/<slug>) or a studio reel (studio/reels/<slug>). Every download is logged with its
source, creator and licence in <reel dir>/audio/library.json (and should be listed in notes.md like any asset).

Why: ElevenLabs SFX spend credits on every cue. Openverse indexes ~5M CC-licensed sounds (Freesound, Jamendo, Wikimedia…);
this tool keeps only CC0 and Public Domain Mark, so nothing on screen or in the caption owes anyone a credit.
House SFX rules still apply (audio-and-sfx.md): four families, no cue twice, land transients where motion settles.
Search is free; no key needed (anonymous rate limit ~100 requests/day — enough for a reel).
"""
import argparse, json, subprocess, sys, urllib.error, urllib.parse, urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
API = "https://api.openverse.org/v1/audio/"
FREE = "cc0,pdm"
UA = {"User-Agent": "rm-studio-sfx/1.0"}


def get_json(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
        return json.load(r)


def search(q, n=10, max_sec=None):
    d = get_json(API + "?" + urllib.parse.urlencode({"q": q, "license": FREE, "page_size": 20, "mature": "false"}))
    out = []
    for r in d.get("results", []):
        sec = (r.get("duration") or 0) / 1000
        if r.get("license") not in ("cc0", "pdm") or (max_sec and sec > max_sec) or not r.get("url"):
            continue
        out.append({"id": r["id"], "title": r.get("title"), "sec": round(sec, 2), "license": r["license"], "creator": r.get("creator"),
                    "source": r.get("source"), "page": r.get("foreign_landing_url"), "url": r["url"], "filetype": r.get("filetype") or "mp3"})
        if len(out) >= n:
            break
    return out


def fetch(oid, reel, name, local=None):
    r = get_json(API + oid + "/")
    if r.get("license") not in ("cc0", "pdm"):
        raise SystemExit(f"✗ {oid} is {r.get('license')} — only CC0 / PDM sounds ship (no attribution owed)")
    reel = Path(reel)
    if not reel.is_absolute():
        reel = ROOT / reel
    if not reel.is_dir():
        raise SystemExit(f"✗ no reel folder {reel}")
    adir = reel / "audio"
    adir.mkdir(exist_ok=True)
    raw = adir / f"_{name}.{r.get('filetype') or 'mp3'}"
    if local:
        raw.write_bytes(Path(local).expanduser().read_bytes())
    else:
        try:
            with urllib.request.urlopen(urllib.request.Request(r["url"], headers=UA), timeout=60) as resp:
                raw.write_bytes(resp.read())
        except urllib.error.HTTPError as e:
            raise SystemExit(f"✗ {r.get('source')} refused the download ({e.code}). Open {r.get('foreign_landing_url')} in a browser, download it, "
                             f"then: python3 engine/sfx_library.py get {oid} {reel} --as {name} --file <downloaded file>")
    out = adir / f"{name}.mp3"
    # normalise to the mixer's input: mp3 44.1 kHz stereo, leading silence trimmed so the transient sits at 0
    cmd = ["ffmpeg", "-v", "error", "-y", "-i", str(raw), "-af", "silenceremove=start_periods=1:start_threshold=-50dB", "-ar", "44100", "-ac", "2", "-b:a", "192k", str(out)]
    if subprocess.run(cmd).returncode:
        raise SystemExit(f"✗ ffmpeg could not convert {raw.name}")
    raw.unlink()
    log = adir / "library.json"
    items = json.loads(log.read_text()) if log.exists() else []
    items = [x for x in items if x.get("file") != out.name] + [{
        "file": out.name, "openverse_id": oid, "title": r.get("title"), "creator": r.get("creator"), "license": r["license"],
        "license_url": r.get("license_url"), "source": r.get("source"), "page": r.get("foreign_landing_url"),
        "fetched": datetime.now(timezone.utc).strftime("%Y-%m-%d")}]
    log.write_text(json.dumps(items, indent=1, ensure_ascii=False) + "\n")
    print(f"✓ {out} · \"{r.get('title')}\" by {r.get('creator')} · {r['license'].upper()} · {r.get('foreign_landing_url')}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("search"); s.add_argument("q"); s.add_argument("-n", type=int, default=10); s.add_argument("--max-sec", type=float)
    g = sub.add_parser("get"); g.add_argument("id"); g.add_argument("reel"); g.add_argument("--as", dest="name", required=True); g.add_argument("--file", help="a file you downloaded from the page yourself")
    a = ap.parse_args()
    if a.cmd == "search":
        res = search(a.q, a.n, a.max_sec)
        if not res:
            print("no CC0 / public-domain results — try a plainer word (whoosh, riser, click, impact, servo)")
        for r in res:
            print(f"{r['id']}  {r['sec']:>5.2f}s  {r['license']:<3}  {r['title'][:48]:<48}  {r['creator']} ({r['source']})")
    else:
        fetch(a.id, a.reel, a.name, a.file)


if __name__ == "__main__":
    main()
