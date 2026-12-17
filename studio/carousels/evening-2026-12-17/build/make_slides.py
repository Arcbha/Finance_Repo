#!/usr/bin/env python3
"""Build build/slides.html — slides 2–8 as grammar sections (#s2 … #s8) — and shoot build/slide-N.png.

Every section links engine/runtime/grammar.css. Colours come only from color.json (the colorist's tokens).
Pictures are the existing Seedream stamp art (assets/seedream/slide-N.png, 1280×1600, drawn at 1080×1350 = the same 4:5
frame, so no crop is taken). Each slide is: the art as one picture layer, a solid plate in the ground colour over the
part of the art that is not the picture zone, and the words on the plate. Text never sits over the art.

  python3 build/make_slides.py          -> build/slides.html
  python3 build/make_slides.py --shoot  -> also build/slide-N.png for N = 2..8 (1080x1350)
"""
import json, html, pathlib, re, sys

HERE = pathlib.Path(__file__).resolve().parent
POST = HERE.parent
ROOT = POST.parents[2]
SLUG = "evening-2026-12-17"
spec = json.loads((POST / "carousel.json").read_text())
color = json.loads((POST / "color.json").read_text())
E = html.escape
COUNTER = color["counter"]          # the colorist's plum: the slide-3 follow footer (color.json note, slide 3)

GROUND = color["base"]              # plate = the base paper tone (matches the art's paper)
INK = color["type"]
SOFT = color["type_soft"]
ACCENT = color["accent_text"]       # headings' accent, numerals, bullet dots, follow line (≥ 3:1 on the plate)
RULE = color["hairline"]
F = "../../../../engine/runtime/fonts"
ART = "../assets/seedream"
# editor 2026-12-17 art swap: slide 3 = the bull looking back at the ringed calendar; slide 7 = the treaty and pen (literal)
PICTURE = {3: "slide-3c.png", 4: "slide-4c.png", 7: "slide-7b.png"}   # 2026-12-17 fix-round2: slide 4 = blank peeled stamp on envelope (no animal)

# picture zone per slide: art top offset T (px) in the 1080×1350 frame; plate = [y0, y1] full width carries the words.
# The art is drawn at full width, so the stamps of each picture sit where the layout needs them.
LAYOUT = {
    2: {"T": 523, "plate": (120, 1002), "pad": 30},    # numbered: words top, stamps below (bottom crop 0)
    3: {"T": 741, "plate": (120, 868), "pad": 16, "W": 973, "H": 1216, "L": 53},   # bullets: words top, stamps below, follow footer bottom
    4: {"T": 702, "plate": (120, 702), "pad": 30, "W": 1080, "H": 648, "L": 0},   # picture zone 702–1350: slide-4c = slide-4b cropped to the envelope + stamp (2026-12-17 fix-round3), aspect kept    # para: words top, moose stamp below (head whole, mane cropped)
    5: {"T": 404, "plate": (120, 1000), "pad": 30},    # numbered cards: words top, three stamps below (crop 50 px)
    6: {"T": 138, "plate": (120, 702), "pad": 30},    # para: words top, four stamps below
    7: {"T": 123, "plate": (120, 953), "pad": 30},    # bullets: words top, three stamps below (crop 119 px, heads whole)
    8: {"T": -236, "plate": (816, 1262), "pad": 30},  # end card: stamp top, words and logo foot
}


def mk(s):
    """**bold** → <b>; *^gain^* / *_loss_* → coloured spans; other *accents* print plain (no literal asterisks)."""
    t = E(s)
    t = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", t)
    t = re.sub(r"\*_([^*]+)_\*", r"<span style=\"color:var(--g-accent)\">\1</span>", t)
    t = re.sub(r"\*\^([^*]+)\^\*", r"<span style=\"color:var(--g-accent)\">\1</span>", t)
    t = re.sub(r"\*([^*]+)\*", r"<b>\1</b>", t)
    return t.replace("*", "")


def cols(pal):
    return (f"--g-ground:{pal['ground']};--g-ink:{INK};--g-soft:{SOFT};--g-accent:{pal['accent']};--g-rule:{RULE}")


def head(s, small=True):
    h = s["heading"]
    cls = "g-title m" if small or len(h) > 34 else "g-title"
    out = [f'<h1 class="{cls}">{mk(h)}</h1>']
    if s.get("dek"):
        out.append(f'<p class="g-dek">{mk(s["dek"])}</p>')
    return "".join(out)


def num_block(items):
    rows = "".join(f'<div><div><span class="f">{mk(it.get("value", ""))}</span>'
                   f'<p>{mk(it.get("text", ""))}</p></div></div>' for it in items)
    return f'<div class="g-body g-num">{rows}</div>'


def bullets_block(items):
    return '<div class="g-body g-bul">' + "".join(f"<p>{mk(b)}</p>" for b in items) + "</div>"


def para_block(copy, heading):
    body = [x for x in copy if x != heading]
    return '<div class="g-body g-para"><p>' + " ".join(mk(x) for x in body) + "</p></div>"


def block(s):
    b = s.get("block")
    if b == "numbered":
        return num_block(s["items"])
    if b == "bullets":
        return bullets_block(s["bullets"])
    if b == "para":
        return para_block(s["copy"], s["heading"])
    return ""


def art(n):
    L = LAYOUT[n]
    w, h, left = L.get("W", 1080), L.get("H", 1350), L.get("L", 0)
    return (f'<img class="g-pic" alt="" src="{ART}/{PICTURE.get(n, f'slide-{n}.png')}" '
            f'style="position:absolute;left:{left}px;top:{L["T"]}px;width:{w}px;height:{h}px">')


def header_band(ground):
    """0–124 px is the wordmark's: a solid ground band so no picture dots sit behind the chrome"""
    return f'<div style="position:absolute;left:0;right:0;top:0;height:124px;background:{ground}"></div>'


def plate(n, inner, ground):
    y0, y1 = LAYOUT[n]["plate"]
    return (f'<div class="g-plate-full" style="position:absolute;left:0;right:0;top:{y0}px;height:{y1 - y0}px;'
            f'background:{ground}">'
            f'<div class="g-text" style="top:{LAYOUT[n]["pad"]}px;bottom:auto">{inner}</div></div>')


def section(n, s, body):
    pal = s["palette"]
    return (f'<section class="g page" id="s{n}" style="{cols(pal)}">'
            f'{art(n)}{header_band(pal["ground"])}{body}</section>')


def slide2(s):
    return section(2, s, plate(2, head(s) + block(s), s["palette"]["ground"]))


def slide3(s):
    pal = s["palette"]
    # the follow line sits on a plum-outlined postal label (followCarrier), never a bare footer sentence (V-01)
    follow = (f'<div class="g-plate-full" style="position:absolute;left:0;right:0;top:1236px;height:66px;background:{pal["ground"]}">'
              f'<div style="position:absolute;left:72px;top:12px;padding:4px 16px;border:2px solid {COUNTER};background:{pal["ground"]}">'
              f'<p style="margin:0;font-size:24px;line-height:1.3;font-weight:600;color:{COUNTER}">{mk(s["follow"])}</p></div></div>')
    return section(3, s, plate(3, head(s) + block(s), pal["ground"]) + follow)


def slide4(s):
    return section(4, s, plate(4, head(s) + block(s), s["palette"]["ground"]))


def slide5(s):
    return section(5, s, plate(5, head(s) + block(s), s["palette"]["ground"]))


def slide6(s):
    return section(6, s, plate(6, head(s) + block(s), s["palette"]["ground"]))


def slide7(s):
    return section(7, s, plate(7, head(s) + block(s), s["palette"]["ground"]))


def logo_span(r=48):
    L = json.loads((ROOT / "engine/brand.json").read_text())["logo"]
    bg, ink = L.get("bg", "#000000"), L.get("ink", "#ffffff")
    lines = "<br>".join(E(x) for x in L.get("lines", ["THE RUPEE", "MAGAZINE"]))
    return (f'<div style="flex:none;width:{2*r}px;height:{2*r}px;border-radius:50%;background:{bg};display:flex;'
            f'flex-direction:column;align-items:center;justify-content:center;gap:{r*0.34:.1f}px">'
            f'<span style="font-family:\'RM Logo\',serif;font-size:{r*0.5:.1f}px;line-height:1;color:{ink}">₹</span>'
            f'<span style="display:block;width:{r*1.3:.1f}px;height:{max(1.0, r*0.035):.1f}px;background:{ink}"></span>'
            f'<span style="font-family:\'RM Logo\',serif;font-size:{r*0.235:.1f}px;line-height:.98;text-align:center;'
            f'color:{ink}">{lines}</span></div>')


def slide8(s):
    y0, y1 = LAYOUT[8]["plate"]
    inner = (f'<div style="text-align:center;display:flex;flex-direction:column;align-items:center">'
             f'<h1 class="g-title m" style="text-align:center">{mk(s["line"])}</h1>'
             f'<p class="g-dek" style="text-align:center;margin-top:26px">{mk(s["cta"])}</p>'
             f'<div style="display:flex;align-items:center;gap:22px;margin-top:40px">{logo_span()}</div></div>')
    g = s["palette"]["ground"]
    body = (f'<div class="g-plate-full" style="position:absolute;left:0;right:0;top:{y0}px;height:{y1 - y0}px;'
            f'background:{g}"><div class="g-text" style="top:30px;bottom:auto;left:72px;right:72px">'
            f'{inner}</div></div>')
    return (f'<section class="g page" id="s8" style="{cols(s["palette"])};text-align:center">{art(8)}'
            f'{header_band(g)}{body}</section>')


def build():
    S = spec["slides"]
    fns = {2: slide2, 3: slide3, 4: slide4, 5: slide5, 6: slide6, 7: slide7, 8: slide8}
    parts = [fns[n](S[n - 1]) for n in range(2, 9)]
    doc = f"""<!doctype html><html lang="en"><meta charset="utf-8">
<title>{E(spec['title'])} · slides 2–8 · The Rupee Magazine</title>
<link rel="stylesheet" href="../../../../engine/runtime/grammar.css">
<style>
  @font-face{{font-family:Inter;src:url({F}/Inter-Variable.woff2) format('woff2');font-weight:100 900}}
  @font-face{{font-family:'RM Logo';src:url({F}/DMSerifDisplay.ttf)}}
  html,body{{margin:0;background:#111}}
  .g-title+.g-dek{{margin-top:24px}}
  .g-plate-full{{box-sizing:border-box}}
  .g-num .f{{margin-bottom:32px;display:block}}
  .g-num p{{margin-top:0}}
  .g-plate-full .g-text{{position:absolute;left:72px;right:72px;display:flex;flex-direction:column}}
  .g-plate-full .g-body{{margin-top:30px}}
</style>
{''.join(parts)}
</html>
"""
    out = HERE / "slides.html"
    out.write_text(doc)
    print("wrote", out.relative_to(ROOT), len(doc))


def shoot():
    import glob, os
    from playwright.sync_api import sync_playwright
    url = (HERE / "slides.html").as_uri()
    with sync_playwright() as p:
        try:
            b = p.chromium.launch()
        except Exception:
            b = p.chromium.launch(executable_path=sorted(glob.glob("/opt/pw-browsers/chromium-*/chrome-linux*/chrome"))[0],
                                  args=["--no-sandbox"])
        pg = b.new_page(viewport={"width": 1080, "height": 1350})
        pg.goto(url)
        pg.evaluate("async () => { await document.fonts.ready; }")
        for n in range(2, 9):
            pg.query_selector(f"#s{n}").screenshot(path=str(HERE / f"slide-{n}.png"))
            print("shot", f"slide-{n}.png")
        b.close()


if __name__ == "__main__":
    build()
    if "--shoot" in sys.argv:
        shoot()
