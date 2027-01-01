import base64,html,json
from pathlib import Path
from PIL import Image
import sys
import re

# Input is a local Studio data snapshot, e.g. the creative-trials folder from the preview PR.
root = Path(sys.argv[1]).resolve()
trials = json.loads((root/"index.json").read_text())["trials"]
meta = [(t["title"],t["slug"],t.get("editorial"),t.get("certification")) for t in trials]
if not all(re.fullmatch("[a-zA-Z0-9_-]+", t[1]) for t in meta):
    raise ValueError("unsafe slug")
page="""<!doctype html><html lang=en><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>Rupee · Creative trials</title>
<style>body{margin:auto;background:#f7f4ee;color:#181e30;font:16px/1.5 system-ui;max-width:1420px;padding:18px}header{border-top:4px solid;padding:12px 0;font-weight:700}h1,h2{font-family:Georgia;line-height:1.08}h1{font-size:clamp(36px,6vw,74px);margin:18px 0}a{color:#143e85}nav{display:flex;gap:12px;flex-wrap:wrap}section{margin-top:36px;border-top:1px solid;padding:16px 0}img{width:100%;display:block}p{max-width:78ch}small{font-weight:bold;color:#99401e}section:target{border-top:4px solid #99401e}summary{cursor:pointer;padding:14px 0}@media(max-width:720px){div{overflow:auto}img{width:1320px;max-width:none}}</style>
<header id=top>The Rupee Magazine &nbsp; / &nbsp; STUDIO &nbsp; + &nbsp; TRIALS</header><h1>Creative review</h1><p>Private offline snapshot · Saved trial grids · Unpublished. Tap a title or scroll. On mobile, swipe across each sheet. Read the top row first.</p><nav>"""
links=[]
for i,(title,slug,editorial,cert) in enumerate(meta,1):
    name=html.escape(title)
    links.append(f'<a href="#t{i}">{i:02} · {name}</a>')
page+=''.join(links)+'</nav>'
for i,(title,slug,editorial,cert) in enumerate(meta,1):
    p=(root/slug/"grid.jpg").resolve()
    if not p.is_relative_to(root):
        raise ValueError("outside snapshot")
    with Image.open(p) as image:
        if image.format!="JPEG":
            raise ValueError(slug)
        image.verify()
    pic=base64.b64encode(p.read_bytes()).decode()
    label='Saved snapshot'
    page+=f'<section id=t{i}><small>{i:02} / {len(meta)} · {label}</small><h2>{html.escape(title)}</h2><div><img loading=lazy alt="{html.escape(slug)}" src="data:image/jpeg;base64,{pic}"></div><details><summary>Saved editorial notes and limitations</summary><p>{html.escape(editorial or "")}</p><p>{html.escape(cert or "")}</p></details><a href="#top">Back to index ↑</a></section>'
with Path(sys.argv[2]).open("x",encoding="utf-8") as out:
    out.write(page+"</html>")
