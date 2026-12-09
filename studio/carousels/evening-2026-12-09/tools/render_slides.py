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
#s2 .tag{top:150px;width:640px}
#s2 .board{top:452px;width:660px;padding:26px 24px 22px}
#s2 .board .ten{font:600 52px/1 var(--head);color:var(--soft)}
#s2 .board .yr{font:600 56px/1 var(--head)}
#s2 .note{top:900px;width:600px;font:400 31px/1.3 var(--body)}
#s2 .data{top:1000px;width:936px}
#s2 .data .lab{font:600 23px/1.3 var(--body);color:var(--soft)}
#s2 .data .arith{font:600 33px/1.25 var(--body);margin:10px 0 8px}
#s2 .q{top:1122px;width:760px;font:600 32px/1.2 var(--head)}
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
    + blk("tag", escape(c2[0]))
    + blk("board", '<p class="ten">Ten years.</p><div class="rule"></div>'
                   f'<p class="num">₹887 crore</p><p class="yr">a year.</p>')
    + blk("note", escape(c2[1]))
    + blk("data", f'<p class="lab">{escape(s2["labels"][0])}</p>'
                  f'<p class="arith">{escape(c2[2])}</p>'
                  f'<p class="lab">{escape(s2["labels"][1])}</p>')
    + blk("q", escape(s2["openLine"]))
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
asyncio.run(render_html(jobs, measure=False))
from PIL import Image
for n in (2, 3, 4):
    im = Image.open(build / f"slide-{n}.png"); im.resize((1080, 1350), Image.LANCZOS).save(build / f"slide-{n}-1x.png")
    print(n, im.size, "->", (build / f"slide-{n}-1x.png").stat().st_size)
