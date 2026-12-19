#!/usr/bin/env python3
"""engine/preview.py — phone-size copy of a studio render for RM Inbox's Studio tab.

    python3 engine/preview.py <slug>      renders/<slug>.mp4 → studio/previews/<slug>.mp4 (720×1280, a few MB, not LFS)
                                          + <slug>.jpg poster + one entry in studio/previews/index.json

render.py final calls it after every render, so the Studio tab always plays the latest cut. The app fetches these
through the GitHub contents API (100 MB cap), which is why they stay small and outside Git LFS.
"""
import json, re, subprocess, sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "studio/previews"


def first(path, pat, default=""):
    if not path.exists():
        return default
    m = re.search(pat, path.read_text(), re.M)
    return m.group(1).strip() if m else default


def make(slug, src=None):
    reel = ROOT / "studio/reels" / slug
    comp = (json.loads((reel / "shotlist.json").read_text()) if (reel / "shotlist.json").exists() else {}).get("companionOf")
    if comp:                                           # a carousel's motion source is not a reel: it shows in the Studio tab as
        idx_p = OUT / "index.json"                     # the carousel post (engine/carousel.py preview), never under Reels
        if idx_p.exists():
            idx = json.loads(idx_p.read_text()); idx["reels"] = [e for e in idx["reels"] if e["slug"] != slug]
            idx_p.write_text(json.dumps(idx, indent=1, ensure_ascii=False) + "\n")
        for f in (OUT / f"{slug}.mp4", OUT / f"{slug}.jpg"):
            f.unlink(missing_ok=True)
        print(f"· {slug} is the motion source of {comp}: no reel preview (run engine/carousel.py for the post)")
        return
    section = src is not None                          # a partial render (render.py --until): the Studio tab marks it
    src = Path(src) if src else reel / "renders" / f"{slug}.mp4"
    if not src.exists():
        raise SystemExit(f"✗ {src.relative_to(ROOT)} not found — render it first")
    OUT.mkdir(parents=True, exist_ok=True)
    mp4, jpg = OUT / f"{slug}.mp4", OUT / f"{slug}.jpg"
    r = subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-vf", "scale=720:1280:flags=lanczos", "-c:v", "libx264", "-preset", "slow",
                        "-crf", "27", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "96k", "-movflags", "+faststart", str(mp4)], capture_output=True, text=True)
    if r.returncode:
        raise SystemExit("✗ preview encode failed: " + r.stderr[-300:])
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "2.2", "-i", str(src), "-frames:v", "1", "-vf", "scale=360:640", "-q:v", "4", str(jpg)], check=True)

    tl = json.loads((reel / "build/timeline.json").read_text())
    audit = first(reel / "audit/style.txt", r"^(PASS|FAIL)\b", "—")
    critics = sorted((reel / "audit").glob("critic-*.md"))
    critic = first(critics[-1], r"(PASS|ESCALATE|FIX|FAIL)", "—") if critics else "—"
    entry = {
        "slug": slug,
        "title": first(reel / "script.md", r"^Story:\s*(.+?)(?:\.|;|$)", slug),
        **({"section": "first part only"} if section else {}),
        "angle": first(reel / "notes.md", r"^[-*\s]*\*{0,2}Angle:?\*{0,2}:?\s*(.+)$", ""),
        "theme": tl.get("theme", {}).get("name", "launch"), "captions": tl.get("captionStyle", "plain"),
        "moves": len(tl.get("moves", [])), "duration": round(float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(src)], capture_output=True, text=True).stdout.strip() or tl["duration"]), 2) if section else tl["duration"], "timing": tl.get("timingsSource") or "final",
        "audit": audit, "critic": critic, "mp4": f"studio/previews/{slug}.mp4", "poster": f"studio/previews/{slug}.jpg",
        "mb": round(mp4.stat().st_size / 1e6, 1), "rendered": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    }
    idx_p = OUT / "index.json"
    idx = json.loads(idx_p.read_text()) if idx_p.exists() else {"version": 1, "reels": []}
    idx["reels"] = [e for e in idx["reels"] if e["slug"] != slug] + [entry]
    idx["reels"].sort(key=lambda e: e["rendered"], reverse=True)
    idx_p.write_text(json.dumps(idx, indent=1, ensure_ascii=False) + "\n")
    print(f"✓ {mp4.relative_to(ROOT)} · {entry['mb']} MB · {entry['theme']} · audit {audit} · critic {critic}")
    sys.path.insert(0, str(ROOT / "engine")); from previews import prune; prune(quiet=True)   # older versions leave RM Inbox → Studio


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(2)
    args = sys.argv[1:]
    if "--src" in args:
        i = args.index("--src"); make(args[0], args[i + 1])
    else:
        for s in args:
            make(s)
