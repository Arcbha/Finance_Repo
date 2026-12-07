"""Typeset the evening edition over its approved engraving series."""
import asyncio
from html import escape
import json
from pathlib import Path
import sys

DIRECTORY = Path(__file__).resolve().parents[1]
ROOT = DIRECTORY.parents[2]
sys.path.insert(0, str(ROOT / "engine"))
from carousel import render_html

spec = json.loads((DIRECTORY / "carousel.json").read_text())
palette = json.loads((DIRECTORY / "color.json").read_text())
build = DIRECTORY / "build"
build.mkdir(exist_ok=True)
font = "/engine/runtime/fonts/library.css"
style = """
* { box-sizing: border-box; }
body { margin: 0; }
.page { position: relative; width: 1080px; height: 1350px; overflow: hidden;
  color: var(--ink); background: var(--ground); font: 44px/1.15 Satoshi, Arial, sans-serif; }
.page[hidden] { display: none; }
img { position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; }
header, footer, .numbers, .caption { position: absolute; left: 74px; right: 74px; }
header { top: 143px; background: var(--ground); padding-bottom: 16px; }
h1, p { margin: 0; }
h1 { font: 700 96px/1 Antonio, Arial, sans-serif; }
.tag, .question, .follow, .label { font-size: 28px; font-weight: 700; }
.tag { margin-bottom: 34px; }
.body { margin-top: 36px; }
footer { bottom: 115px; background: var(--ground); padding-top: 17px; }
.follow { margin-top: 28px; color: #8C2141; }
.numbers { top: 441px; }
.data-line { background: var(--ground); margin-bottom: 25px; padding: 14px 0 16px; }
.data-line b { font-weight: 820; }
.bar { background: var(--mark); height: 10px; margin-top: 14px; width: var(--width); }
#s2 .numbers { top: 426px; right: 520px; }
#s2 .data-line { margin-bottom: 205px; }
#s2 .numbers .tag { position: absolute; top: 630px; background: var(--ground); padding: 8px 0; }
#s3 .numbers { top: 426px; }
#s3 img { top: 225px; height: 1120px; object-fit: contain; }
#s3 .numbers .tag { display: inline-block; background: var(--ground); }
#s3 header, #s7 header { background: transparent; }
#s3 .data-line { display: inline-block; width: 48%; margin-right: 2%; }
#s4 header { right: 210px; }
#s5 header { left: 124px; text-align: right; }
#s6 .numbers { top: 1005px; display: flex; gap: 42px; }
#s6 .data-line { flex: 1; }
#s6 .label, #s7 .label { display: block; margin-bottom: 31px; }
#s7 .numbers { top: 417px; }
#s7 .data-line { padding: 12px 0; }
#s7 .caption { top: 728px; width: 640px; background: var(--ground); }
#s7 img { top: 255px; }
#s8 img { mask-image: linear-gradient(transparent 95px, black 150px); }
#s8 { background: #1F2D21; }
#s8 header { top: 510px; text-align: center; left: 138px; right: 138px; background: transparent; padding: 24px 32px; }
"""

def reading(label, value, width=None, mark=""):
    bar = f'<div class="bar" style="--width:{width}%;--mark:{mark}"></div>' if width else ""
    return f'<div class="data-line"><span class="label">{label}</span> <b>{value}</b>{bar}</div>'

sections = []
for n, slide in enumerate(spec["slides"][1:], 2):
    colors = palette["slides"][str(n)]
    ground = colors["palette"]["ground"]
    ink = colors["ink"]
    kicker = slide["copy"][0] if n < 8 else ""
    body = slide["copy"][2] if n in (4, 5) else slide["cta"] if n == 8 else ""
    tag = f'<p class="tag">{escape(kicker)}</p>' if kicker else ""
    if n in (4, 5):
        tag = f'<p class="tag">{escape(kicker)} · July–September 2026</p>'
    paragraph = f'<p class="body">{escape(body)}</p>' if body else ""
    question = f'<p class="question">{escape(slide["openLine"])}</p>' if slide.get("openLine") else ""
    follow = f'<p class="follow">{escape(slide["copy"][-1])}</p>' if n == 3 else ""
    footer = f'<footer>{question}{follow}</footer>' if question or follow else ""
    if n == 2:
        data = reading("Fixed investment", "10.4%", 100, "#E06A1B") + reading("Household spending", "7.1%", 7.1 / 10.4 * 100, "#8C2141")
        data += '<p class="tag">Real growth from a year earlier</p>'
    elif n == 3:
        data = reading("Household spending", "₹55.40", 55.4, "#8C2141") + reading("Fixed investment", "₹35.80", 35.8, "#E06A1B")
        data += '<p class="tag">Per ₹100 of GDP at current prices.</p>'
    elif n == 6:
        data = reading("Larsen &amp; Toubro Limited", "+0.96%") + reading("Hindustan Unilever Limited", "+0.95%")
    elif n == 7:
        data = reading("April–June → July–September 2026", "Fixed investment 11.9% → 10.4%") + reading("Household spending", "7.1% in both quarters")
    else:
        data = ""
    numbers = f'<div class="numbers">{data}</div>' if data else ""
    caption = '<p class="caption">The next GDP release will show whether the gap narrowed again.</p>' if n == 7 else ""
    image = "/" + slide["seedreamAssets"][0]
    sections.append(
        f'<section class="page" id="s{n}" style="--ground:{ground};--ink:{ink}" hidden>'
        f'<img src="{image}" alt="{escape(slide["art"], quote=True)}">'
        f'<header>{tag}<h1>{escape(slide["heading"])}</h1>{paragraph}</header>'
        f'{numbers}{caption}{footer}</section>'
    )

head = f'<!doctype html><html lang="en"><meta charset="utf-8"><link rel="stylesheet" href="{font}"><style>{style}</style>'
(build / "slides.html").write_text(
    head + "".join(sections)
    + '<script>function show(n){for(const s of document.querySelectorAll("section"))s.hidden=s.id!=="s"+n;}show(2);</script>'
)
selected = {int(number) for number in sys.argv[1:]}
pages = []
for n, section in enumerate(sections, 2):
    if selected and n not in selected:
        continue
    doc = (head + section.replace(" hidden>", ">", 1)).replace(f'href="{font}"', f'href="{(ROOT / font[1:]).as_uri()}"')
    asset = spec["slides"][n - 1]["seedreamAssets"][0]
    doc = doc.replace(f'src="/{asset}"', f'src="{(ROOT / asset).as_uri()}"')
    pages.append((doc, build / f"slide-{n}.png", False))
asyncio.run(render_html(pages, measure=False))
