"""Typeset slides 2-4 of the evening carousel over their Seedream harbour paintings."""
import asyncio, json, sys
from html import escape
from pathlib import Path
DIR = Path(__file__).resolve().parents[1]
ROOT = DIR.parents[2]
sys.path.insert(0, str(ROOT / "engine"))
from carousel import render_html

spec = json.loads((DIR / "carousel.json").read_text())
pal = json.loads((DIR / "color.json").read_text())
T = {k: pal[k] for k in ("base", "type", "type_soft", "scrim", "hairline", "accent", "accent_text", "gain", "counter")}
build = DIR / "build"; build.mkdir(exist_ok=True)
FONT = "/engine/runtime/fonts/library.css"
HEAD, BODY = "Zodiak", "Inter"

STYLE = """
*{box-sizing:border-box}body{margin:0}
.page{position:relative;width:1080px;height:1350px;overflow:hidden;background:var(--ground);color:var(--ink);
  font:400 33px/1.32 var(--body),Arial,sans-serif}
.page[hidden]{display:none}
img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
h1,p{margin:0}
.blk{position:absolute;left:72px;background:var(--scrim);padding:16px 20px}
.tag{font:600 25px/1.3 var(--body);color:var(--soft)}
h1{font:600 82px/1.02 var(--head)}
.num{font:600 138px/0.9 var(--head);letter-spacing:-2px}
.soft{color:var(--soft)}
.rule{height:5px;background:var(--accent);margin:14px 0 12px}
.lead{font:600 34px/1.3 var(--body)}
.follow{font:600 38px/1.2 var(--head);color:var(--accent_text)}
.strip{background:var(--ground);border-top:2px solid var(--hairline);padding-top:16px}
#s2 .flow{position:absolute;left:72px;top:150px;width:936px}
#s2 .blk{position:static;left:auto;padding:16px 20px}
#s2 .tag{margin-top:0;font:600 26px/1.3 var(--body);color:var(--soft)}
#s2 .board{margin-top:28px;padding:24px 24px 22px}
#s2 .board .ten{font:600 52px/1 var(--head);color:var(--soft)}
#s2 .board .rule{margin:20px 0 12px}
#s2 .board .num{font:600 132px/0.92 var(--head);letter-spacing:-2px}
#s2 .board .yr{margin-top:16px;font:600 52px/1 var(--head)}
#s2 .note{margin-top:16px;font:400 32px/1.3 var(--body)}
#s2 .data{margin-top:24px}
#s2 .data .lab{font:600 23px/1.3 var(--body);color:var(--soft)}
#s2 .data .arith{font:600 32px/1.25 var(--body);margin:14px 0 12px}
#s2 .q{margin-top:24px;font:600 32px/1.2 var(--head)}
#s3 .head{top:150px;width:800px}
#s3 .body{top:640px;width:700px}
#s3 .body p+p{margin-top:15px}
#s3 .followwrap{bottom:110px;width:936px;padding-bottom:12px}
#s3 .followline{font:400 23px/1.3 var(--body);color:var(--soft);margin-top:9px}
#s4 .head{top:150px;width:740px}
#s4 .c{width:790px}
#s4 .c1{top:636px}#s4 .c2{top:762px}#s4 .c3{top:862px}
#s4 .hot{color:var(--accent_text);font-weight:700}
#s4 .lab{top:990px;width:860px;font:600 23px/1.3 var(--body);color:var(--soft)}
#s4 .q{top:1058px;width:880px;font:600 32px/1.2 var(--head)}
"""

def blk(cls, inner, style=""):
    return f'<div class="blk {cls}" style="{style}">{inner}</div>'

pages = {}
s2 = spec["slides"][1]; c2 = s2["copy"]
pages[2] = (
    f'<img src="/{s2["seedreamAssets"][0]}" alt="{escape(s2["art"], quote=True)}">'
    + '<div class="flow">'
    + blk("tag", f'<p data-t data-role="kicker">{escape(c2[0])}</p>')
    + blk("board", '<p class="ten" data-t data-role="heading">Ten years.</p><div class="rule"></div>'
                   f'<p class="num" data-t data-role="figure">₹887 crore</p>'
                   '<p class="yr" data-t data-role="figure">a year.</p>')
    + blk("note", f'<p data-t data-role="caption">{escape(c2[1])}</p>')
    + blk("data", f'<p class="lab" data-t data-role="data">{escape(s2["labels"][0])}</p>'
                  f'<p class="arith" data-t data-role="data">{escape(c2[2])}</p>'
                  f'<p class="lab" data-t data-role="data">{escape(s2["labels"][1])}</p>')
    + blk("q", f'<p data-t data-role="rehook">{escape(s2["openLine"])}</p>')
    + '</div>'
)
s3 = spec["slides"][2]; c3 = s3["copy"]
pages[3] = (
    f'<img src="/{s3["seedreamAssets"][0]}" alt="{escape(s3["art"], quote=True)}">'
    + blk("head", f'<h1>{escape(s3["heading"])}</h1>')
    + blk("body", "".join(f'<p>{escape(t)}</p>' for t in c3[:3]))
    + blk("followwrap strip", f'<p class="follow">{escape(c3[3])}</p>'
                              f'<p class="followline">{escape(c3[4])}</p>')
)
s4 = spec["slides"][3]; c4 = s4["copy"]
pages[4] = (
    f'<img src="/{s4["seedreamAssets"][0]}" alt="{escape(s4["art"], quote=True)}">'
    + blk("head", f'<h1>{escape(s4["heading"])}</h1>')
    + blk("c c1", escape(c4[0]))
    + blk("c c2", f'<span class="hot">Both sit outside.</span> {escape(c4[1][len("Both sit outside. "):])}')
    + blk("c c3", escape(c4[2]))
    + blk("lab", escape(s4["labels"][0]))
    + blk("q", escape(s4["openLine"]))
)

vars_ = f"--head:{HEAD};--body:{BODY};--ground:{T['base']};--ink:{T['type']};--soft:{T['type_soft']};--scrim:{T['scrim']};--hairline:{T['hairline']};--accent:{T['accent']};--accent_text:{T['accent_text']}"
head = f'<!doctype html><html lang="en"><meta charset="utf-8"><link rel="stylesheet" href="{FONT}"><style>{STYLE}</style>'
sections = {n: f'<section class="page" id="s{n}" style="{vars_}" hidden>{pages[n]}</section>' for n in (2, 3, 4)}
(build / "slides.html").write_text(head + "".join(sections.values()) + "<script>show()</script>")
jobs = []
for n in (2, 3, 4):
    doc = (head + sections[n].replace(" hidden>", ">", 1)).replace(f'href="{FONT}"', f'href="{(ROOT / FONT[1:]).as_uri()}"')
    doc = doc.replace(f'src="/{spec["slides"][n-1]["seedreamAssets"][0]}"',
                      f'src="{(ROOT / spec["slides"][n-1]["seedreamAssets"][0]).as_uri()}"')
    jobs.append((doc, build / f"slide-{n}.png", False))
meas = asyncio.run(render_html(jobs, measure=True))
from PIL import Image
for n, m in zip((2, 3, 4), meas):
    im = Image.open(build / f"slide-{n}.png"); im.resize((1080, 1350), Image.LANCZOS).save(build / f"slide-{n}-1x.png")
    print(n, im.size, "->", (build / f"slide-{n}-1x.png").stat().st_size, f"· {len(m)} text nodes")

bad = []
for x in meas[0]:                                  # slide 2: margins, clipping, bottom safe area
    if x["x"] < 72 - 0.5 or x["x"] + x["w"] > 1008 + 0.5:
        bad.append(f"s2 margin '{x['text'][:24]}' x={x['x']:.0f}..{x['x'] + x['w']:.0f}")
    if x["y"] + x["h"] > 1280 + 0.5:
        bad.append(f"s2 past safe area '{x['text'][:24]}' bottom={x['y'] + x['h']:.0f}")
    if x.get("over"):
        bad.append(f"s2 clipped '{x['text'][:24]}'")
rects = sorted((x for x in meas[0] if x["w"]), key=lambda x: x["y"])
for a, b in zip(rects, rects[1:]):                 # no two text blocks may touch
    if b["y"] < a["y"] + a["h"] - 1 and b["x"] < a["x"] + a["w"] - 1 and a["x"] < b["x"] + b["w"] - 1:
        bad.append(f"s2 overlap '{a['text'][:18]}' / '{b['text'][:18]}'")
    gap = b["y"] - (a["y"] + a["h"])               # kicker→heading 28, heading→figure 32, figure→caption 12,
    NEED = [28, 32, 12, 12, 24, 12, 12, 24]        # caption→body 24, body→rehook 24, min 12 inside a plate
    i = rects.index(a)
    need = NEED[i] if i < len(NEED) else 12
    if gap < need - 0.5:
        bad.append(f"s2 gap {gap:.0f}<{need} '{a['text'][:18]}' / '{b['text'][:18]}'")
print("layout:", "clean" if not bad else "\n  ".join(bad))
print("s2 boxes:", " | ".join(f"{x['y']:.0f}+{x['h']:.0f}={x['y']+x['h']:.0f} {x['text'][:14]}" for x in rects))
