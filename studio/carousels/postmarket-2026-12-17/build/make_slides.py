#!/usr/bin/env python3
"""Build build/slides.html (slides 2-8) from carousel.json with engine/runtime/grammar.css (SLIDE-GRAMMAR.md).

Colours come only from color.json (the colorist's tokens). Pictures are the existing Seedream art (crops only), the
leader photo as a riso duotone made here (pixels, not a redraw). Slide 2's signed bars come from the engine's
edition_graphic.bars() (markets graphic). The header band 0-124 px stays empty: the engine's chrome (wordmark, count,
footer) is composited over each still by carousel.py.

  python3 build/make_slides.py          -> build/slides.html + derived art (build/*.png)
  python3 build/make_slides.py --shoot  -> also build/slide-N.png for N = 2..8 (1080x1350, one section each)
"""
import json, html, pathlib, re, sys

HERE = pathlib.Path(__file__).resolve().parent
POST = HERE.parent
ROOT = POST.parents[2]
sys.path.insert(0, str(ROOT / "engine"))
import carousel as C                     # noqa: E402  the editor's logo (brand.json), drawn by the engine
from edition_graphic import bars         # noqa: E402  the engine's signed-bar graphic (markets)
from PIL import Image, ImageOps, ImageFilter  # noqa: E402

SLUG = "postmarket-2026-12-17"
spec = json.loads((POST / "carousel.json").read_text())
color = json.loads((POST / "color.json").read_text())
E = html.escape

# colorist tokens (color.json) — the only colours on the page
INK, SOFT = color["type"], color["type_soft"]
ACCENT = color["accent_text"]            # chilli text ink: headings' accent, kickers, follow line (≥ 3:1 on every ground)
GAIN, LOSS = color["gain"], color["loss"]
RULE = color["hairline"]
CREAM, BUTTER, MINT = color["base"], color["ground"][1], color["ground"][2]
CHILLI, CHILLI_TXT = color["accent"], color["accent_text"]


def bold(s):
    return re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", E(s))


def art_crops():
    """derived art: crops of the existing Seedream plates (no redraw), written next to this file"""
    src = POST / "assets/seedream"
    out = {}
    im = Image.open(src / f"{SLUG}-s2.png").convert("RGB")          # spirit-level strip at the top of the plate
    out["slide-2-strip.png"] = im.crop((0, 180, 1280, 380))
    im = Image.open(src / f"{SLUG}-s3.png").convert("RGB")          # art top 55 %
    out["slide-3-top.png"] = im.crop((0, 0, 1280, 880))
    im = Image.open(src / f"{SLUG}-s4.png").convert("RGB")          # bottom half: laptop + passbook
    out["slide-4-bottom.png"] = im.crop((0, 800, 1280, 1600))
    for name, img in out.items():
        img.save(HERE / name)
    return out


def riso_leader():
    """riso duotone of the leader photo: tight head-and-shoulders, the house inks only (chilli + cream from color.json),
    grain added as luminance noise (no new colours). Right edge and bottom marks are cropped away."""
    im = Image.open(POST / "assets/leaders/ramdev-x4.png").convert("L")
    w, h = 480, 730
    # crop to the zone's aspect, head-and-shoulders, clear of the right-edge mark and the bottom green fleck
    ch = 1800; cw = round(ch * w / h)
    x0, y0 = 175, 60
    im = im.crop((x0, y0, x0 + cw, y0 + ch)).resize((w, h), Image.LANCZOS)
    im = ImageOps.autocontrast(im, cutoff=1)
    stops = [(0.0, CHILLI_TXT), (0.5, CHILLI), (1.0, CREAM)]
    def rgb(h_):
        return tuple(int(h_[i:i + 2], 16) for i in (1, 3, 5))
    lut = []
    for v in range(256):
        t = v / 255
        for (a, ca), (b, cb) in zip(stops, stops[1:]):
            if a <= t <= b:
                k = (t - a) / (b - a)
                c1, c2 = rgb(ca), rgb(cb)
                lut.append(tuple(round(c1[j] + (c2[j] - c1[j]) * k) for j in range(3)))
                break
    rgbim = Image.new("RGB", (w, h))
    px = im.load(); rp = rgbim.load()
    import random
    rnd = random.Random(17)                      # deterministic grain
    for y in range(h):
        for x in range(w):
            v = px[x, y]
            g = rnd.randint(-14, 14) if rnd.random() < 0.35 else 0
            v = min(255, max(0, v + g))
            rp[x, y] = lut[v]
    rgbim = rgbim.filter(ImageFilter.GaussianBlur(0.4))
    rgbim.save(HERE / "slide-5-leader-riso.png")


def rows_html(rows):
    out = []
    for r in rows:
        out.append(f'<span>{E(r["name"])}</span><span class="v">{E(r["value"])}</span><span class="c">{E(r.get("change", ""))}</span>')
    return '<div class="g-rows">' + "".join(out) + "</div>"


def numbered_html(items):
    return '<div class="g-num">' + "".join(f"<div><p>{bold(t)}</p></div>" for t in items) + "</div>"


def bullets_html(items):
    return '<div class="g-bul">' + "".join(f"<p>{bold(t)}</p>" for t in items) + "</div>"


def chart_html(s):
    """slide 2: the engine's markets bars (signed % vs the previous close); a gain row takes the colorist's gain ink"""
    # the bar's value is the signed % move read from the row's `change` text; the level stays in the name
    rows = []
    for r in s["rows"]:
        pct = re.match(r"[+−-]?\d+(?:\.\d+)?%", r["change"]).group(0)
        rows.append({"name": f'{r["name"]} · {r["value"]}', "value": pct})
    graphic = {"rows": rows, "graphic": "markets", "block": "rows", "cite": s["cite"],
               "comparison": "% change vs the previous close"}
    raw = bars(graphic, 2)
    parts = raw.split("<div><b>")
    fixed = [parts[0]] + [("<div><b>" + p) for p in parts[1:]]
    out = []
    for p in fixed:
        if p.startswith("<div><b>") and "<strong>+" in p:
            p = p.replace('<i style="', '<i style="background:var(--g-gain);', 1)
        out.append(p)
    return "".join(out).replace('<div class="g-body g-comparison', '<div class="g-body g-comparison')


def head(s, title_style=""):
    st = f' style="{title_style}"' if title_style else ""
    return (f'<h1 class="g-title m"{st}>{E(s["heading"])}</h1>'
            f'<p class="g-dek">{E(s["dek"])}</p>')


def page(n, style, inner):
    return f'<section class="page g" id="s{n}" style="{style}">{inner}</section>'


def tokens(ground):
    return (f"--g-ground:{ground};--g-ink:{INK};--g-soft:{SOFT};--g-accent:{ACCENT};--g-rule:{RULE};--g-gain:{GAIN};--g-loss:{LOSS}")


def img(src, style, pos="center 40%"):
    return f'<img class="g-pic" style="{style};object-position:{pos}" src="{src}" alt="">'


def slide2(s):
    inner = (
        f'<div class="g-text" style="top:136px">{head(s)}</div>'
        f'<div class="g-chart" style="top:500px">'
        f'<p class="g-kicker">{E("Change vs previous close")}</p>'
        f'{chart_html(s)}</div>'
        f'<img class="g-pic" style="left:72px;top:1100px;width:936px;height:150px;object-position:center 50%" '
        f'src="slide-2-strip.png" alt="">')
    return page(2, tokens(CREAM), inner)


def slide3(s):
    inner = (
        f'<img class="g-pic" style="left:0;top:124px;width:1080px;height:742px;object-position:center top" '
        f'src="slide-3-top.png" alt="">'
        f'<div class="g-text" style="top:884px">{head(s)}'
        f'<div class="g-body"><p class="g-para">{E(s["copy"][0])}</p></div></div>'
        f'<p class="g-foot2">{E(s["follow"])}</p>')
    return page(3, tokens(BUTTER), inner)


def slide4(s):
    inner = (
        f'<div class="g-text" style="top:136px">{head(s)}'
        f'<div class="g-body">{rows_html(s["rows"])}</div></div>'
        f'<img class="g-pic" style="left:0;top:690px;width:1080px;height:660px;object-position:center 50%" '
        f'src="slide-4-bottom.png" alt="">')
    return page(4, tokens(MINT), inner)


def slide5(s):
    inner = (
        f'<div class="g-text" style="top:136px">{head(s)}</div>'
        f'<p class="g-numeral">−9%</p>'
        f'<div class="g-col" style="left:72px;top:760px;width:470px">'
        f'<div class="g-num">{"".join(f"<div><p>{bold(t)}</p></div>" for t in s["items"])}</div></div>'
        f'<img class="g-pic" style="left:580px;top:500px;width:480px;height:730px;object-position:center 30%" '
        f'src="slide-5-leader-riso.png" alt="">')
    return page(5, tokens(CREAM), inner)


def slide6(s):
    inner = (
        f'<img class="g-pic" style="left:0;top:124px;width:1080px;height:460px;object-position:center 60%" '
        f'src="../assets/seedream/{SLUG}-s6.png" alt="">'
        f'<div class="g-text" style="top:610px">{head(s, "font-size:60px")}'
        f'<div class="g-body">{numbered_html(s["items"])}</div></div>')
    return page(6, tokens(BUTTER), inner)


def slide7(s):
    inner = (
        f'<img class="g-pic" style="left:0;top:124px;width:470px;height:1106px;object-position:30% 50%" '
        f'src="../assets/seedream/{SLUG}-s7.png" alt="">'
        f'<div class="g-text" style="top:136px;left:490px;right:72px">'
        f'<h1 class="g-title" style="font-size:50px">{E(s["heading"])}</h1>'
        f'<p class="g-dek" style="font-size:26px;max-width:none">{E(s["dek"])}</p>'
        f'<div class="g-body">{bullets_html(s["bullets"])}</div></div>')
    return page(7, tokens(MINT), inner)


def slide8(s):
    style = tokens(CREAM)
    inner = (
        f'<div class="g-text" style="top:400px">'
        f'<h1 class="g-title m">{E(s["heading"])}</h1>'
        f'<p class="g-dek">{E(s["dek"])}</p>'
        f'<p class="g-line">{E(s["line"])}</p>'
        f'<p class="g-cta">{E(s["cta"])}</p>'
        f'<div style="margin-top:56px">{C.brand_logo(44)}</div></div>')
    return page(8, style, inner)


CSS = """
.g-text{position:absolute;left:72px;right:72px;display:flex;flex-direction:column}
.g-kicker{font-size:22px;line-height:1.2;font-weight:600;letter-spacing:.14em;text-transform:uppercase;color:var(--g-soft);margin:0 0 18px}
.g-title.m{font-size:70px;line-height:1.02}
.g-dek{margin-top:22px}
.g-chart{position:absolute;left:72px;right:72px;height:580px}
.g-chart .g-comparison{margin-top:12px}
.g-comparison{font-size:30px;row-gap:14px}
.g-comparison>div{grid-template-columns:1fr auto;column-gap:24px}
.g-comparison b{font-weight:600;font-size:28px;color:var(--g-ink)}
.g-comparison strong{font-weight:700;font-size:34px;text-align:right;color:var(--g-ink)}
.g-comparison i{background:var(--g-accent)}
.g-comparison>div:nth-child(n){}
.g-numeral{position:absolute;left:44px;top:500px;margin:0;font-size:190px;line-height:.9;font-weight:800;letter-spacing:-.03em;color:var(--g-loss);white-space:nowrap}
.g-col{position:absolute}
.g-num>div{padding:12px 0}
.g-num>div::before{font-size:20px}
.g-num p{font-size:23px;line-height:1.36;margin:0}
.g-bul>p{font-size:24px;line-height:1.36;padding:14px 0 14px 28px}
.g-bul>p::before{top:26px;width:9px;height:9px}
.g-bul b{color:var(--g-accent)}
.g-para{font-size:30px;line-height:1.38;max-width:936px}
.g-foot2{position:absolute;left:72px;right:72px;top:1262px;margin:0;font-size:20px;line-height:1.25;font-weight:600;color:var(--g-accent)}
.g-line{font-size:38px;line-height:1.2;font-weight:700;color:var(--g-accent);margin:34px 0 0}
.g-cta{font-size:26px;line-height:1.3;color:var(--g-soft);margin:18px 0 0}
.g-rows .c{font-size:24px}
.g-rows .v{font-size:40px}
"""


def build():
    art_crops()
    riso_leader()
    parts = [
        '<!doctype html><html lang="en"><head><meta charset="utf-8"><title>postmarket-2026-12-17 · slides 2-8</title>'
        '<link rel="stylesheet" href="/engine/runtime/grammar.css">'
        '<style>@font-face{font-family:"RM Logo";src:url(/engine/runtime/fonts/DMSerifDisplay.ttf)}'
        'body{margin:0;background:#12131A}' + CSS + '</style></head><body>'
    ]
    fns = {2: slide2, 3: slide3, 4: slide4, 5: slide5, 6: slide6, 7: slide7, 8: slide8}
    for n in range(2, 9):
        parts.append(fns[n](spec["slides"][n - 1]))
    parts.append("</body></html>")
    out = HERE / "slides.html"
    out.write_text("\n".join(parts))
    print("wrote", out.relative_to(ROOT))


def shoot():
    import spacing as SP
    from playwright.sync_api import sync_playwright
    srv = SP.serve()
    base = f"http://127.0.0.1:{srv.server_address[1]}/"
    url = base + str((HERE / "slides.html").relative_to(ROOT))
    import glob, os
    with sync_playwright() as p:
        try:
            b = p.chromium.launch(executable_path=os.environ.get("STUDIO_CHROME") or None)
        except Exception:
            b = p.chromium.launch(executable_path=sorted(glob.glob("/opt/pw-browsers/chromium-*/chrome-linux*/chrome"))[0], args=["--no-sandbox"])
        pg = b.new_page(viewport={"width": 1080, "height": 1350})
        pg.goto(url)
        pg.evaluate("async () => { await document.fonts.ready; }")
        for n in range(2, 9):
            el = pg.query_selector(f"#s{n}")
            el.screenshot(path=str(HERE / f"slide-{n}.png"))
            print("shot", f"slide-{n}.png")
        b.close()
    srv.shutdown()


if __name__ == "__main__":
    build()
    if "--shoot" in sys.argv:
        shoot()
