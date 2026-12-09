"""Slides 2-8 of premarket-2026-12-09: Seedream ink art + typeset words. Written fresh for this post."""
import json
from html import escape as e
from pathlib import Path
from playwright.sync_api import sync_playwright

folder = Path(__file__).resolve().parents[1]
root = folder.parents[2]
build = folder / "build"
build.mkdir(exist_ok=True)
C = json.loads((folder / "color.json").read_text())
col = {k: v["hex"] for k, v in C["roles"].items()}
INK, CREAM, DEEP, TEAL, MIST, SUN, REDT, MARI, MUD, GAIN = (col[k] for k in
    ("ink", "cream", "deep_teal", "teal", "mist", "sun", "red_text", "marigold", "mud", "gain"))

# ---- copy (desk-reviewed notes.md, slide copy) ----
H = {
 2: "Flows set up the open.",
 3: "The US rate decision lands after midnight.",
 4: "Veritas Finance IPO opens today.",
 5: "India wants investment from Canada.",
 6: "Four stocks have fresh triggers.",
 7: "Three events land between 10 a.m. and after midnight.",
 8: "Funds, the Fed and the rupee, read before the open.",
}
FOLLOW3 = "Follow The Rupee Magazine for the morning rupee read."
CTA8 = "Follow The Rupee Magazine for tomorrow’s opening read"
BODY8 = "Fund flows, the rupee and the news behind the next opening trade."
OPEN = {2: "What lands after midnight?", 3: "What opens for bids at 10 a.m.?",
        4: "India wants Canadian investment in its trade talks.", 5: "Four stocks have fresh triggers.",
        6: "When do today’s events land?"}

def row(label, fig, fcol=INK, lcol=TEAL, chip=None):
    c = f' style="background:{chip[0]};color:{chip[1]}"' if chip else f' style="color:{lcol}"'
    return f'<div class="row"><span class="lab"{c}>{e(label)}</span><b style="color:{fcol}">{fig}</b></div>'

S = {}
def row(label, fig, fcol=INK, lcol=TEAL, chip=None):
    st = f"--lab:{lcol};" + (f"--chip:{chip[0]};--chipc:{chip[1]};" if chip else "--chip:transparent;--chipc:inherit;")
    return f'<div class="row" style="{st}color:{fcol}">{e(label)}<br>{fig}</div>'

# 2 · split-vertical: art left, ledger of numbers right
S[2] = dict(bg=MIST, art="slide-2g.png", html=f'''
<div class="col" style="left:600px;top:150px;width:408px">
 <h2 style="color:{INK};font-size:72px">{e(H[2])}</h2>
 <div class="rows" style="margin-top:36px">
  {row("Indian institutions bought", "₹14,879 cr", INK, INK, (MARI, INK))}
  {row("Foreign institutions sold", "₹10,230 cr", REDT, REDT)}
  <p class="sm" style="color:{TEAL};margin:32px 0 24px">8 Dec, provisional cash-market data.</p>
  {row("GIFT Nifty, early trade", "near 26,100")}
  {row("Nifty 50 last close", "25,935.35")}
  {row("Dow · Nasdaq, US close", "+0.6% · +0.8%", GAIN)}
  {row("Brent · Rupee per US$", "$90.75 · ₹92.53")}
 </div>
</div>
<div class="plate" style="left:72px;top:1150px;width:936px;background:{INK};color:{CREAM};font-weight:700;font-size:32px">{e(OPEN[2])}</div>''')

# 3 · full-bleed-caption: cover's defender back, waiting on the clock
S[3] = dict(bg=DEEP, art="slide-3.png", html=f'''
<div class="col" style="left:72px;top:150px;width:520px">
 <h2 style="color:{CREAM};font-size:92px">{e(H[3])}</h2>
</div>
<div class="col" style="left:650px;top:625px;width:358px">
 <p class="lab2" style="color:{MARI}">12:30 a.m. IST</p>
 <p class="body" style="color:{CREAM};font-size:31px;margin-top:16px">US Federal Reserve decision. A quarter-point hike is widely expected.</p>
 <p class="lab2" style="color:{MARI};margin-top:32px">1:00 a.m. IST</p>
 <p class="body" style="color:{CREAM};font-size:31px;margin-top:16px">Federal Reserve Chair Kevin Warsh speaks. Hints of more hikes could press the rupee.</p>
 <p class="follow" style="margin-top:40px;color:{MARI}">{e(FOLLOW3)}</p>
</div>''')

# 4 · split-horizontal: words above, ledger below
S[4] = dict(bg=MIST, art="slide-4.png", html=f'''
<div class="col" style="left:72px;top:150px;width:936px">
 <h2 style="color:{INK};font-size:96px">{e(H[4])}</h2>
 <p class="big" style="color:{INK};margin-top:40px">₹333–351 a share</p>
 <p class="body" style="color:{INK};margin-top:32px;font-size:32px">Up to ₹900 crore from new shares goes to the lender for small-business loans.</p>
</div>
<div class="plate" style="left:72px;top:990px;width:420px;background:{CREAM};color:{INK}"><b style="color:{GAIN}">New shares</b> send up to ₹900 crore to the lender.</div>
<div class="plate" style="left:560px;top:990px;width:448px;background:{CREAM};color:{INK}"><b style="color:{REDT}">Existing holders</b> sell the rest.</div>
<div class="plate" style="left:72px;top:1120px;width:936px;background:{INK};color:{CREAM};font-weight:600">{e(OPEN[4])}</div>''')

# 5 · diagonal: the road of pulses runs to the port
S[5] = dict(bg=DEEP, art="slide-5g.png", html=f'''
<div class="col" style="left:72px;top:290px;width:560px;background:rgba(23,63,58,.92);padding:22px 26px 26px 0">
 <h2 style="color:{CREAM};font-size:96px">{e(H[5])}</h2>
 <p class="body" style="color:{CREAM};margin-top:40px;font-size:32px">India’s envoy wants long-term Canadian investment in return for wider access to its farm market.</p>
 <p class="body" style="color:{CREAM};margin-top:24px;font-size:30px">Duty-free quotas for Canadian <b style="color:{MARI}">lentils and yellow peas</b> are under discussion. India seeks access for its <b style="color:#F3A89F">textile and footwear</b> exporters. No terms are agreed.</p>
</div>
<div class="plate" style="left:72px;top:1110px;width:700px;background:{DEEP};color:{CREAM};font-weight:700;font-size:32px">{e(OPEN[5])}</div>''')

# 6 · cards-grid: four ink panels, captions on cream plates
def card(x, y, title, text):
    return f'<div class="card" style="left:{x}px;top:{y}px"><b>{e(title)}</b>{e(text)}</div>'
S[6] = dict(bg=MIST, art="slide-6g.png", html=f'''
<div class="plate" style="left:0;top:120px;width:1080px;background:{CREAM};padding:20px 72px"><h2 style="color:{INK};font-size:84px">{e(H[6])}</h2></div>
{card(72, 440, "Power Grid Corporation of India", "Approves ₹373.86 cr for ground wires.")}
{card(552, 440, "Housing and Urban Development Corporation", "Lends ₹5,000 cr for Dharavi redevelopment.")}
{card(72, 850, "Godrej Properties", "Plans ₹10,000 cr in Telangana.")}
{card(552, 850, "Castrol India", "Investors contest its ₹11.50 dividend cut.")}
<div class="plate" style="left:72px;top:1130px;width:936px;background:{CREAM};color:{REDT};font-weight:700;font-size:32px">{e(OPEN[6])}</div>''')

# 7 · timeline-rail: three knotted tags carry the times
def stamp(x, y, w, big, small):
    return f'<div class="stamp" style="left:{x}px;top:{y}px;width:{w}px"><b>{big}</b>{small}</div>'
S[7] = dict(bg=TEAL, art="slide-7t.png", html=f'''
<div class="col" style="left:72px;top:150px;width:936px"><h2 style="color:{CREAM};font-size:96px">{e(H[7])}</h2></div>
{stamp(72, 800, 270, "10:00 a.m.", "Wednesday: Veritas Finance IPO opens.")}
{stamp(404, 800, 270, "8:15 p.m.", "Wednesday: Bank of Canada decides on rates.")}
{stamp(736, 800, 272, "12:30 a.m.", "Thursday: the Federal Reserve decides.")}
<div class="plate" style="left:72px;top:1040px;width:936px;background:{CREAM};color:{INK};font-weight:600">All times IST. After the Fed speaks, watch whether the rupee holds its gains.</div>''')

# 8 · centered-poster: the arch wall as the brand sign
S[8] = dict(bg=DEEP, art="slide-8.png", html=f'''
<div class="col" style="left:72px;top:430px;width:640px">
 <h2 style="color:{CREAM};font-size:104px">{e(H[8])}</h2>
 <p class="cta" style="color:{MARI};margin-top:40px;font-size:40px;line-height:1.15">{e(CTA8)}</p>
</div>''')

CSS = f'''
*{{box-sizing:border-box}}body{{margin:0}}
section{{position:relative;width:1080px;height:1350px;overflow:hidden}}
section>img{{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}}
.col,.plate,.card,.stamp{{position:absolute}}
h2{{font-family:Tanker,sans-serif;font-weight:400;line-height:.95;margin:0;text-wrap:balance}}
p,.row{{margin:0}}
.col p,.plate,.card,.stamp,.row{{font-family:Inter,sans-serif}}
.body{{font-size:34px;line-height:1.22;font-weight:500}}
.big{{font-family:Inter,sans-serif;font-size:64px;font-weight:700;line-height:1}}
.sm{{font-size:26px;line-height:1.2;font-weight:500}}
.lab2{{font-size:28px;font-weight:700;line-height:1.2;margin-bottom:6px}}
.open{{font-family:Inter,sans-serif;font-size:32px;font-weight:700;line-height:1.2}}
.follow{{font-size:30px;font-weight:600;line-height:1.25}}
.cta{{font-size:46px;font-weight:700}}
.row{{font-family:Inter,sans-serif;font-size:44px;font-weight:600;line-height:1.15;margin-bottom:16px}}
.row::first-line{{font-size:28px;font-weight:500;line-height:1.15;color:var(--lab);background:var(--chip)}}
.plate{{padding:14px 20px;font-size:30px;line-height:1.22;font-weight:500}}
.card{{width:456px;background:{CREAM};color:{INK};padding:14px 18px;font-family:Inter,sans-serif;font-size:29px;line-height:1.2;font-weight:500}}
.card b{{display:block;font-size:34px;font-weight:700;margin-bottom:4px}}
.stamp{{background:{CREAM};color:{INK};padding:14px 16px;font-family:Inter,sans-serif;font-size:26px;line-height:1.2;font-weight:500}}
.stamp b{{display:block;font-size:44px;font-weight:700;line-height:1.1;margin-bottom:4px}}
'''
TOP = {n: f'<div style="position:absolute;left:0;top:0;width:1080px;height:150px;background:linear-gradient(180deg,{DEEP if n!=7 else TEAL} 0,{DEEP if n!=7 else TEAL} 70%,transparent)"></div>' for n in (5, 7, 8)}
page = ('<!doctype html><meta charset="utf-8"><link rel="stylesheet" href="../../../../engine/runtime/fonts/library.css">'
        f'<style>{CSS}</style>' + "".join(
        f'<section id="s{n}" style="background:{s["bg"]}"><img src="../assets/seedream/{s["art"]}" alt="">{TOP.get(n,"")}{s["html"]}</section>'
        for n, s in S.items()))
(build / "slides.html").write_text(page)
with sync_playwright() as p:
    b = p.chromium.launch(args=["--no-sandbox"])
    t = b.new_page(viewport={"width": 1080, "height": 1350}, device_scale_factor=2)
    t.goto((build / "slides.html").as_uri())
    t.evaluate("document.fonts.ready")
    t.wait_for_timeout(500)
    for n in S:
        t.locator(f"#s{n}").screenshot(path=build / f"slide-{n}.png")
    b.close()
print("rendered", list(S))
