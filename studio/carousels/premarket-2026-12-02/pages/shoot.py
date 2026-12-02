"""pages/N.html → build/slides.html (sections #sN, house convention: engine/spacing.py + carousel audit read it) → build/slide-N.png at 2×.
    python3 studio/carousels/premarket-2026-12-02/pages/shoot.py [N ...]"""
import asyncio, re, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "engine"))
import poster  # noqa: E402

D = ROOT / "studio/carousels/premarket-2026-12-02"
PG = D / "pages"
(D / "build").mkdir(exist_ok=True)
ALL = [2, 3, 4, 5, 6, 7, 8]


def scope(css, n):
    out = []
    for rule in css.split("}"):
        if "{" not in rule:
            continue
        sel, body = rule.split("{", 1)
        sels = []
        for s in sel.split(","):
            s = s.strip()
            if not s or s.startswith("*") or s.startswith("html"):
                continue
            if s.startswith("body"):
                s = "#s%d%s" % (n, s[4:])
            elif re.match(r"\.(dark|light|vio)\b", s):
                s = "#s%d%s" % (n, s)
            else:
                s = "#s%d %s" % (n, s)
            sels.append(s)
        if sels:
            out.append(",".join(sels) + "{" + body + "}")
    return "\n".join(out)


def build():
    base = (PG / "base.css").read_text()
    css, secs = [scope(base, n) for n in ALL], []
    css = []
    for n in ALL:
        h = (PG / f"{n}.html").read_text()
        css.append(scope(base, n))
        for st in re.findall(r"<style>(.*?)</style>", h, re.S):
            css.append(scope(st, n))
        bm = re.search(r'<body class="([^"]*)">\s*<section class="s">(.*?)</section></body>', h, re.S)
        secs.append(f'<section class="s {bm.group(1)}" id="s{n}">{bm.group(2)}</section>')
    doc = ('<!doctype html><html><head><meta charset="utf-8"><link rel="stylesheet" href="/engine/runtime/fonts/library.css"><style>\n'
           'html,body{width:1080px;height:1350px;overflow:hidden;margin:0}\n.s{position:absolute;left:0;top:0;width:1080px;height:1350px;overflow:hidden;display:none}\n.s.on{display:block}\n'
           + "\n".join(css) + '\n</style></head><body>\n' + "\n".join(secs) +
           '\n<script>function show(n){document.querySelectorAll(".s").forEach(e=>e.classList.toggle("on",e.id==="s"+n))}\n'
           'window.posterReady=async()=>{show(parseInt(location.hash.slice(1))||2)};</script></body></html>')
    (D / "build/slides.html").write_text(doc)


if __name__ == "__main__":
    build()
    for n in [int(a) for a in sys.argv[1:]] or ALL:
        spec = {"size": [1080, 1350], "scale": 2, "html": f"build/slides.html#{n}"}
        asyncio.run(poster.shoot(D, spec, D / "build" / f"slide-{n}.png"))
        print("✓ slide", n)
