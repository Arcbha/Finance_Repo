#!/usr/bin/env python3
"""Compose build/slide-2..8.png (1080x1350) for evening-2026-12-10.

Art (assets/seedream/slide-N.png, 1280x1600 = same 4:5) is placed full-bleed, then a paper
plate (colorist tokens only) carries the typeset heading / copy. Chrome (top-bar wordmark,
n/N, spine, swipe footer) is burnt by engine/carousel.py, so it is deliberately left out here:
slide margins keep the top 140px and bottom 130px clear of type.
"""
import json, pathlib
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parents[1]
C = json.loads((ROOT / "carousel.json").read_text())
COL = json.loads((ROOT / "color.json").read_text())
PAPER = COL.get("paper") or "#FAF7FD"
INK = COL["type"]              # #231A33
SOFT = COL["type_soft"]        # #5D5470
PLUM = COL["accent"]           # #8A1F6B
GROUND = COL["ground"]         # ["#EEE8F6", "#E3DAF0"]
SCRIM = COL.get("scrim", "rgba(238,232,246,0.88)")
HAIR = COL.get("hairline", "rgba(35,26,51,0.16)")
W, H = 1080, 1350
M = 84

HEAD_FONT = "'Archivo','Inter',system-ui,sans-serif"
BODY_FONT = "'Inter',system-ui,sans-serif"

ACCENT = {2: "only", 3: "no", 4: "quiet", 5: "suspended", 6: "old", 7: "which", 8: "Rupee"}


def acc(text, word):
    """Wrap one word of a heading in the plum accent span."""
    if not word:
        return esc(text)
    low, w = text.lower(), word.lower()
    i = low.find(w)
    if i < 0:
        return esc(text)
    return esc(text[:i]) + f'<span style="color:{PLUM}">{esc(text[i:i+len(w)])}</span>' + esc(text[i + len(w):])


def esc(t):
    return (t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))


def head(sl, size=84, lh=1.06):
    return (f'<h2 style="font-family:{HEAD_FONT};font-weight:800;font-size:{size}px;line-height:{lh};'
            f'letter-spacing:-0.02em;color:{INK};margin:0 0 36px">{acc(sl["heading"], ACCENT.get(N))}</h2>')


def openln(sl, size=46):
    o = sl.get("openLine")
    return (f'<p style="font-family:{BODY_FONT};font-weight:700;font-size:{size}px;line-height:1.2;'
            f'color:{PLUM};margin:0 0 36px">{esc(o)}</p>') if o else ""


def body(sl, size=44, lh=1.35):
    out = []
    for c in sl.get("copy", []):
        if c == sl.get("openLine"):
            continue
        out.append(f'<p style="font-family:{BODY_FONT};font-weight:600;font-size:{size}px;line-height:{lh};'
                   f'color:{INK};margin:0 0 16px">{esc(c)}</p>')
    return "".join(out)


def plate(x, y, w, h, extra=""):
    return (f'position:absolute;left:{x}px;top:{y}px;width:{w}px;height:{h}px;'
            f'background:{PAPER};border:1px solid {HAIR};{extra}')


def page(sl, inner, bg=""):
    art = (ROOT / "assets/seedream" / f"slide-{N}.png").resolve().as_uri()
    return f"""<html><head><meta charset="utf-8"></head>
<body style="margin:0;width:{W}px;height:{H}px;overflow:hidden;position:relative;background:{PAPER}">
<img src="{art}" style="position:absolute;left:0;top:0;width:{W}px;height:{H}px;object-fit:cover">
{bg}{inner}</body></html>"""


def build(n, sl):
    global N
    N = n
    lay = sl["layout"]
    if n == 2:      # frame-in-frame — plate on the clean left half, art framed on the right
        bg = (f'<div style="{plate(48,150,660,1030)}"></div>'
              f'<div style="position:absolute;left:748px;top:150px;width:284px;height:1030px;'
              f'border:2px solid {PLUM}"></div>')
        inner = (f'<div style="position:absolute;left:{48+56}px;top:200px;width:548px">'
                 f'{head(sl,76)}{openln(sl,42)}{body(sl,42)}</div>')
    elif n == 3:    # split-vertical — type in the clean lilac half, plum follow footer, no arrow
        bg = (f'<div style="position:absolute;left:0;top:0;width:560px;height:{H}px;'
              f'background:linear-gradient(180deg,{GROUND[0]},{GROUND[1]})"></div>'
              f'<div style="position:absolute;left:558px;top:0;width:2px;height:{H}px;'
              f'background:{HAIR}"></div>')
        inner = (f'<div style="position:absolute;left:{M}px;top:210px;width:400px">'
                 f'{head(sl,70)}{openln(sl,40)}{body(dict(sl,copy=[c for c in sl.get("copy",[]) if not c.startswith("Follow")][:3]),38,1.3)}</div>'
                 f'<div style="position:absolute;left:{M-12}px;top:1050px;width:440px;height:236px;'
                 f'background:{GROUND[1]};border:1px solid {HAIR};transform:rotate(-1.2deg)">'
                 f'<div style="position:absolute;left:16px;top:110px;width:12px;height:12px;'
                 f'border-radius:50%;background:{PAPER};border:1px solid {HAIR}"></div>'
                 f'<div style="position:absolute;left:40px;top:0;width:1px;height:236px;'
                 f'background:{HAIR}"></div>'
                 f'<p style="position:absolute;left:56px;top:22px;width:370px;font-family:{BODY_FONT};'
                 f'font-weight:600;font-size:28px;line-height:1.3;color:{PLUM};margin:0">'
                 f'Follow The Rupee Magazine<br><span style="font-weight:500;color:{INK}">{esc(sl.get("followLine",""))}</span></p></div>')
    elif n == 4:    # split-horizontal — paper band across the top, table art below
        bg = f'<div style="{plate(0,140,1080,600)}"></div>'
        inner = (f'<div style="position:absolute;left:{M}px;top:180px;width:{W-2*M}px;'
                 f'display:flex;gap:52px">'
                 f'<div style="width:520px">{head(sl,76)}{openln(sl,40)}</div>'
                 f'<div style="width:424px;padding-top:8px">{body(sl,40)}</div></div>')
    elif n == 5:    # annotated-object — type on the top plate, one callout line to the object
        bg = (f'<div style="{plate(0,140,1080,540)}"></div>'
              f'<div style="position:absolute;left:{M+40}px;top:686px;width:2px;height:150px;'
              f'background:{PLUM}"></div>'
              f'<div style="position:absolute;left:{M+40}px;top:836px;width:14px;height:14px;'
              f'border-radius:50%;background:{PLUM}"></div>')
        inner = (f'<div style="position:absolute;left:{M}px;top:176px;width:{W-2*M}px">'
                 f'{head(sl,70)}<div style="display:flex;gap:40px">'
                 f'<div style="width:340px">{openln(sl,38)}</div>'
                 f'<div style="width:560px">{body(sl,36,1.3)}</div></div></div>')
    elif n == 6:    # diagonal — slanted paper plate carrying the route type
        bg = (f'<div style="position:absolute;inset:0;background:{PAPER};'
              f'clip-path:polygon(0 780px,1080px 600px,1080px 1350px,0 1350px)"></div>'
              f'<div style="position:absolute;left:0;top:0;width:1080px;height:1350px;'
              f'clip-path:polygon(0 782px,1080px 602px,1080px 604px,0 784px);'
              f'background:{PLUM}"></div>')
        inner = (f'<div style="position:absolute;left:{M}px;top:860px;width:{W-2*M}px">'
                 f'{head(sl,84)}{body(sl,44)}</div>')
    elif n == 7:    # statement — type dominant on the clean centre, scrim only under the small copy
        bg = (f'<div style="{plate(0,150,1080,430)}"></div>'
              f'<div style="position:absolute;left:{M-24}px;top:700px;width:{W-2*M+48}px;'
              f'height:210px;background:{SCRIM}"></div>')
        inner = (f'<div style="position:absolute;left:{M+16}px;top:210px;width:{W-2*M-32}px">'
                 f'<h2 style="font-family:{HEAD_FONT};font-weight:800;font-size:96px;line-height:1.02;'
                 f'letter-spacing:-0.03em;color:{INK};margin:0">{acc(sl["heading"], ACCENT[7])}</h2></div>'
                 f'<div style="position:absolute;left:{M+16}px;top:728px;width:{W-2*M-32}px">'
                 f'{body(sl,44,1.3)}</div>')
    else:           # 8 centered-poster — wordmark centred, follow line under it
        line = sl.get("line") or "Follow The Rupee Magazine"
        cta = sl.get("cta") or ""
        bg = (f'<div style="position:absolute;left:{M}px;top:420px;width:{W-2*M}px;height:430px;'
              f'background:{SCRIM}"></div>')
        inner = (f'<div style="position:absolute;left:{M}px;top:470px;width:{W-2*M}px;text-align:center">'
                 f'<h2 style="font-family:{HEAD_FONT};font-weight:800;font-size:92px;line-height:1.04;'
                 f'letter-spacing:-0.03em;color:{INK};margin:0 0 36px">'
                 f'{esc("The ")}<span style="color:{PLUM}">Rupee</span>{esc(" Magazine")}</h2>'
                 f'<p style="font-family:{BODY_FONT};font-weight:700;font-size:46px;line-height:1.3;'
                 f'color:{INK};margin:0 0 36px">{esc(line)}</p>'
                 f'<p style="font-family:{BODY_FONT};font-weight:600;font-size:30px;line-height:1.3;'
                 f'color:{SOFT};margin:0">{esc(cta)}</p></div>')
    if n in (4, 6):
        bg = f'<div style="position:absolute;left:0;top:0;width:{W}px;height:132px;background:{PAPER}"></div>' + bg
    return page(sl, inner, bg)


def main():
    SEC = []
    slides = C["slides"]
    jobs = [(n, slides[n - 1]) for n in range(2, 9)]
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": W, "height": H}, device_scale_factor=1)
        for n, sl in jobs:
            html = build(n, sl)
            import re as _re
            html = _re.sub(r'<h([12]) ', r'<h\1 data-t="headline" ', html)
            html = _re.sub(r'<p style=', r'<p data-t="copy" style=', html)
            (ROOT / "build" / f"_src-{n}.html").write_text(html)
            _m = __import__("re").search(r"<body([^>]*)>(.*)</body>", html, __import__("re").S)
            _in = _m.group(2) if _m else html
            _in = _in.replace(ROOT.as_uri() + "/", f"/studio/carousels/{ROOT.name}/")
            SEC.append(f'<section class="page" id="s{n}" hidden style="position:relative;width:{W}px;'
                       f'height:{H}px;overflow:hidden">{_in}</section>')
            (ROOT / "build" / "slides.html").write_text(
                '<!doctype html><html><head><meta charset="utf-8"><style>html,body{margin:0;padding:0}'
                'h1,h2,h3,p{margin:0}</style></head><body>' + "".join(SEC) +
                "<script>function show(k){var p=document.querySelectorAll('.page');"
                "for(var i=0;i<p.length;i++){p[i].hidden=(p[i].id!=='s'+k);}}</script></body></html>")
            FONTS = (ROOT.parents[2] / "engine/runtime/fonts/library.css").as_uri()
            fh = html.replace('<head><meta charset="utf-8">', f'<head><meta charset="utf-8"><link rel="stylesheet" href="{FONTS}">', 1)
            fh = fh.replace('src="/studio/', 'src="' + ROOT.parents[2].as_uri() + '/studio/')
            (ROOT / "build" / f"_render-{n}.html").write_text(fh)
            pg.goto((ROOT / "build" / f"_render-{n}.html").as_uri())
            pg.evaluate("document.fonts.ready.then(()=>1)")
            pg.wait_for_timeout(600)
            out = ROOT / "build" / f"slide-{n}.png"
            pg.screenshot(path=str(out))
            from PIL import Image
            im = Image.open(out)
            if im.size != (W, H):
                im = im.resize((W, H), Image.LANCZOS)
                im.save(out)
            print("wrote", out, im.size)
        b.close()


if __name__ == "__main__":
    main()
