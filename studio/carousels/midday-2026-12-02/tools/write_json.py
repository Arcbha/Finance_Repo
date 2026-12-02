"""Writes studio/carousels/midday-2026-12-02/carousel.json (slide 1 = the cover still until the audit, freshness and desk-editor pass)."""
import json
from pathlib import Path

D = Path(__file__).resolve().parents[1]
poster = json.loads((D.parents[1] / "posters/midday-2026-12-02-cover/poster.json").read_text())

LIGHT = {"chromeInk": "dark", "chromeColors": {"wm": "#2A1030", "brand": "#C8156A", "swipe": "#0B6B66"}}
DARK = {"chromeInk": "light", "chromeColors": {"wm": "#F4F0FF", "brand": "#FF6FAE", "swipe": "#4FD3C8"}}


def clip(n, **k):
    return {"type": "clip", "src": f"studio/carousels/midday-2026-12-02/build/slide-{n}.png", "frame": 0, "y": 0.5, **k}


slides = [
    {"type": "cover", "poster": "midday-2026-12-02-cover", "look": "isometric-room-on-a-deposit-slip", "slot": "signature", "component": "HOOK",
     "layout": "stack-top-left", "medium": "editor-art", "motif": "isometric",
     "source": "editor-art: the editor's 3D isometric room, kept (upscaled, cut from its ground), our headline over it",
     "kicker": "Friday's RBI call:", "title": "Friday's RBI call: 25 or 50, who pays?", "sub": "", "hold": 2.5,
     "palette": {"ground": "#FFF4BE", "accent": "#C8156A"}, "focal": "the isometric home room under the headline", **LIGHT},
    clip(2, palette={"ground": "#FFF4BE", "accent": "#C8156A"}, look="room-corner-bleeds-off-the-slip", slot="data", component="LOCK-IN",
         kind="number", motif="numeral", layout="numeral-bleed", medium="editor-art", heading="The second 25 bps costs ₹788 more a month.",
         openLine="So who decides, and who else pays?", pays="slide 3: the RBI decides on Friday; economists split 25 vs 50",
         art="the cover's room cropped hard into the bottom-right corner, bleeding off the slip, under one giant berry figure",
         artFact="₹50 lakh, 20 years: EMI ₹41,822 at 8.00%, ₹42,603 at 8.25% (+₹781), ₹43,391 at 8.50% (+₹1,569); gap ₹788", chartArea=0.5,
         source="editor-art: room crop + type",
         cite="notes.md EMI rupee maths (own formula; second check: any bank EMI calculator at 8%/20y/₹50 lakh)",
         copy=["Say your home loan is ₹50 lakh, 20 years, at 8%", "The second 25 bps costs", "₹788", "more a month.", "Now: ₹41,822 a month.",
               "+25 bps: ₹42,603, up ₹781.", "+50 bps: ₹43,391, up ₹1,569."], **LIGHT),
    clip(3, palette={"ground": "#FBE592", "accent": "#C8156A"}, look="room-tipped-toward-the-50-side", slot="signature-follow", component="BODY 1",
         kind="character", motif="object", layout="annotated-object", medium="editor-art", heading="The RBI decides on Friday.",
         openLine="How does a decision in Mumbai reach your EMI?", pays="slide 4: repo-linked loans reset within 3 months",
         source="editor-art: the cover's room, mirrored and tipped, between the two camps", textOn="open-space",
         art="the cover's room back, mirrored and tipped toward the 50 side, between the 50 bps camp (left) and the 25 bps camp (right)",
         artFact="MPC met Wed 2 Dec, decides Fri 4 Dec; repo 5.50% since 7 Oct; ICRA and SBI Research expect 50 bps, Deloitte and Kotak Mutual Fund 25 bps",
         follow="own", followStyle="solid-hairline-then-teal-line",
         followCarrier="a solid hairline rule under the story with the follow words printed in teal below it",
         coverEcho={"element": "the isometric room", "cover": "the room sits upright under the headline",
                    "s3": "the room comes back mirrored and tipped toward the 50 side, between the two camps of economists",
                    "context": "the economists are split between 25 and 50 bps"},
         insight=True, cite="notes.md rows 1, 2, 7 (ET MPC article + ET FPI/poll; SCC Online + Moneylife)",
         copy=["This week", "The RBI decides on Friday.",
               "Its rate panel met on Wednesday, 2 December, and gives its call on Friday, 4 December. The repo rate has been 5.50% since 7 October. Economists are split:",
               "50 bps", "ICRA and SBI Research", "25 bps", "Deloitte and Kotak Mutual Fund",
               "Follow The Rupee Magazine: Friday's decimal, turned into your monthly bill."], **LIGHT),
    clip(4, palette={"ground": "#FFF4BE", "accent": "#0B6B66"}, look="room-conduit-zoomed-as-the-rate-pipe", slot="explainer", component="REHOOK 1",
         kind="data-art", motif="machine", layout="inset-zoom", medium="editor-art", heading="Hike to EMI in 3 months.",
         openLine="Same hike, but not every bank gets it at the same speed.", pays="slide 5: the loan mix, 53% at ICICI Bank vs 28% at SBI",
         source="editor-art: a zoom into the room's red conduit", art="a framed zoom into the room's red conduit and cylinder: the pipe from the rate to your EMI",
         artFact="repo-linked loans reset at least every 3 months", chartArea=0.5,
         cite="notes.md row 10 (RBI external-benchmark lending circular 4 Sep 2019; bank reset pages)",
         copy=["From Friday's call to your EMI", "Hike to EMI in 3 months.",
               "Loans tied to the repo rate (what the RBI charges banks) reset at least every 3 months.",
               "Friday: the repo rate", "Your EMI, within 3 months", "Same hike, but not every bank gets it at the same speed."], **LIGHT),
    clip(5, palette={"ground": "#2B0F2E", "accent": "#FF6FAE"}, look="loan-mix-bars-cut-from-the-room", wild=True, slot="wild", component="BODY 2",
         kind="data-art", motif="bars", layout="split-vertical", medium="editor-art", heading="The loan mix sets the margin.",
         openLine="What did the market do going into Friday?", pays="slide 6: the closes of 1 Dec",
         source="editor-art: two bars cut from the room's orange door frame and conduit", art="two loan-mix bars on plum, each filled with a cut of the room's own orange material: 53% and 28%",
         artFact="53% of ICICI Bank's loans (Mar 2025) and 28% of SBI's (Feb 2025) follow the repo or another external benchmark", chartArea=0.5,
         cite="notes.md row 11 (ICICI Bank Q4 FY25 disclosure; SBI chairman Feb 2025; dated, definitions differ)",
         copy=["Same hike, different bank", "The loan mix sets the margin.", "ICICI Bank, March 2025", "53%", "State Bank of India, February 2025", "28%",
               "of loans follow the repo rate. The more of them, the faster a hike reaches the bank's income."], **DARK),
    clip(6, palette={"ground": "#FFF4BE", "accent": "#C8156A"}, look="closes-as-bars-cut-from-the-room", slot="proof", component="BODY 3",
         kind="data-art", motif="bars", layout="cards-grid", medium="editor-art", heading="Lenders moved into the meeting.",
         openLine="So what happens on Friday?", pays="slide 7: what to watch",
         source="data: NSE + Yahoo closes, bars cut from the room", art="five closes as bars off a centre line, loss bars from the room's conduit, gain bars from its white panel",
         artFact="30 Nov to 1 Dec: SBI -2.47%, ICICI Bank -2.32%, HDFC Bank -0.71%, LIC Housing Finance +2.99%, Bajaj Housing Finance +0.45%", chartArea=0.5,
         cite="notes.md row 15 (NSE + Yahoo agree to the paisa); rows 12-13 (HDFC Bank NIM 3.16%, ICICI Bank 4.18%)",
         copy=["30 November to 1 December closes", "Lenders moved into the meeting.", "−2.47%", "State Bank of India", "ICICI Bank −2.32%", "HDFC Bank −0.71%",
               "LIC Housing Finance +2.99%", "Bajaj Housing Finance +0.45%",
               "July to September margins fell at HDFC Bank (3.16%) and ICICI Bank (4.18%), before the hike.", "Lenders moved before the RBI did."], **LIGHT),
    clip(7, palette={"ground": "#2B0F2E", "accent": "#4FD3C8"}, look="dated-rail-beside-the-room-door", slot="explainer", component="CLOSING",
         kind="steps", motif="door", layout="timeline-rail", medium="editor-art", heading="Friday is not the end.",
         openLine="", pays="slide 8: the follow slide",
         source="editor-art: the room's door cut from the render", art="a dated rail on plum beside a tall crop of the room's glowing door: the way on",
         artFact="Fri 4 Dec decision; repo-linked loans reset within 3 months; Oct-Dec bank results in January; Bisen (Kotak Mutual Fund) sees the repo near 6.25%",
         cite="notes.md rows 1, 7, 10",
         copy=["What to watch next", "Friday is not the end.", "Fri 4 Dec", "The number and the stance.", "By March", "Your loan's first reset.", "January",
               "First bank results since the hike.", "Later", "Kotak Mutual Fund's Abhishek Bisen sees the repo near 6.25%.",
               "Friday's number is one decimal. The EMI is yours, the margin is the bank's."], **DARK),
    {"type": "end", "look": "room-alone-on-the-slip", "slot": "follow", "component": "CTA", "layout": "statement", "medium": "editor-art", "motif": "isometric",
     "source": "follow:own", "follow": "own", "art": "the cover's room alone, small, under the follow line on the slip",
     "line": "Your EMI, before the bank tells you.", "cta": "Follow The Rupee Magazine for what each RBI decision costs your home loan.",
     "clip": {"src": "studio/carousels/midday-2026-12-02/build/slide-8.png", "frame": 0, "y": 0.5},
     "palette": {"ground": "#FFF4BE", "accent": "#C8156A"}, **LIGHT,
     "copy": ["Your EMI, before the bank tells you.", "Follow The Rupee Magazine for what each RBI decision costs your home loan."]},
]

caption = ("Friday's RBI call: 25 or 50, who pays?\n\nThe RBI's rate panel decides on Friday 4 December. The repo rate has been 5.50% since 7 October. "
           "ICRA and SBI Research expect a 50 bps hike; Deloitte and Kotak Mutual Fund expect 25 bps.\n\n"
           "On a ₹50 lakh, 20-year loan at 8% (an example), the EMI is ₹41,822. A 25 bps hike adds ₹781 a month; 50 bps adds ₹1,569. "
           "The second 25 bps is worth ₹788 a month. Loans tied to the repo rate reset at least every 3 months.\n\n"
           "Banks differ: 53% of ICICI Bank's loans follow the repo or another external benchmark (March 2025) against 28% at State Bank of India (February 2025). "
           "From 30 November to 1 December, State Bank of India fell 2.47%, ICICI Bank 2.32% and HDFC Bank 0.71%, while LIC Housing Finance rose 2.99%.\n\n"
           "Cover artwork inspired by the editor's bookmark.\n\nFollow The Rupee Magazine. Not investment advice.")

d = {
    "story": "midday-2026-12-02", "title": "Friday's RBI call: 25 or 50, who pays?", "kind": "midday", "postDate": "2026-12-02",
    "facts": "studio/carousels/midday-2026-12-02/notes.md",
    "structure": {"HOOK": 1, "LOCK-IN": 2, "BODY 1": 3, "REHOOK 1": 4, "BODY 2": 5, "BODY 3": 6, "CLOSING": 7, "CTA": 8},
    "fonts": {"head": "Unbounded", "body": "Satoshi"}, "supersample": 2,
    "acronyms": ["RBI", "EMI", "NIM", "ICRA", "SBI", "HDFC", "NSE", "MPC", "LIC", "CTA", "ICICI", "MCLR"],
    "lens": "macro", "shape": "versus",
    "shapeWhy": "the story is a split: 25 or 50 bps; two outcomes, two bills, the same lenders; spine: the split, the borrower's bill, the pipe, the lenders, the market's pre-position, what to watch",
    "insight": {"line": "The repo rate is one number, but it reaches your EMI within 3 months and each bank's income at the speed of its own loan mix.", "slide": 3},
    "dinnerNumber": {"text": "₹788 a month: the second 25 bps on a ₹50 lakh loan.", "slide": 2, "cite": "notes.md EMI rupee maths"},
    "rupeeMaths": {"text": "₹50 lakh at 8.00% for 20 years: EMI ₹41,822. +25 bps: +₹781. +50 bps: +₹1,569.", "slide": 2},
    "screenshot": {"slide": 2, "why": "one giant ₹788 with the three EMIs: the whole stake on one slide, with our wordmark"},
    "ctaKind": "none",
    "practical": {"companies": ["HDFC Bank Limited", "State Bank of India", "ICICI Bank Limited", "LIC Housing Finance Limited", "Bajaj Housing Finance Limited"],
                  "named": ["HDFC Bank Limited", "State Bank of India", "ICICI Bank Limited", "LIC Housing Finance Limited", "Bajaj Housing Finance Limited"],
                  "effectSlide": 6, "fallback": {"why": "named lenders are used", "impact": "Nifty Bank"},
                  "moves": ["State Bank of India -2.47% (30 Nov to 1 Dec 2026)", "ICICI Bank Limited -2.32%", "HDFC Bank Limited -0.71%",
                            "LIC Housing Finance Limited +2.99%", "Bajaj Housing Finance Limited +0.45%"]},
    "coverTest": poster["coverTest"], "slides": slides, "caption": caption,
}
(D / "carousel.json").write_text(json.dumps(d, indent=1, ensure_ascii=False) + "\n")
print("ok", len(slides))
