#!/usr/bin/env python3
import json
from pathlib import Path
p = Path(__file__).resolve().parents[1] / "carousel.json"
d = json.loads(p.read_text())
d["slides"][0]["clip"] = {"src": "studio/posters/midday-2026-12-02-2-cover/loop.mp4", "from": 0, "to": 4, "y": 0.5}
d["status"] = "final"
p.write_text(json.dumps(d, indent=1, ensure_ascii=False))
