"""Compose option C's field illustrations and typeset the carousel copy."""
import asyncio
from html import escape
import json
import re
from pathlib import Path
import sys

DIRECTORY = Path(__file__).resolve().parents[1]
ROOT = DIRECTORY.parents[2]
sys.path.insert(0, str(ROOT / "engine"))
from carousel import render_html

spec = json.loads((DIRECTORY / "carousel.json").read_text())
colors = json.loads((DIRECTORY / "color.json").read_text())
font_sheet = (ROOT / "engine/runtime/fonts/library.css").as_uri()
build = DIRECTORY / "build"
build.mkdir(exist_ok=True)

# A separate placement for each composition. The box is also the text backing.
placements = {
    2: ("left:0;top:0;width:1080px;height:752px", "left:72px;right:72px;top:650px"),
    3: ("inset:0;width:1080px;height:1350px", "left:54px;width:738px;bottom:82px"),
    4: ("right:0;top:0;width:660px;height:1350px", "left:54px;width:610px;top:188px"),
    5: ("left:0;bottom:0;width:1080px;height:790px", "right:54px;width:836px;top:134px"),
    6: ("left:0;top:0;width:1080px;height:770px", "left:84px;right:84px;bottom:95px"),
    7: ("left:0;top:0;width:620px;height:1350px", "right:54px;width:610px;bottom:134px"),
    8: ("left:0;bottom:0;width:1080px;height:840px", "left:72px;right:72px;top:141px"),
}

pages = []
sections = []
for number, slide in enumerate(spec["slides"][1:], 2):
    palette = colors["slides"][str(number)]
    ground = palette["palette"]["ground"]
    accent = palette["palette"]["accent"]
    ink = palette["ink"]
    image_style, text_style = placements[number]
    image = (ROOT / slide["seedreamAssets"][0]).as_uri()
    copy = slide["copy"]
    if number == 8:
        text = f'<h1>{escape(copy[0])}</h1><p>{escape(copy[1])}</p>'
    else:
        kicker, headline, body, rehook, *follow = copy
        text = (f'<small>{escape(kicker)}</small><h1>{escape(headline)}</h1>'
                f'<p>{escape(body)}</p><aside>{escape(rehook)}</aside>')
        if follow:
            text += f'<strong>{escape(follow[0])}</strong>'
    doc = f'''<!doctype html>
<html lang="en"><meta charset="utf-8"><link rel="stylesheet" href="{font_sheet}">
<style>
* {{ box-sizing: border-box; }}
body {{ margin: 0; width: 1080px; height: 1350px; overflow: hidden;
  background: {ground}; color: {ink}; font-family: Inter, Arial, sans-serif; }}
img {{ position: absolute; object-fit: cover; {image_style}; }}
article {{ position: absolute; padding: 28px 24px; background: {ground}; {text_style}; }}
h1, p, aside {{ margin: 0; }}
small {{ display: block; font-size: 28px; line-height: 1.2; font-weight: 660; margin-bottom: 26px; }}
h1 {{ font-family: Archivo, Arial, sans-serif; font-size: {132 if number == 2 else 78}px;
  font-weight: 800; line-height: 1; letter-spacing: -.035em; }}
p {{ margin-top: 34px; font-size: 44px; line-height: 1.15; }}
aside {{ margin-top: 34px; font-size: 28px; line-height: 1.2; font-weight: 680; }}
strong {{ display: block; margin-top: 34px; font-size: 30px; line-height: 1.2; color: {accent}; }}
</style>
<img src="{image}" alt="{escape(slide['art'], quote=True)}"><article>{text}</article>
</html>'''
    pages.append((doc, build / f"slide-{number}.png", False))
    css = doc.split("<style>", 1)[1].split("</style>", 1)[0]
    scope = f"#s{number}"
    css = re.sub(r"([^{}]+)\{", lambda match: ", ".join(
        scope if selector.strip() == "body" else f"{scope} {selector.strip()}"
        for selector in match.group(1).split(",")) + "{", css)
    markup = doc.split("</style>", 1)[1].split("</html>", 1)[0]
    markup = markup.replace(image, "/" + slide["seedreamAssets"][0])
    sections.append(f'<style>{css}</style><section id="s{number}" hidden>{markup}</section>')

(build / "slides.html").write_text(
    '<!doctype html><meta charset="utf-8">'
    '<link rel="stylesheet" href="/engine/runtime/fonts/library.css">'
    '<style>body{margin:0}section{position:relative}</style>'
    + "".join(sections)
    + '<script>function show(n){for(const s of document.querySelectorAll("section"))'
    's.hidden=s.id!=="s"+n;}show(2);</script>'
)
asyncio.run(render_html(pages, measure=False))
