"""Compose slides 2-8 for midday-2026-12-09 (Swiggy) from the Seedream art, the colorist's palette
and the storyteller's copy. Built fresh for this post: one section per slide, own layout system."""
import html
import json
from pathlib import Path

from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright

folder = Path(__file__).resolve().parents[1]
root = folder.parents[2]
build = folder / "build"
build.mkdir(exist_ok=True)
spec = json.loads((folder / "carousel.json").read_text())
pal = json.loads((folder / "color.json").read_text())["slides"]
prices = json.loads((folder / "prices.json").read_text())
copy = json.loads((folder / "copy.json").read_text())

INK, SUB = "#10203E", "#4A5675"
COBALT, ORANGE, SEAT, PEACH, PAPER = "#0F4AA0", "#A6420A", "#F47B20", "#FCD7B8", "#FBF8EA"

# ---------------------------------------------------------------- chart (raster: pixels, no SVG in the page)
pts = prices["series"]["SWIGGY"]["points"]
closes = [p["close"] for p in pts]
W, H = 1872, 1040
L, R, T, B = 96, 1840, 86, 950
hi, lo = 430.0, 158.0
X = lambda i: L + (R - L) * i / (len(closes) - 1)
Y = lambda v: B - (B - T) * (v - lo) / (hi - lo)
im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
dr = ImageDraw.Draw(im)


def dotted(y, colour, dash=14, gap=16):
    for x in range(L, R, dash + gap):
        dr.line([(x, y), (min(x + dash, R), y)], fill=colour, width=4)


dotted(Y(416.50), (16, 32, 62, 140))
dotted(Y(169), (166, 66, 10, 150))
line = [(X(i), Y(v)) for i, v in enumerate(closes)]
dr.line(line, fill=INK, width=9, joint="curve")
fall = [(X(i), Y(v)) for i, v in enumerate(closes) if i >= 9]
dr.line(fall, fill=COBALT, width=13, joint="curve")
for i, v in enumerate(closes):
    col = COBALT if i >= 9 else INK
    r = 13 if i == len(closes) - 1 else 9
    dr.ellipse([X(i) - r, Y(v) - r, X(i) + r, Y(v) + r], fill=PAPER, outline=col, width=5)
# today's intraday low 169 -> a short orange rise to the last close
xe = X(len(closes) - 1)
dr.line([(xe, Y(169)), (xe, Y(174.70))], fill=SEAT, width=14)
dr.ellipse([xe - 12, Y(169) - 12, xe + 12, Y(169) + 12], fill=SEAT, outline=PAPER, width=5)
# inset zoom of the last four points + the low
ix0, iy0, ix1, iy1 = 1250, 70, 1836, 430
dr.rounded_rectangle([ix0, iy0, ix1, iy1], radius=22, fill=(251, 248, 234, 255), outline=(16, 32, 62, 70), width=3)
z = closes[-4:] + [169]
za, zb = min(z) - 4, max(z) + 4
zw, zh = ix1 - ix0 - 70, iy1 - iy0 - 90
ZM = lambda i: ix0 + 40 + zw * i / (len(z) - 1)
ZN = lambda v: iy1 - 45 - zh * (v - za) / (zb - za)
zl = [(ZM(i), ZN(v)) for i, v in enumerate(z)]
dr.line(zl[:4], fill=COBALT, width=8, joint="curve")
dr.line([zl[3], zl[4]], fill=SEAT, width=9)
for i, (px, py) in enumerate(zl[:4]):
    dr.ellipse([px - 7, py - 7, px + 7, py + 7], fill=PAPER, outline=COBALT, width=4)
dr.ellipse([zl[4][0] - 9, zl[4][1] - 9, zl[4][0] + 9, zl[4][1] + 9], fill=SEAT, outline=PAPER, width=4)
chart = folder / "assets" / "chart-year.png"
im.save(chart)

# ---------------------------------------------------------------- slides
def esc(s):
    return html.escape(s)


sections = []
def section(n, ground, body, cls=""):
    sections.append(f'<section id="s{n}" class="{cls}" style="background:{ground}">{body}</section>')

# 2 · numeral-bleed — ₹169 huge, the orange seat rim is the session's line
c2 = pal["2"]
section(2, c2["palette"]["ground"], f'''
  <img class="bg" src="../assets/seedream/slide-2.png" alt="A glossy orange seat rim dips and climbs across a butter studio wall.">
  <div class="s2h"><div class="k1">Record intraday low · 9 Dec 2026</div>
    <div class="h l1">Swiggy hit</div>
    <div class="h num">₹169</div>
    <div class="h l3">today, its lowest ever</div></div>
  <div class="s2b"><div class="b">In its last quarter, Instamart lost <b>₹895 crore</b>.</div>
    <div class="k3">Instamart's loss in one quarter</div>
    <div class="o">So why did the stock jump after that low?</div></div>''')

# 3 · full-bleed-caption — the parcel climbs out of the dip; follow nudge
c3 = pal["3"]
section(3, c3["palette"]["ground"], f'''
  <img class="bg" src="../assets/seedream/slide-3-v2.png" alt="A kraft Swiggy parcel tipped on one corner, climbing out of the orange seat's dip.">
  <div class="s3h"><div class="h">From ₹421.60 to ₹169: the growth premium came off</div></div>
  <div class="s3b"><div class="b">Low and bounce came from one report. The market now pays for a smaller loss, not a bigger map.</div>
    <div class="o">Why does a small-city store lose money?</div></div>
  <div class="s3foot">Follow The Rupee Magazine to read each price move one point at a time.</div>''')

# 4 · split-vertical — cost bars inside the lid vs too few order tickets
c4 = pal["4"]
section(4, c4["palette"]["ground"], f'''
  <img class="bg" src="../assets/seedream/slide-4.png" alt="An open kraft carton printed with three cobalt cost bars, and a short stack of order tickets on the orange seat.">
  <div class="scrimtop4"></div>
  <div class="s4h"><div class="h">Why a small-city dark store loses money</div></div>
  <div class="s4tags"><span>Rent</span><span>Staff</span><span>Delivery</span><span class="rt">Orders a day</span></div>
  <div class="s4b"><div class="b">A dark store pays rent, staff and delivery cost daily. Too few orders cannot cover it. The thinnest 10 cities go first.</div>
    <div class="o">So why did the market cheer a retreat?</div></div>''')

# 5 · statement (WILD) — type is the art; the carton handle is the full stop
c5 = pal["5"]
section(5, c5["palette"]["ground"], f'''
  <div class="s5t">
    <div class="h s5l1">The</div>
    <div class="h s5l2"><span class="cb">retreat</span> is the</div>
    <div class="h s5l3"><span class="or">rally</span></div>
  </div>
  <img class="dot5" src="../assets/handle-dot.png" alt="A kraft carton's die-cut carry handle, the sentence's full stop.">
  <div class="s5b"><div class="b">Fewer cities, smaller loss: that is what the market paid for today.</div>
    <div class="o">How far has the stock really fallen?</div></div>''')

# 6 · inset-zoom (chart) — the year in one line, on paper
c6 = pal["6"]
section(6, c6["palette"]["ground"], f'''
  <img class="bg" src="../assets/seedream/slide-6-paper.png" alt="A soft butter-cream sheet of paper.">
  <div class="s6h"><div class="h">₹1 lakh at the high is about ₹42,000 now</div></div>
  <img class="chart6" src="../assets/chart-year.png" alt="Swiggy's thirteen verified closes from December 2025's high to the last close, with today's ₹169 low.">
  <div class="s6lab"><span>12 Dec 2025 close ₹416.50</span><span>9 Dec 2026 low ₹169</span></div>
  <div class="s6b"><div class="b">For example, ₹1 lakh in Swiggy at the 12 Dec 2025 close of ₹416.50 is worth about ₹42,000 at the last close of ₹174.70.</div>
    <div class="o">What changes in the next quarter?</div></div>''')

# 7 · magazine-columns — three tests, printed below three cartons
c7 = pal["7"]
section(7, c7["palette"]["ground"], f'''
  <img class="band7" src="../assets/seedream/slide-7.png" alt="Three kraft cartons in a row, each lid printed with one colour stripe.">
  <div class="s7h"><div class="h">What to watch next</div></div>
  <div class="s7cols">
    <div class="col"><div class="b">The January quarter shows if Instamart's loss narrows.</div></div>
    <div class="col"><div class="b">Watch whether more cities go,</div></div>
    <div class="col"><div class="b">and how Blinkit and Amazon Now react.</div></div>
  </div>
  <div class="s7close">A record low and a rally: one report, one new price.</div>''')

# 8 · centered-poster — the carton's own tag carries the ask
c8 = pal["8"]
section(8, c8["palette"]["ground"], f'''
  <img class="band8" src="../assets/seedream/slide-8.png" alt="A kraft carton's handle with a blank peach paper tag on the orange seat.">
  <div class="s8h"><div class="h">Every big move has a reason.</div></div>
  <div class="s8c">Follow <b>The Rupee Magazine</b> for the reason behind the next quick-commerce move.</div>''')

page = '''<!doctype html><html><head><meta charset="utf-8">
<link rel="stylesheet" href="../../../../engine/runtime/fonts/library.css">
<style>
*{box-sizing:border-box}body{margin:0}
section{position:relative;width:1080px;height:1350px;overflow:hidden;font-family:Inter,sans-serif;color:#10203E}
img.bg{position:absolute;inset:0;width:1080px;height:1350px;object-fit:cover}
.h{font-family:Unbounded,sans-serif;font-weight:800;line-height:1;letter-spacing:-.01em;color:#10203E}
.b{font-family:Inter,sans-serif;font-weight:500;line-height:1.25;color:#10203E}
.o{font-family:Inter,sans-serif;font-weight:600;color:#4A5675}
.k1,.k2,.k3,.s4tags span{font-family:Inter,sans-serif;font-weight:650;color:#4A5675}
.fl{font-family:Inter,sans-serif;font-weight:650;color:#A6420A}
.cb{color:#0F4AA0}.or{color:#A6420A}
.scrimtop{position:absolute;left:0;right:0;top:0;height:520px;background:linear-gradient(#F4EDC8,rgba(244,237,200,.86) 55%,rgba(244,237,200,0))}
.scrimbot{position:absolute;left:0;right:0;bottom:0;height:470px;background:linear-gradient(rgba(244,237,200,0),rgba(244,237,200,.92) 46%,#F4EDC8)}
.scrimtop4{position:absolute;left:0;right:0;top:0;height:360px;background:linear-gradient(#ECE3B4,rgba(236,227,180,.9) 60%,rgba(236,227,180,0))}
.scrimtop7{position:absolute;left:0;right:0;top:0;height:470px;background:linear-gradient(#F4EDC8,rgba(244,237,200,.92) 62%,rgba(244,237,200,0))}
.scrimtop8{position:absolute;left:0;right:0;top:0;height:390px;background:linear-gradient(#F4EDC8,rgba(244,237,200,.9) 60%,rgba(244,237,200,0))}
/* 2 */
.s2h{position:absolute;left:72px;right:72px;top:150px}
.s2h .k1{font-size:28px}
.s2h .l1{font-size:92px;margin-top:10px}
.s2h .num{font-size:330px;line-height:.86;color:#0F4AA0;margin:6px 0 0 -8px}
.s2h .l3{font-size:74px;margin-top:2px}
.s2h .k2{font-size:28px;margin-top:14px}
.s2b{position:absolute;left:72px;right:72px;top:962px}
.s2b .b{font-size:46px}
.s2b .b b{font-weight:700}
.s2b .k3{font-size:28px;margin-top:10px}
.s2b .o{font-size:44px;margin-top:34px}
/* 3 */
.s3h{position:absolute;left:72px;right:72px;top:150px}
.s3h .h{font-size:72px;line-height:1.02}
.s3b{position:absolute;left:72px;right:72px;top:404px}
.s3b .b{font-size:42px;width:900px}
.s3b .o{font-size:44px;margin-top:30px}
.s3foot{position:absolute;left:72px;right:72px;bottom:126px;font-family:Inter,sans-serif;font-weight:650;font-size:29px;line-height:1.25;color:#A6420A;background:rgba(244,237,200,.94);border-radius:10px;padding:8px 12px}
/* 4 */
.s4h{position:absolute;left:72px;right:72px;top:150px}
.s4h .h{font-size:72px;line-height:1.02}
.s4tags{position:absolute;left:72px;right:72px;top:606px;display:flex;gap:12px}
.s4tags span{background:#FCD7B8;color:#10203E;font-size:26px;padding:9px 16px;border-radius:9px}
.s4tags .rt{margin-left:auto}
.s4b{position:absolute;left:48px;right:48px;top:918px;background:rgba(236,227,180,.96);border-radius:22px;padding:34px 30px 30px;box-shadow:0 2px 30px rgba(16,32,62,.10)}
.s4b .b{font-size:40px}
.s4b .o{font-size:44px;margin-top:28px}
/* 5 */
.s5t{position:absolute;left:72px;right:72px;top:170px}
.s5l1{font-size:150px}
.s5l2{font-size:112px;margin-top:6px}
.s5l3{font-size:150px;margin-top:6px}
.dot5{position:absolute;left:548px;top:566px;width:172px;height:93px;object-fit:cover;object-position:50% 46%;mix-blend-mode:multiply}
.s5b{position:absolute;left:72px;right:72px;top:860px}
.s5b .b{font-size:46px;width:900px}
.s5b .o{font-size:44px;margin-top:44px}
/* 6 */
.s6h{position:absolute;left:72px;right:72px;top:150px}
.s6h .h{font-size:72px;line-height:1.02}
.chart6{position:absolute;left:72px;top:390px;width:936px;height:520px}
.s6lab{position:absolute;left:72px;right:72px;top:918px;display:flex;justify-content:space-between;font-family:Inter,sans-serif;font-weight:650;font-size:28px;color:#4A5675}
.s6b{position:absolute;left:72px;right:72px;top:968px}
.s6b .b{font-size:38px;width:936px}
.s6b .o{font-size:44px;margin-top:26px}
/* 7 */
.s7h{position:absolute;left:72px;right:72px;top:150px}
.s7h .h{font-size:74px}
.s7cols{position:absolute;left:72px;right:72px;top:300px;display:flex;gap:26px}
.s7cols .col{flex:1;min-width:0;border-top:3px solid #10203E;padding-top:22px}
.s7cols .b{font-size:40px}
.band7{position:absolute;left:0;top:540px;width:1080px;height:500px;object-fit:cover;object-position:50% 82%}
.s7close{position:absolute;left:72px;right:72px;top:1074px;font-family:Inter,sans-serif;font-weight:700;font-size:46px;line-height:1.2;color:#A6420A}
/* 8 */
.s8h{position:absolute;left:72px;right:72px;top:158px;text-align:center}
.s8h .h{font-size:92px;line-height:1.04}
.band8{position:absolute;left:0;top:356px;width:1080px;height:620px;object-fit:cover;object-position:50% 55%}
.s8c{position:absolute;left:110px;right:110px;top:1010px;text-align:center;font-family:Inter,sans-serif;font-weight:500;font-size:42px;line-height:1.24;color:#10203E}
.s8c b{font-weight:750;color:#A6420A}
</style></head><body>''' + "".join(sections) + "</body></html>"
(build / "slides.html").write_text(page)

with sync_playwright() as p:
    b = p.chromium.launch(args=["--no-sandbox"])
    tab = b.new_page(viewport={"width": 1080, "height": 1350}, device_scale_factor=2)
    tab.goto((build / "slides.html").resolve().as_uri())
    tab.wait_for_load_state("networkidle")
    tab.evaluate("async()=>{await document.fonts.ready}")
    for n in range(2, 9):
        tab.locator(f"#s{n}").screenshot(path=str(build / f"slide-{n}.png"))
    b.close()
print("rendered slides 2-8 →", build)
