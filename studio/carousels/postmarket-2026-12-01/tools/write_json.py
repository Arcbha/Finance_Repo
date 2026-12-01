import json
from pathlib import Path
D = Path(__file__).resolve().parents[1]
ROOT = D.parents[2]
poster = json.loads((ROOT / "studio/posters/postmarket-2026-12-01-cover/poster.json").read_text())
col = json.loads((D / "color.json").read_text())["slides"]
B = "studio/carousels/postmarket-2026-12-01/build/slide-%d.png"


def pal(n):
    return dict(col[str(n)]["palette"])


def clip(n, **kw):
    s = {"type": "clip", "src": B % n, "frame": 0, "y": 0.5, "palette": pal(n)}
    s.update(kw)
    return s


slides = [
    {"type": "cover", "poster": "postmarket-2026-12-01-cover", "look": "stoppie-on-hatched-bars", "slot": "signature", "component": "HOOK",
     "layout": "diagonal", "medium": "editor-art", "motif": "bars", "source": "poster:postmarket-2026-12-01-cover",
     "chromeColors": {"wm": "#F4EEF8", "brand": "#1E8F86", "swipe": "#F4EEF8"}, "kicker": "1 December · Close", "title": "Nifty brakes hard after its best month since 2020", "sub": "",
     "coverTest": poster["coverTest"]},
    clip(2, look="split-edge-close", slot="data", component="LOCK-IN", layout="split-vertical", medium="type", motif="split-screen",
         source="data:split screen, November's high | 1 Dec dip", chromeInk="dark",
         art="a hard vertical edge splits a hatched dark half (November's high) from a light half (the 1 December dip); the weekly Nifty closes run across it as a stepped line",
         copy=["The close, 1 December", "Nifty trimmed November's gain.", "30 November", "26,150.55", "1 December", "−0.98%", "25,893.25",
               "Sensex fell 0.63% of its value.", "84,483.08", "Bank Nifty fell 0.96% of its value.", "64,168.05", "VIX is the market's fear gauge.", "15.77"],
         cite="notes.md rows 1 (Nifty 25,893.25, -0.98%, prev 26,150.55), 2 (Sensex 84,483.08, -0.63%), 3 (Bank Nifty 64,168.05, -0.96%), 4 (VIX 15.77)"),
    clip(3, look="rider-boot-down-rate-week", slot="signature-follow", component="BODY 1", layout="stack-bottom", medium="code-illustration", motif="figure",
         source="claude:the cover's rider, stopped", art="the cover's Nifty rider, now stopped with a boot down on the 1 December bar, looking up at the dashed RBI 4 Dec bar",
         textOn="scrim", follow="own", chromeInk="light", followCarrier="a ticket stub with notched ends outlined in teal, holding the follow line", followStyle="ticket-stub",
         chromeColors={"wm": "#F4EEF8", "brand": "#1E8F86", "swipe": "#F4EEF8"},
         coverEcho={"element": "the Nifty rider (plate 50) in teal, lilac and mulberry on the hatched bars",
                    "cover": "stoppie at the 30 Nov peak, rear wheel up, dust and grit",
                    "s3": "bike stopped upright, one boot down on the 1 Dec bar, helmet tilted up at the dashed RBI 4 Dec bar",
                    "context": "the day's pause: the market has stopped and is reading the next date, the RBI's 4 December decision"},
         copy=["Why it fell", "Holders cashed in before rate week.",
               "November lifted the Sensex 14.18% of its value and the Nifty 13.43%, so holders sold to lock in gains. The RBI decides on 4 December, the Fed on 9 December.",
               "Follow The Rupee Magazine for the moves behind the month."],
         cite="notes.md rows 5 (Sensex +14.18%, Nifty +13.43% in November), 8 (RBI 4 Dec), 9 (Fed 9 Dec)"),
    clip(4, look="split-flap-sector-board", slot="data", component="REHOOK 1", layout="stack-top-left", medium="chart", motif="board",
         source="data:sector closes as a departure board", art="a split-flap departure board of six sector rows, each with a mulberry bar sized to its fall",
         chromeInk="light", chromeColors={"wm": "#F4EEF8", "brand": "#1E8F86", "swipe": "#F4EEF8"},
         copy=["Sectors at the close", "No sector closed green", "−1.96%", "Nifty Auto was the weakest of the seven.",
               "Bank −0.96%", "Metal −0.63%", "IT −0.45%", "Pharma −0.37%", "Energy −0.16%", "FMCG −0.01%", "Tata Investment Corporation and Tata Chemicals jumped anyway."],
         cite="notes.md row 10 (Nifty Auto -1.96%, Bank -0.96%, Metal -0.63%, IT -0.45%, Pharma -0.37%, Energy -0.16%, FMCG -0.01%; none of the seven closed green)"),
    clip(5, look="closing-note-on-ink-desk", wild=True, slot="wild", component="BODY 2", layout="frame-in-frame", medium="document", motif="document",
         source="typeset:closing-note document", art="a typeset closing note, tilted on an ink-hatched desk, stamped 'Closed higher'; no logos",
         chromeInk="dark",
         copy=["Tata group", "Tata stocks pop on a listing push.", "+9.30%", "Tata Investment Corporation closed 9.30% of its price higher, at ₹649.65.",
               "Tata Chemicals rose 3.95% of its price, to ₹696.85.", "About $834 million was added across the group's stocks."],
         cite="notes.md row 11 (Tata Investment +9.30% ₹649.65, Tata Chemicals +3.95% ₹696.85; about $834 million added across Tata group stocks)"),
    clip(6, look="rbi-duotone-rupee-flows", slot="explainer", component="BODY 3", layout="split-horizontal", medium="photo", motif="duotone-photo",
         source="web:Wikimedia Commons, Reserve Bank Of India - RBI Mumbai.jpg", art="a duotone photograph of the RBI's Mumbai building over a dark hatched ground with a teal rule under it",
         chromeInk="light", chromeColors={"wm": "#F4EEF8", "brand": "#1E8F86", "swipe": "#F4EEF8"},
         copy=["Rupee and foreign money", "The rupee held as money poured in.", "₹92.51", "The rupee closed at this per US dollar.",
               "FIIs (foreign funds) bought over ₹1.44 lakh crore of Indian shares in November, a record."],
         cite="notes.md rows 12 (rupee 92.51 per dollar), 7 (FIIs over ₹1.44 lakh crore in November, a record)"),
    clip(7, look="quarter-or-half-bars", slot="proof", component="CLOSING", layout="split-vertical", medium="chart", motif="bars",
         source="data:25 bp vs 50 bp bars", art="two lit 3D bars, a quarter and a half, on a hairline baseline over a pale fog ground",
         chromeInk="dark",
         copy=["Friday's choice", "Half a point or a quarter?",
               "bp: 0.01 percentage point. Repo rate: what the RBI charges banks.",
               "25 bp", "50 bp", "0.25 percentage point", "Repo rate to 6% per year.", "The consensus: odds of 40%.", "Nomura sees odds of 60%.",
               "The RBI speaks on 4 December."],
         cite="notes.md row 8 (RBI 4 Dec; Nomura 50 bp, 60% odds, repo to 6%; the other 40% is 25 bp, the consensus)"),
    {"type": "end", "look": "bar-staircase-follow", "slot": "follow", "component": "CTA", "layout": "statement", "medium": "type", "motif": "type",
     "source": "follow:own", "follow": "own", "art": "a staircase of lit mulberry bars climbing to a dashed last step on an indigo ground",
     "line": "Rates, rupee and the dates that move them.", "cta": "Follow The Rupee Magazine before the next rate decision.",
     "clip": {"src": B % 8, "frame": 0, "y": 0.5}, "palette": pal(8), "chromeInk": "light", "chromeColors": {"wm": "#F4EEF8", "brand": "#1E8F86", "swipe": "#F4EEF8"},
     "copy": ["Rates, rupee and the dates that move them.", "Follow The Rupee Magazine before the next rate decision."]},
]

caption = ("The Nifty braked after its best month since 2020.\n\n"
           "The Nifty 50 fell 0.98% to 25,893.25. The Sensex closed at 84,483.08 (-0.63%) and Bank Nifty at 64,168.05 (-0.96%). "
           "India VIX, the fear gauge, read 15.77. None of the seven sectors we track closed green, with Auto the weakest at -1.96%. "
           "Holders cashed in after November added 14.18% to the Sensex and 13.43% to the Nifty.\n\n"
           "Two Tata stocks rose on a listing push: Tata Investment Corporation +9.30% and Tata Chemicals +3.95%. "
           "The rupee closed at 92.51 per dollar, and FIIs bought over 1.44 lakh crore rupees of Indian shares in November, a record.\n\n"
           "Next: the RBI decides on 4 December (Nomura sees a 50 bp hike, 60% odds; 25 bp is the consensus), and the Fed meets on 9 December.\n\n"
           "Photo: Reserve Bank of India, Mumbai, via Wikimedia Commons. Cover artwork inspired by the editor's bookmark.\n\n"
           "Follow The Rupee Magazine. Not investment advice.")

spec = {
    "story": "postmarket-2026-12-01",
    "title": "Nifty brakes hard after its best month since 2020",
    "facts": "studio/carousels/postmarket-2026-12-01/notes.md (every on-screen figure cites its row; today's closes are Yahoo-only by editor override)",
    "structure": {"HOOK": 1, "LOCK-IN": 2, "BODY 1": 3, "REHOOK 1": 4, "BODY 2": 5, "BODY 3": 6, "CLOSING": 7, "CTA": 8},
    "fonts": {"head": "Bricolage Grotesque", "body": "Satoshi"},
    "supersample": 2,
    "acronyms": ["CTA", "FIIs", "RBI", "VIX", "NSE", "US", "bp", "IT", "FMCG", "FII"],
    "slides": slides,
    "caption": caption,
}
(D / "carousel.json").write_text(json.dumps(spec, indent=1, ensure_ascii=False))
print("written", len(slides))
