#!/usr/bin/env python3
"""engine/exemplar.py — promote a published studio reel to studio/exemplars/<slug>/.

    python engine/exemplar.py <slug>

Copies renders/<slug>.mp4 → reel.mp4 (LFS) and build/timeline.json, measures it (engine/ingest.py metrics) and writes
sheet.jpg + metrics.json. style_audit.py uses these for its comparison sheet and for --calibrate.
"""
import json, shutil, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "engine"))
import ingest  # noqa: E402


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    slug = sys.argv[1]
    reel = ROOT / "studio/reels" / slug
    mp4, tl = reel / "renders" / f"{slug}.mp4", reel / "build/timeline.json"
    if not mp4.exists() or not tl.exists():
        sys.exit(f"✗ {slug}: needs renders/{slug}.mp4 and build/timeline.json")
    out = ROOT / "studio/exemplars" / slug
    out.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(mp4, out / "reel.mp4")
    shutil.copyfile(tl, out / "timeline.json")
    m = ingest.measure(out / "reel.mp4")
    ingest.contact_sheet(out / "reel.mp4", m, out / "sheet.jpg")
    m.pop("per_second", None)
    (out / "metrics.json").write_text(json.dumps(m, indent=1) + "\n")
    print(f"✓ studio/exemplars/{slug}: pan {m['pan_frames_pct']}% · rev {m['direction_reversals_per_s']}/s · motion {m['mean_motion']} · cuts {m['hard_cuts']}")


if __name__ == "__main__":
    main()
