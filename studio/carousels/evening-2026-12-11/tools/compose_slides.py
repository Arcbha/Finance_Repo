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

# the colorist's per-slide plan (color.json "slides") is what every page is built on
PLAN = {int(k): v.get("palette", {}) for k, v in COL["slides"].items()}
TOP, BOT = 208, 1436          # art never enters the header/footer strips: chrome stays on bare ground


def gnd(n):
    return PLAN.get(n, {}).get("ground", G0)


def accn(n):
    return PLAN.get(n, {}).get("accent", OX)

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


def chip(txt, color, l, t):
    return box("left:%dpx;top:%dpx;padding:12px 20px;background:%s;border:1px solid %s;"
               "border-radius:999px;font-family:%s;font-weight:700;font-size:28px;color:%s"
               % (l, t, PAPER, HAIR, BODY, color), esc(txt))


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


def page(n, inner):
    return ("<!doctype html><html><head><meta charset='utf-8'><style>"
            "html,body{margin:0;padding:0;width:1280px;height:1600px;overflow:hidden;background:%s}"
            "*{box-sizing:border-box}img{display:block}" % gnd(n) + FONT_CSS +
            "</style></head><body>" + inner + "</body></html>")


def frame(n, left, top, w, h, pos="50% 40%", radius="26px"):
    """A picture on the butter ground: hairline frame, slight lift so the art never reads dark."""
    outer = box("left:%dpx;top:%dpx;width:%dpx;height:%dpx;border:2px solid %s;border-radius:%s;"
                "overflow:hidden;background:%s;box-shadow:0 16px 38px rgba(31,26,28,0.09)"
                % (left - 2, top - 2, w + 4, h + 4, HAIR, radius, PAPER))
    art_html = art(n, left, top, w, h, pos, radius,
                   "filter:brightness(1.06) saturate(0.90) contrast(0.94);")
    return outer + art_html


def build(n, sl):
    h = sl.get("heading") or sl.get("text") or sl.get("line") or ""
    cp = sl.get("copy") or []

    if n == 2:  # split-horizontal: one picture on the butter ground, paper plate under it
        plate_html = plate(n, [head(n, h, 96),
                               body(n, cp[0], 44),
                               body(n, cp[1], 44),
                               body(n, cp[2], 44, SOFT)],
                           96, 780, 1088, pad="40px 44px", gap=40)
        return page(n, frame(2, 96, TOP, 1088, 520, "50% 30%") + plate_html)

    if n == 3:  # frame-in-frame: the art card, a paper tag tied to it holding the follow line
        plate_html = plate(n, [head(n, h, 96),
                               body(n, cp[0], 44),
                               body(n, cp[1], 44)],
                           96, 700, 1088, pad="34px 44px", gap=40)
        tag = box("left:96px;top:1300px;width:900px;background:%s;border:1px solid %s;border-radius:8px;"
                  "padding:16px 24px;box-shadow:0 12px 26px rgba(31,26,28,0.12)"
                  % (PAPER, HAIR),
                  body(n, "Follow The Rupee Magazine", 44, accn(3), weight=800)
                  + '<div style="height:40px"></div>'
                  + body(n, sl.get("followLine") or "", 28, SOFT, weight=600))
        string = box("left:140px;top:1254px;width:2px;height:46px;background:%s;transform:rotate(24deg)" % HAIR)
        eyelet = box("left:134px;top:1294px;width:14px;height:14px;border:2px solid %s;border-radius:50%%" % HAIR)
        return page(n, frame(3, 96, TOP, 1088, 440, "50% 34%") + string + eyelet + tag + plate_html)

    if n == 4:  # two-columns annotated-object: the object framed right, labels on it, argument left
        left_col = box("left:96px;top:248px;width:452px",
                       head(n, h, 96) + '<div style="height:44px"></div>'
                       + body(n, cp[0], 44) + '<div style="height:26px"></div>'
                       + body(n, cp[1], 44) + '<div style="height:26px"></div>'
                       + body(n, cp[2], 44, SOFT))
        labels = chip("coupon", STEEL, 620, 640) + chip("yield", accn(4), 930, 1120)
        leader = (box("left:552px;top:686px;width:60px;height:1px;background:%s" % HAIR)
                  + box("left:552px;top:1166px;width:370px;height:1px;background:%s" % HAIR))
        return page(n, frame(4, 600, TOP, 584, 1000, "45% 45%") + left_col + leader + labels)

    if n == 5:  # split-vertical: framed picture left, the three weights stacked right
        rows = "".join('<div style="padding:24px 0;border-top:1px solid %s">%s</div>' % (HAIR, body(n, c, 44))
                       for c in cp)
        col = box("left:560px;top:216px;width:480px;display:flex;flex-direction:column;gap:26px",
                  head(n, h, 96) + '<div style="width:480px;margin-top:20px">%s</div>' % rows)
        return page(n, frame(5, 72, TOP, 440, 1080, "50% 40%") + col)

    if n == 6:  # diagonal: framed art above, paper plate below
        txt = plate(n, [head(n, h, 84), body(n, cp[0], 44), body(n, cp[1], 44, SOFT)], 96, 860, 1088,
                    pad="34px 44px", gap=40)
        return page(n, frame(6, 96, TOP, 1088, 580, "50% 34%") + txt)

    if n == 7:  # statement: butter ground, one sentence, art strip as a footnote
        txt = box("left:72px;top:294px;width:1136px;text-align:center", head(n, h, 92, INK, 1.1))
        rule = box("left:560px;top:584px;width:160px;height:2px;background:%s" % OX)
        sub = box("left:230px;top:664px;width:820px;text-align:center", body(n, cp[0], 48, SOFT))
        strip = art(7, 72, 1040, 1136, 300, "50% 45%", "18px")
        edge = box("left:72px;top:1040px;width:1136px;height:300px;border:1px solid %s;border-radius:18px" % HAIR)
        return page(n, txt + rule + sub + strip + edge)

    # n == 8: centered poster
    line = sl.get("line") or h
    follow = sl.get("followLine") or ""
    inner = (frame(8, 96, TOP, 1088, 520, "50% 38%") +
             box("left:120px;top:800px;width:1040px;text-align:center", head(n, line, 96, INK, 1.08)) +
             box("left:170px;top:1130px;width:940px;text-align:center", body(n, follow, 44, SOFT)) +
             box("left:190px;top:1270px;width:900px;text-align:center",
                 body(n, cp[0], 44, accn(8), weight=800)))
    return page(n, inner)


def main():
    out = ROOT / "build"
    out.mkdir(exist_ok=True)
    with sync_playwright() as p:
        br = p.chromium.launch()
        pg = br.new_page(viewport={"width": 1280, "height": 1600}, device_scale_factor=1)
        secs = []
        for n, sl in enumerate(C["slides"][1:], start=2):
            pg.set_content(build(n, sl), wait_until="load")
            pg.evaluate("document.fonts.ready.then(() => true)")
            pg.wait_for_timeout(250)
            f = out / ("slide-%d.png" % n)
            pg.screenshot(path=str(f))
            print("wrote", f)
            htm = build(n, sl)
            inner = htm.split("<body>", 1)[1].rsplit("</body>", 1)[0]
            secs.append('<section id="s%d" style="position:relative;width:1080px;height:1350px;overflow:hidden;background:%s">'
                        '<div style="position:absolute;left:0;top:0;width:1280px;height:1600px;transform-origin:0 0;'
                        'transform:scale(0.84375);overflow:hidden">%s</div></section>' % (n, gnd(n), inner))
        br.close()
    (out / "slides.html").write_text("<!doctype html><meta charset='utf-8'><style>html,body{margin:0}*{box-sizing:border-box}img{display:block}"
                                     + FONT_CSS + "</style>" + "\n".join(secs))


if __name__ == "__main__":
    main()
