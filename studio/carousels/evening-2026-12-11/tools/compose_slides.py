"""Compose slides 2-8 of evening-2026-12-11: art from assets/seedream, words from carousel.json.

Run: python3 tools/compose_slides.py   -> build/slide-2.png ... build/slide-8.png
"""
import base64
import json
import pathlib

from playwright.sync_api import sync_playwright

HERE = pathlib.Path(__file__).resolve()
ROOT = HERE.parents[1]      # studio/carousels/evening-2026-12-11
REPO = HERE.parents[4]      # repo root
C = json.loads((ROOT / "carousel.json").read_text())
COL = json.loads((ROOT / "color.json").read_text())

PAPER = COL["paper"]
INK = COL["type"]
SOFT = COL["type_soft"]
OX = COL["accent"]
STEEL = COL["counter"]
G0, G1 = COL["ground"]
SCRIM = COL["scrim"]
HAIR = COL["hairline"]

HEAD = "'Archivo','Inter',system-ui,sans-serif"
BODY = "'Inter',system-ui,sans-serif"
FONTS = REPO / "engine" / "runtime" / "fonts"


def _font(family, fname, weight):
    b64 = base64.b64encode((FONTS / fname).read_bytes()).decode()
    is_ttf = fname.endswith(".ttf")
    mime = "font/ttf" if is_ttf else "font/woff2"
    fmt = "truetype" if is_ttf else "woff2"
    return ("@font-face{font-family:'%s';src:url(data:%s;base64,%s) format('%s');"
            "font-weight:%s;font-display:block}" % (family, mime, b64, fmt, weight))


FONT_CSS = _font("Archivo", "Archivo.ttf", "100 900") + _font("Inter", "Inter-Variable.woff2", "100 900")

# tension word -> oxblood; the state's numbers/side -> steel
ACCENT = {
    2: [("7.21%", STEEL), ("7.22%", STEEL)],
    3: [("squeeze", OX)],
    4: [("Coupon", STEEL), ("coupon", STEEL), ("yield", OX)],
    5: [("weights", OX), ("6.00%", STEEL), ("6.09%", STEEL), ("4.00\u20134.25%", STEEL), ("6.30%", OX)],
    6: [("\u20b915.99 lakh crore", STEEL), ("cost more", OX)],
    7: [("squeeze", OX)],
    8: [("squeeze", OX)],
}


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def acc(n, s):
    out = esc(s)
    for tok, col in ACCENT.get(n, []):
        t = esc(tok)
        if t in out:
            out = out.replace(t, '<span style="color:%s">%s</span>' % (col, t), 1)
    return out


def head(n, s, size, color=None, lh=1.06, ls="-0.015em"):
    color = color or INK
    return ('<div style="font-family:%s;font-weight:800;font-size:%dpx;line-height:%s;'
            'letter-spacing:%s;color:%s">%s</div>' % (HEAD, size, lh, ls, color, acc(n, s)))


def body(n, s, size=46, color=None, lh=1.36, weight=600):
    color = color or INK
    return ('<div style="font-family:%s;font-weight:%d;font-size:%dpx;line-height:%s;'
            'color:%s">%s</div>' % (BODY, weight, size, lh, color, acc(n, s)))


def box(style, inner=""):
    return '<div style="position:absolute;%s">%s</div>' % (style, inner)


def plate(n, items, left, top, width, pad="40px 48px", gap=20, bg=None, radius="24px", shadow=True):
    bg = bg or PAPER
    sh = "box-shadow:0 18px 44px rgba(31,26,28,0.10);" if shadow else ""
    style = ("left:%dpx;top:%dpx;width:%dpx;background:%s;border:1px solid %s;border-radius:%s;"
             "padding:%s;display:flex;flex-direction:column;gap:%dpx;%s" % (
                 left, top, width, bg, HAIR, radius, pad, gap, sh))
    return box(style, "".join(items))


_ART = {}


def art(n, left, top, w, h, pos="50% 40%", radius="0px", extra=""):
    if n not in _ART:
        _ART[n] = base64.b64encode((ROOT / ("assets/seedream/slide-%d.png" % n)).read_bytes()).decode()
    return ('<img src="data:image/png;base64,%s" style="position:absolute;left:%dpx;top:%dpx;'
            'width:%dpx;height:%dpx;object-fit:cover;object-position:%s;border-radius:%s;%s">'
            % (_ART[n], left, top, w, h, pos, radius, extra))


def page(inner, bg=None):
    bg = bg or ("linear-gradient(180deg,%s 0%%,%s 100%%)" % (G0, G1))
    return ("<!doctype html><html><head><meta charset='utf-8'><style>"
            "html,body{margin:0;padding:0;width:1280px;height:1600px;overflow:hidden;background:%s}"
            "*{box-sizing:border-box}img{display:block}" % bg + FONT_CSS +
            "</style></head><body>" + inner + "</body></html>")


def build(n, sl):
    h = sl.get("heading") or sl.get("text") or sl.get("line") or ""
    cp = sl.get("copy") or []

    if n == 2:  # split-horizontal: art on top 55%, paper plate under it
        plate_html = plate(n, [head(n, h, 76),
                               body(n, cp[0], 46),
                               body(n, cp[1], 44, SOFT),
                               body(n, cp[2], 44, SOFT)],
                           72, 904, 1136, pad="40px 48px", gap=16)
        return page(art(2, 0, 0, 1280, 880, "50% 30%") + plate_html)

    if n == 3:  # frame-in-frame: art as a double-framed card, who-to-follow in oxblood
        frame = box("left:96px;top:150px;width:1088px;height:784px;border:2px solid %s;background:%s" % (INK, PAPER))
        inner = box("left:112px;top:166px;width:1056px;height:752px;border:1px solid %s" % HAIR)
        plate_html = plate(n, [head(n, h, 76),
                               body(n, cp[0], 46),
                               body(n, cp[1], 44, OX, weight=700)],
                           96, 958, 1088, pad="32px 44px", gap=14)
        return page(frame + art(3, 116, 170, 1048, 744, "50% 34%") + inner + plate_html)

    if n == 4:  # annotated-object: art object right, words left, labels from the heading
        a, b = (h.split(" versus ") if " versus " in h else (h, ""))
        col = [head(n, h, 76)] + [body(n, c, 44) for c in cp]
        left_col = box("left:72px;top:200px;width:396px;display:flex;flex-direction:column;gap:22px",
                       "".join(col))
        def chip(txt, color, l, t):
            return box("left:%dpx;top:%dpx;padding:12px 20px;background:%s;border:1px solid %s;"
                       "border-radius:999px;font-family:%s;font-weight:700;font-size:34px;color:%s"
                       % (l, t, PAPER, HAIR, BODY, color), esc(txt))
        leader = (box("left:472px;top:622px;width:150px;height:1px;background:%s" % INK) +
                  box("left:900px;top:1180px;width:120px;height:1px;background:%s" % INK))
        labels = chip(a, STEEL, 628, 604) + (chip(b, OX, 1024, 1148) if b else "")
        return page(art(4, 496, 140, 784, 1330, "45% 45%", "22px") + leader + left_col + labels)

    if n == 5:  # split-vertical: tall art left, rate ladder right
        rows = "".join(box("padding:26px 0;border-top:1px solid %s" % HAIR, body(n, c, 44))
                       for c in cp)
        col = box("left:660px;top:196px;width:548px", head(n, h, 76) +
                  '<div style="height:26px"></div>' + rows)
        return page(art(5, 0, 0, 600, 1600, "50% 40%") + col)

    if n == 6:  # diagonal: full art, paper panel cut on a slope
        panel = box("left:0;top:0;width:1280px;height:1600px;background:%s;"
                    "clip-path:polygon(0%% 45%%,100%% 32%%,100%% 100%%,0%% 100%%)" % PAPER)
        txt = box("left:84px;top:902px;width:1040px;display:flex;flex-direction:column;gap:24px",
                  head(n, h, 84) + body(n, cp[0], 46) + body(n, cp[1], 46, SOFT))
        return page(art(6, 0, 0, 1280, 1600, "50% 34%") + panel + txt)

    if n == 7:  # statement: butter ground, one sentence, art strip as a footnote
        txt = box("left:72px;top:294px;width:1136px;text-align:center", head(n, h, 92, INK, 1.1))
        rule = box("left:560px;top:584px;width:160px;height:2px;background:%s" % OX)
        sub = box("left:230px;top:664px;width:820px;text-align:center", body(n, cp[0], 48, SOFT))
        strip = art(7, 72, 1040, 1136, 300, "50% 45%", "18px")
        edge = box("left:72px;top:1040px;width:1136px;height:300px;border:1px solid %s;border-radius:18px" % HAIR)
        return page(txt + rule + sub + strip + edge)

    # n == 8: centered poster
    line = sl.get("line") or h
    follow = sl.get("followLine") or ""
    inner = (box("left:0;top:0;width:1280px;height:1600px;background:%s" % SCRIM) +
             box("left:56px;top:56px;width:1168px;height:1488px;border:1px solid %s;border-radius:28px" % HAIR) +
             box("left:120px;top:520px;width:1040px;text-align:center", head(n, line, 96, INK, 1.08)) +
             box("left:170px;top:880px;width:940px;text-align:center", body(n, follow, 46, SOFT)) +
             box("left:190px;top:1096px;width:900px;text-align:center",
                 body(n, cp[0], 44, OX, weight=800)))
    return page(art(8, 0, 0, 1280, 1600, "50% 38%") + inner)


def main():
    out = ROOT / "build"
    out.mkdir(exist_ok=True)
    with sync_playwright() as p:
        br = p.chromium.launch()
        pg = br.new_page(viewport={"width": 1280, "height": 1600}, device_scale_factor=1)
        for n, sl in enumerate(C["slides"][1:], start=2):
            pg.set_content(build(n, sl), wait_until="load")
            pg.evaluate("document.fonts.ready.then(() => true)")
            pg.wait_for_timeout(250)
            f = out / ("slide-%d.png" % n)
            pg.screenshot(path=str(f))
            print("wrote", f)
        br.close()


if __name__ == "__main__":
    main()
