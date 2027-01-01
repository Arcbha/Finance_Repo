"""Export a local creative-trials directory to a private, self-contained HTML file."""
import base64
from html import escape
import json
from pathlib import Path
import re
import sys

from PIL import Image


def provenance(t):
    # Offline describes the inputs, not who wrote the text.
    note = " ".join(str(t.get(k) or "") for k in ("title", "certification", "editorial"))
    if re.search(r"by hand|hand[- ](?:written|edited)|manually (?:written|edited)", note, re.I):
        return "Manual edits"
    if "redrawn by the engine" in note:
        return "Engine replay"
    return t.get("kind") or "Saved trial"


def reader_status(r):
    if r.get("score") is None:
        return "No reader score"
    version = "Marked current in snapshot" if r.get("current") is True else "Earlier or unverified version"
    return f"{version} · {r['score']}/{r.get('of',5)}"


def assessment(scores, key, name):
    card = scores.get(key) or {}
    rows = card.get("rows") or []
    if not rows:
        return f"<p>{name} · No saved assessment</p>"
    items = []
    for row in rows:
        slides = ", ".join(map(str, row.get("slides") or []))
        items.append(f'<li><b>{escape(str(row.get("what","")))}</b> · {escape(str(row.get("mark","")))}'
                     f'<br>{escape(str(row.get("why","")))} <em>{("Slides " + escape(slides)) if slides else ""}</em></li>')
    return (f'<details><summary>{name} · {len(items)} checks</summary>'
            f'<p>{escape(str(card.get("by") or ""))}</p><ul>{"".join(items)}</ul></details>')


STYLE = """
*{box-sizing:border-box}body{margin:auto;background:#f7f4ee;color:#181e30;font:16px/1.5 system-ui;max-width:1420px;padding:16px;overflow-wrap:anywhere}
header{border-top:4px solid;padding:12px 0;font-weight:700}h1,h2{font-family:Georgia;line-height:1.08}
h1{font-size:clamp(36px,6vw,74px);margin:18px 0}a{color:#143e85}
nav{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,290px),1fr));gap:8px}
nav a{background:#fff;padding:12px;border-radius:6px;text-decoration:none}
section{margin-top:36px;border-top:1px solid;padding:16px 0}img{width:100%;display:block}
p,li{max-width:78ch}li{margin-bottom:12px}small,em{font-weight:bold;color:#893418}
summary{cursor:pointer;padding:12px 0;font-weight:600}details{border-top:1px solid #bbb}
section:target{border-top:4px solid #99401e}.sheet{overflow:auto}.snap{display:none}
@media(max-width:800px){.sheet{scroll-snap-type:x mandatory}.strip{position:relative;width:400%}
.snap{display:block;position:absolute;top:0;width:25%;height:100%;scroll-snap-align:start;pointer-events:none}
.snap:nth-of-type(2){left:25%}.snap:nth-of-type(3){left:50%}.snap:nth-of-type(4){left:75%}}
"""


STYLE += """
fieldset{display:none}
@supports selector(body:has(input:checked)){
fieldset{display:flex;flex-wrap:wrap;gap:4px;border:0;padding:6px 0;position:relative;background:#f7f4ee;z-index:1}
label{position:relative;background:white;padding:9px;border-radius:4px;min-width:36px;text-align:center;cursor:pointer}
label input{position:absolute;opacity:0;width:1px;height:1px}
label:has(:checked){background:#181e30;color:white}label:focus-within{outline:3px solid #b54d19}
section{scroll-margin-top:110px}
body:has(#all:checked) .strip{width:100%}
body:has(.single:checked) .sheet{position:relative;overflow:clip;max-width:440px;aspect-ratio:var(--ratio);margin:auto}
body:has(.single:checked) .strip{position:absolute;top:0;left:0;width:400%;transform:translate(var(--x),var(--y))}
body:has(.single:checked) .snap{display:none}
body:has(.single:checked) .ineligible .sheet{aspect-ratio:auto}
body:has(.single:checked) .ineligible .strip{position:relative;width:100%;transform:none}
@media(min-width:920px){
body:has(.single:checked) main{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:20px}}
}
"""
for n in range(8):
    STYLE += f"body:has(#s{n+1}:checked){{--x:{-25*(n%4)}%;--y:{-50*(n//4)}%}}"


def controls():
    options = [("all", "Grid"), ("swipe", "Swipe")] + [(f"s{i}", str(i)) for i in range(1,9)]
    labels = "".join(f'<label><input type="radio" name="mode" id="{key}" '
                     f'class="{"single" if name.isdigit() else "mode"}" '
                     f'aria-label="{"Slide " if name.isdigit() else ""}{name}" '
                     f'{"checked" if key == "all" else ""}>{name}</label>' for key,name in options)
    return f'<fieldset aria-label="Compare saved slides">{labels}</fieldset>'


def render(root):
    root = root.resolve()
    trials = json.loads((root/"index.json").read_text())["trials"]
    links, sections = [], []
    for i,t in enumerate(trials,1):
        slug = t["slug"]
        path = (root/slug/"grid.jpg").resolve()
        if not re.fullmatch("[a-zA-Z0-9_-]+",slug) or not path.is_relative_to(root):
            raise ValueError("unsafe slug")
        with Image.open(path) as image:
            if image.format != "JPEG":
                raise ValueError(slug)
            w,h = image.size
            image.verify()
        pic = base64.b64encode(path.read_bytes()).decode()
        label,title = escape(provenance(t)),escape(t["title"])
        scores = t.get("scores") or {}
        reader = scores.get("reader") or {}
        complete = len(t.get("slides") or []) == 8 and abs(w/h - 1.6) < .05
        mode = "complete" if complete else "ineligible"
        note = "" if complete else "<p>Comparison sheet · shown in full at every slide number.</p>"
        links.append(f'<a href="#t{i}"><small>{i:02} · {label}</small><br>{title}</a>')
        sections.append(f'''<section id="t{i}" class="{mode}" style="--ratio:{w}/{2*h}"><small>{i:02} / {len(trials)} · {label}</small>
<h2>{title}</h2><p>{escape(reader_status(reader))} · <a href="#top">Index ↑</a></p>{note}
<div class="sheet" tabindex="0" aria-label="Scroll across the saved slides"><div class="strip">
<img loading="lazy" style="aspect-ratio:{w}/{h}" alt="{title}" src="data:image/jpeg;base64,{pic}">
{'<span class="snap"></span>'*4}</div></div>
<p>{escape(str(reader.get("note") or ""))}</p>
{assessment(scores,"copy","Copy")}{assessment(scores,"visual","Visual")}
<details><summary>Source notes and limitations</summary>
<p>{escape(t.get("editorial") or "")}</p><p>{escape(t.get("certification") or "")}</p></details>
<a href="#top">Back to index ↑</a></section>''')
    return f'''<!doctype html><html lang=en><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1">
<title>Rupee · Creative trials</title><style>{STYLE}</style><header id=top>The Rupee Magazine · STUDIO</header>
<h1>Creative trials</h1><p>Private offline snapshot · {len(trials)} unpublished trials. Choose a slide number to compare the same position across stories. Grid shows the whole post. Swipe zooms columns on mobile. Read the top row first. Stills only. Ratings belong to the versions indicated.</p>
<nav>{"".join(links)}</nav>{controls()}<main>{"".join(sections)}</main></html>'''


if __name__ == "__main__":
    result = render(Path(sys.argv[1]))
    with Path(sys.argv[2]).open("x",encoding="utf-8") as out:
        out.write(result)
