#!/usr/bin/env python3
"""engine/copy_lines.py <slug> — every reader-facing line of a carousel, one compact list (editor 2026-12-09: the planner reviews
Flash's copy without reading the build files). Cover lines come from the cover poster.json; slide lines from carousel.json."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
KEYS = ("heading", "rows", "items", "bullets", "lead", "detail", "name", "value", "change", "headline", "kicker", "dek", "sub", "title", "copy", "lines", "text", "body", "caption", "follow", "closing", "rehook",
        "labels", "line", "cta")


def strings(o, out):
    if isinstance(o, str):
        if o.strip():
            out.append(" ".join(o.split()))
    elif isinstance(o, list):
        for x in o:
            strings(x, out)
    elif isinstance(o, dict):
        for k, v in o.items():
            if k in KEYS:
                strings(v, out)
            elif isinstance(v, dict) and k not in ("palette", "color", "assets", "sources", "checks", "art", "coverTest"):
                strings(v, out)


def main(slug):
    cj = ROOT / "studio/carousels" / slug / "carousel.json"
    spec = json.loads(cj.read_text())
    for i, s in enumerate(spec.get("slides") or [], 1):
        out = []
        if s.get("type") == "cover" and s.get("poster"):
            pj = ROOT / "studio/posters" / s["poster"] / "poster.json"
            if pj.is_file():
                strings(json.loads(pj.read_text()), out)
        strings(s, out)
        seen = []
        for x in out:
            if x not in seen:
                seen.append(x)
        print(f"s{i} [{s.get('type', '?')}]: " + " | ".join(seen))
    if spec.get("caption"):
        print("caption: " + " ".join(str(spec["caption"]).split())[:600])


if __name__ == "__main__":
    main(sys.argv[1])
