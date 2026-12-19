#!/usr/bin/env python3
"""Slides 2-3 (the chosen option a): copy concepts/a-N.html into studio/posters/<slug>-sN/poster.html (assets path fixed) and shoot poster.jpg."""
import subprocess
from pathlib import Path
R = Path(__file__).resolve().parents[4]
S = "midday-2026-12-02-2"
for n in (2, 3):
    d = R / "studio/posters" / f"{S}-s{n}"
    d.mkdir(exist_ok=True)
    h = (R / f"studio/posters/{S}-cover/concepts/a-{n}.html").read_text().replace("../assets/", f"../{S}-cover/assets/")
    (d / "poster.html").write_text(h)
    subprocess.run(["python3", str(R / f"studio/carousels/{S}/tools/shoot_page.py"), f"studio/posters/{S}-s{n}/poster.html", str(d / "poster.jpg")], check=True, cwd=R)
    print(d)
