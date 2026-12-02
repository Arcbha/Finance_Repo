"""Slides 2 and 3 = the chosen option a's pages (concepts/a-2.html, a-3.html) moved into build/ with absolute asset paths."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
C = ROOT / "studio/posters/midday-2026-12-02-cover/concepts"
B = ROOT / "studio/carousels/midday-2026-12-02/build"
B.mkdir(exist_ok=True)
for src, dst in (("a-2.html", "slide-2.html"), ("a-3.html", "slide-3.html")):
    h = (C / src).read_text().replace("../assets/", "/studio/posters/midday-2026-12-02-cover/assets/")
    (B / dst).write_text(h)
    print(dst)
