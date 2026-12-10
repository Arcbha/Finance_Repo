#!/usr/bin/env python3
"""engine/audit_digest.py <slug|dir> — only the failing gates of a post's audit.txt, one trimmed line each (a worker never reads the
whole 15-20 kB audit: 2026-12-10 the fix stages re-read it every round, 45 calls, no change)."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main():
    arg = sys.argv[1] if len(sys.argv) > 1 else sys.exit(__doc__)
    d = Path(arg)
    if not d.is_dir():
        d = next((ROOT / k / arg for k in ("studio/carousels", "studio/posters") if (ROOT / k / arg).is_dir()), None) or sys.exit(f"no post {arg}")
    f = d / "audit.txt"
    if not f.is_file():
        sys.exit(f"no audit.txt in {d}")
    bad = [l.strip() for l in f.read_text().splitlines() if l.startswith("✗")]
    for l in bad:
        head, _, want = l.partition(" · want ")
        print(head[:230] + (f" · want {want[:90]}" if want else ""))
    print(f"[{len(bad)} failing gate(s)]")


if __name__ == "__main__":
    main()
