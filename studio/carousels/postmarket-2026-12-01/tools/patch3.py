import json
from pathlib import Path
D = Path(__file__).resolve().parents[1]
ROOT = D.parents[2]


def sub(p, pairs):
    s = p.read_text()
    for a, b in pairs:
        assert a in s, a
        s = s.replace(a, b)
    p.write_text(s)


W = 'style="white-space:normal;width:290px;'
sub(D / "build/slides.html", [
    # slide 2
    ('Nifty trimmed November\'s gain</div>', 'Nifty trimmed November\'s gain.</div>'),
    ('<div class="t tag light" style="left:72px;top:1030px">Sensex · −0.63%</div>', f'<div class="t tag light" {W}left:72px;top:1030px">Sensex fell 0.63% of its value.</div>'),
    ('<div class="t tag light" style="left:384px;top:1030px">Bank Nifty · −0.96%</div>', f'<div class="t tag light" {W}left:384px;top:1030px">Bank Nifty fell 0.96% of its value.</div>'),
    ('<div class="t tag light" style="left:726px;top:1030px">VIX, the fear gauge</div>', f'<div class="t tag light" {W}left:696px;top:1030px">VIX is the market\'s fear gauge.</div>'),
    ('left:72px;top:1088px">84,483.08', 'left:72px;top:1122px">84,483.08'),
    ('left:384px;top:1088px">64,168.05', 'left:384px;top:1122px">64,168.05'),
    ('left:726px;top:1088px">15.77', 'left:696px;top:1122px">15.77'),
    # slide 3
    ('Holders cashed in before rate week</div>', 'Holders cashed in before rate week.</div>'),
    ('November lifted the Sensex <span class="f">14.18%</span> and the Nifty <span class="f">13.43%</span>, so holders sold to lock in gains. The RBI decides on <span class="acc-t">4 December</span>, the Fed on <span class="acc-t">9 December</span>.',
     'November lifted the Sensex <span class="f">14.18%</span> of its value and the Nifty <span class="f">13.43%</span>, so holders sold to lock in gains. The RBI decides on <span class="f">4 December</span>, the Fed on <span class="f">9 December</span>.'),
    ('<div class="t tag" id="fol3" style="left:72px;top:1126px;color:#F4EEF8;font-size:28px">',
     '<div class="obj" style="left:56px;top:1108px;width:720px;height:62px;border:2px solid #1E8F86;background:rgba(30,143,134,.12)"><i style="position:absolute;left:-9px;top:21px;width:16px;height:16px;background:#15123A"></i><i style="position:absolute;right:-9px;top:21px;width:16px;height:16px;background:#15123A"></i></div>\n  <div class="t tag" id="fol3" style="left:84px;top:1126px;color:#1E8F86;font-size:28px">'),
    # slide 4
    ('<div class="t tag" style="left:72px;top:575px">Nifty Auto, the weakest of the seven</div>', '<div class="t tag" style="left:72px;top:575px">Nifty Auto was the weakest of the seven.</div>'),
    ('Two Tata stocks jumped anyway.', 'Tata Investment Corporation and Tata Chemicals jumped anyway.'),
    ('<div class="t b" style="left:72px;top:1060px;color:#F4EEF8">', '<div class="t b" style="left:72px;top:1060px;width:936px;color:#F4EEF8">'),
    # slide 5
    ('Tata stocks pop on a listing push</div>', 'Tata stocks pop on a listing push.</div>'),
    ('About $834 million was added across Tata group stocks.', 'About $834 million was added across the group\'s stocks.'),
    # slide 6
    ('The rupee held as money poured in</div>', 'The rupee held as money poured in.</div>'),
    ('per US dollar at the close</div>', 'The rupee closed at this per US dollar.</div>'),
    # slide 7
    ('What Friday could bring</div>', 'Friday\'s choice</div>'),
    ('bp, a basis point, is 0.01 percentage point. The repo rate is what the RBI charges banks.', 'bp: 0.01 percentage point. Repo rate: what the RBI charges banks.'),
    ('Repo rate to 6%</div>', 'Repo rate to 6% per year</div>'),
    ('The consensus, 40% odds', 'The consensus, odds of 40%'),
    ('Nomura\'s call, 60% odds', 'Nomura\'s call, odds of 60%'),
    # slide 8
    ('Follow <span class="f acc-t">The Rupee Magazine</span> before the next rate decision.', '<span class="f" style="font-weight:800">Follow The Rupee Magazine</span> before the next rate decision.'),
])
sub(ROOT / "studio/posters/postmarket-2026-12-01-cover/poster.html", [
    ('.tail{position:absolute;left:72px;top:648px;font-weight:500;font-size:50px', '.tail{position:absolute;left:72px;top:648px;font-weight:500;font-size:44px'),
])
c = D / "color.json"
j = json.loads(c.read_text())
j["slides"]["3"]["follow"] = {"accent": "#1E8F86"}
c.write_text(json.dumps(j, indent=1, ensure_ascii=False))

n = D / "notes.md"
t = n.read_text()
if "HOOK:" not in t:
    t = t.replace("## Structure\nHOOK 1 · LOCK-IN 2 · BODY 1 3 · REHOOK 1 4 · BODY 2 5 · BODY 3 6 · CLOSING 7 · CTA (the solo follow slide) 8", "")
    t = t.rstrip() + """

## Structure
HOOK: Nifty brakes hard after its best month since 2020. (slide 1)
4S: subject ✓ · stakes ✓ · simple ✓ · superclear ✓
LOCK-IN (data): Nifty trimmed November's gain. (slide 2)
BODY 1 — insight: holders cashed in before a rate-decision week. (slide 3)
REHOOK 1: Tata Investment Corporation and Tata Chemicals jumped anyway. (slide 4)
BODY 2 — insight: a listing push lifted two stocks while every sector fell. (slide 5)
BODY 3 — insight: the rupee held and foreign money kept coming. (slide 6)
CLOSING: The RBI speaks on 4 December. (slide 7)
CTA: Follow The Rupee Magazine before the next rate decision. (slide 8, the solo follow slide)

## Assets
- Slide 6 photo: Reserve Bank of India, Mumbai (Wikimedia Commons, "Reserve Bank Of India - RBI Mumbai.jpg"), https://upload.wikimedia.org/wikipedia/commons/6/6c/Reserve_Bank_Of_India_-_RBI_Mumbai.jpg ; duotoned from approved colour tokens, no signature or watermark found in the crop.
- Today's closes are Yahoo-only by editor override (kept off the slides).
"""
    n.write_text(t)

w = D / "tools/write_json.py"
s = w.read_text()
rep = [
    ('"Nifty trimmed November\'s gain", "30 November"', '"Nifty trimmed November\'s gain.", "30 November"'),
    ('"Sensex · −0.63%", "84,483.08", "Bank Nifty · −0.96%", "64,168.05", "VIX, the fear gauge", "15.77"]',
     '"Sensex fell 0.63% of its value.", "84,483.08", "Bank Nifty fell 0.96% of its value.", "64,168.05", "VIX is the market\'s fear gauge.", "15.77"]'),
    ('"Holders cashed in before rate week",\n               "November lifted the Sensex 14.18% and the Nifty 13.43%, so holders',
     '"Holders cashed in before rate week.",\n               "November lifted the Sensex 14.18% of its value and the Nifty 13.43%, so holders'),
    ('"Nifty Auto, the weakest of the seven",', '"Nifty Auto was the weakest of the seven.",'),
    ('"Two Tata stocks jumped anyway."', '"Tata Investment Corporation and Tata Chemicals jumped anyway."'),
    ('copy=["Tata group", "Tata stocks pop on a listing push", "Closing note · 1 December 2026", "Tata Sons, the group\'s parent company, listing push",\n               "+9.30%", "Tata Investment Corporation", "₹649.65", "Tata Chemicals +3.95%", "₹696.85 close", "Closed higher",\n               "About $834 million was added across Tata group stocks."]',
     'copy=["Tata group", "Tata stocks pop on a listing push.", "+9.30%", "Tata Investment Corporation closed 9.30% of its price higher, at ₹649.65.",\n               "Tata Chemicals rose 3.95% of its price, to ₹696.85.", "About $834 million was added across the group\'s stocks."]'),
    ('"The rupee held as money poured in", "₹92.51", "per US dollar at the close",', '"The rupee held as money poured in.", "₹92.51", "The rupee closed at this per US dollar.",'),
    ('copy=["What Friday could bring", "Half a point or a quarter?",\n               "bp, a basis point, is 0.01 percentage point. The repo rate is what the RBI charges banks.",\n               "25 bp", "50 bp", "0.25 percentage point", "Repo rate to 6%", "The consensus, 40% odds", "Nomura\'s call, 60% odds",',
     'copy=["Friday\'s choice", "Half a point or a quarter?",\n               "bp: 0.01 percentage point. Repo rate: what the RBI charges banks.",\n               "25 bp", "50 bp", "0.25 percentage point", "Repo rate to 6% per year", "The consensus, odds of 40%", "Nomura\'s call, odds of 60%",'),
    ('    "practical": {"companies": ["Tata Investment Corporation", "Tata Chemicals"]},\n', ''),
    ('"layout": "stack-bottom", medium="code-illustration"', '"layout": "stack-bottom", medium="code-illustration"'),
]
for a, b in rep:
    if a in s:
        s = s.replace(a, b)
    else:
        print("MISSING", a[:60])
s = s.replace('textOn="scrim", follow="own", chromeInk="light",',
              'textOn="scrim", follow="own", chromeInk="light", followCarrier="a ticket stub with notched ends outlined in teal, holding the follow line", followStyle="ticket-stub",\n         chromeColors={"wm": "#F4EEF8", "brand": "#1E8F86", "swipe": "#F4EEF8"},')
for n_ in ("4", "6"):
    pass
s = s.replace('chromeInk="light",\n         copy=["Sectors', 'chromeInk="light", chromeColors={"wm": "#F4EEF8", "brand": "#1E8F86", "swipe": "#F4EEF8"},\n         copy=["Sectors')
s = s.replace('chromeInk="light",\n         copy=["Rupee and', 'chromeInk="light", chromeColors={"wm": "#F4EEF8", "brand": "#1E8F86", "swipe": "#F4EEF8"},\n         copy=["Rupee and')
s = s.replace('"palette": pal(8), "chromeInk": "light",', '"palette": pal(8), "chromeInk": "light", "chromeColors": {"wm": "#F4EEF8", "brand": "#1E8F86", "swipe": "#F4EEF8"},')
s = s.replace('"kicker": "1 December · Close",', '"chromeColors": {"wm": "#F4EEF8", "brand": "#1E8F86", "swipe": "#F4EEF8"}, "kicker": "1 December · Close",')
w.write_text(s)
