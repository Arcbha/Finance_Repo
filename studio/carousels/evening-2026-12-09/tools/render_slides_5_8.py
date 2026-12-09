"""Typeset slides 5-8 of the evening carousel over their Seedream harbour paintings (slides 2-4 untouched)."""
import asyncio, json, sys
from html import escape
from pathlib import Path
DIR = Path(__file__).resolve().parents[1]
ROOT = DIR.parents[2]
sys.path.insert(0, str(ROOT / "engine"))
from carousel import render_html

spec = json.loads((DIR / "carousel.json").read_text())
pal = json.loads((DIR / "color.json").read_text())
R = pal["roles"]
C = {k: R[k]["hex"] for k in ("salt", "seaglass", "stone", "ink", "soft", "harbour_night",
                              "soft_dark", "coral", "coral_text", "coral_hi", "kelp_text", "kelp_hi")}
C.update({k: pal[k] for k in ("base", "type", "type_soft", "scrim", "hairline", "accent", "accent_text")})
build = DIR / "build"; build.mkdir(exist_ok=True)
FONT = "/engine/runtime/fonts/library.css"
HEAD, BODY = "Zodiak", "Inter"

STYLE = """
*{box-sizing:border-box}body{margin:0}
.page{position:relative;width:1080px;height:1350px;overflow:hidden;background:var(--ground);color:var(--ink);
  font:400 31px/1.28 var(--body),Arial,sans-serif}
.page[hidden]{display:none}
img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
h1,p,div{margin:0}
.flow{position:absolute;left:72px;right:72px;display:flex;flex-direction:column;gap:24px}
.plate{background:var(--scrim);padding:18px 22px}
h1{font:600 70px/1.05 var(--head)}
.body{font:400 31px/1.28 var(--body)}
.lab{font:600 23px/1.35 var(--body);color:var(--soft)}
.lab p+p{margin-top:16px}
.body+.body{margin-top:16px}
.q{font:600 33px/1.22 var(--head)}
.wrap{display:flex;flex-wrap:wrap;gap:28px 26px}
.fig{display:flex;flex-direction:column;gap:32px;min-width:190px}
.fig b{font:600 56px/1 var(--head)}
.fig span{font:600 21px/1.3 var(--body);color:var(--soft)}
.rule{height:5px;background:var(--accent)}
.follow{font:600 66px/1.04 var(--head)}
/* 5 - the one dark ground, stack bottom over the night harbour */
#s5 .flow{bottom:96px}
#s5 .plate{background:var(--night)}
#s5 h1{color:var(--stone)}
#s5 .fig b{color:var(--kelp_hi)}
#s5 .fig .hot{color:var(--coral_hi)}
#s5 .fig span,#s5 .lab{color:var(--soft_dark)}
/* 6 - a diagonal cascade of separate plates on the lever painting */
#s6 .flow{top:110px}
#s6 .plate{margin-right:150px}
#s6 .plate:nth-child(2){margin-left:86px}
#s6 .plate:nth-child(3){margin-left:172px;margin-right:64px}
#s6 .plate:nth-child(4){margin-left:258px;margin-right:0}
#s6 .q{color:var(--coral_text)}
/* 7 - corner stack: heading top left, the two sentences low left */
#s7 .head{position:absolute;left:72px;right:190px;top:120px}
#s7 .foot{position:absolute;left:72px;right:150px;bottom:180px}
#s7 .plate{display:flex;flex-direction:column;gap:24px}
#s7 .body{font:600 34px/1.3 var(--head)}
/* 8 - end card: the line and its sub line under the porthole */
#s8 .flow{bottom:110px}
#s8 .plate{padding:22px 26px}
#s8 .q{font:600 32px/1.28 var(--body);color:var(--soft)}
"""

def blk(cls, inner):
    return f'<div class="plate {cls}" data-t>{inner}</div>'

pages = {}
s5 = spec["slides"][4]; c5 = [x for x in s5["copy"] if x != "That is the grant. Multiply it by the cap."]
pages[5] = (
    f'<img src="/{s5["seedreamAssets"][0]}" alt="{escape(s5["art"], quote=True)}">'
    + '<div style="position:absolute;left:0;top:0;width:1080px;height:150px;background:linear-gradient(#262B19 0,#262B19 62%,rgba(38,43,25,0))"></div>'
    + '<div class="flow">'
    + blk("head", f'<h1>{escape(s5["heading"])}</h1>')
    + blk("figs wrap", '<div class="fig"><b>160</b><span>mn tonnes a year</span></div>'
                       '<div class="fig"><b class="hot">₹55</b><span>crore grant per mn tonnes</span></div>'
                       '<div class="fig"><b>5</b><span>port clusters</span></div>'
                       '<div class="fig"><b class="hot">18</b><span>island projects</span></div>')
    + blk("", "".join(f'<p class="body">{escape(t)}</p>' for t in c5))
    + blk("lab", "".join(f'<p>{escape(t)}</p>' for t in s5["labels"]))
    + blk("q", escape(s5["openLine"]))
    + '</div>'
)
s6 = spec["slides"][5]; c6 = s6["copy"]
pages[6] = (
    f'<img src="/{s6["seedreamAssets"][0]}" alt="{escape(s6["art"], quote=True)}">'
    + '<div class="flow">'
    + blk("head", f'<h1>{escape(s6["heading"])}</h1>')
    + blk("", f'<div class="body">{escape(c6[0])}</div><div class="rule"></div>')
    + blk("", "".join(f'<p class="body">{escape(t)}</p>' for t in c6[1:]))
    + blk("lab", "".join(f'<p>{escape(t)}</p>' for t in s6["labels"]))
    + blk("q", escape(s6["openLine"]))
    + '</div>'
)
s7 = spec["slides"][6]; c7 = s7["copy"]
pages[7] = (
    f'<img src="/{s7["seedreamAssets"][0]}" alt="{escape(s7["art"], quote=True)}">'
    + f'<div class="head">{blk("", f"<h1>{escape(s7['heading'])}</h1>")}</div>'
    + '<div class="foot">' + blk("", "".join(f'<p class="body">{escape(t)}</p>' for t in c7)) + '</div>'
)
s8 = spec["slides"][7]
pages[8] = (
    f'<img src="/{s8["seedreamAssets"][0]}" alt="{escape(s8["art"], quote=True)}">'
    + '<div style="position:absolute;left:0;top:0;width:1080px;height:140px;background:linear-gradient(#F2F0D8 0,#F2F0D8 60%,rgba(242,240,216,0))"></div>'
    + '<div class="flow">'
    + blk("follow", escape(s8["line"]))
    + blk("q", escape(s8["cta"]))
    + '</div>'
)

def vars_(n):
    if n == 5:
        return (f"--head:{HEAD};--body:{BODY};--ground:{C['harbour_night']};--ink:{C['stone']};--soft:{C['soft_dark']};"
                f"--scrim:{C['harbour_night']};--hairline:{C['soft_dark']};--accent:{C['coral_hi']};--stone:{C['stone']};"
                f"--night:{C['harbour_night']};--kelp_hi:{C['kelp_hi']};--coral_hi:{C['coral_hi']};--soft_dark:{C['soft_dark']}")
    ground = {"6": C["salt"], "7": C["seaglass"], "8": C["salt"]}[str(n)]
    return (f"--head:{HEAD};--body:{BODY};--ground:{ground};--ink:{C['type']};--soft:{C['type_soft']};--scrim:{C['scrim']};"
            f"--hairline:{C['hairline']};--accent:{C['accent']};--coral_text:{C['coral_text']};")
head = f'<!doctype html><html lang="en"><meta charset="utf-8"><link rel="stylesheet" href="{FONT}"><style>{STYLE}</style>'
sections = {n: f'<section class="page" id="s{n}" style="{vars_(n)}" hidden>{pages[n]}</section>' for n in (5, 6, 7, 8)}
(build / "slides-5-8.html").write_text(head + "".join(sections.values()))
jobs = []
for n in (5, 6, 7, 8):
    art = spec["slides"][n - 1]["seedreamAssets"][0]
    doc = (head + sections[n].replace(" hidden>", ">", 1)).replace(f'href="{FONT}"', f'href="{(ROOT / FONT[1:]).as_uri()}"')
    doc = doc.replace(f'src="/{art}"', f'src="{(ROOT / art).as_uri()}"')
    jobs.append((doc, build / f"slide-{n}.png", False))
meas = asyncio.run(render_html(jobs, measure=True))
from PIL import Image
bad = []
for n, m in zip((5, 6, 7, 8), meas):
    im = Image.open(build / f"slide-{n}.png")
    im.resize((1080, 1350), Image.LANCZOS).save(build / f"slide-{n}-1x.png")
    print(f"slide {n}: {im.size} -> 1080x1350, {len(m)} text nodes")
    for x in m:
        if x["x"] < 72 - 0.5 or x["x"] + x["w"] > 1008 + 0.5:
            bad.append(f"s{n} margin '{x['text'][:24]}' x={x['x']:.0f}..{x['x']+x['w']:.0f}")
        if x.get("over"):
            bad.append(f"s{n} clipped '{x['text'][:24]}'")
    rects = sorted((x for x in m if x["w"]), key=lambda x: x["y"])
    for a, b in zip(rects, rects[1:]):
        if b["y"] < a["y"] + a["h"] - 1 and b["x"] < a["x"] + a["w"] - 1 and a["x"] < b["x"] + b["w"] - 1:
            bad.append(f"s{n} overlap '{a['text'][:18]}' / '{b['text'][:18]}'")
print("layout:", "clean" if not bad else "\n  ".join(bad))
