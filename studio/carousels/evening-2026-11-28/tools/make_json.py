#!/usr/bin/env python3
"""Write carousel.json for evening-2026-11-28 (colours come from color.json; nothing typed here)."""
import json
from pathlib import Path

D = Path(__file__).resolve().parents[1]
R = D.parents[2]
C = json.loads((D / "color.json").read_text())
SL = C["slides"]
NOTES = "studio/carousels/evening-2026-11-28/notes.md"
pal = lambda n: SL[str(n)]["palette"]
chrome = lambda n: ({"wm": C["type_soft"], "brand": C["type"], "swipe": C["accent"]} if SL[str(n)].get("chromeInk") == "light" else {"wm": SL[str(n)]["ink"], "brand": SL[str(n)]["ink"], "swipe": SL[str(n)]["accent"]})


def clip(n, **kw):
    s = {"type": "clip", "src": f"studio/carousels/evening-2026-11-28/build/slide-{n}.png", "frame": 0, "y": 0.5,
         "chromeInk": SL[str(n)]["chromeInk"], "palette": pal(n)}
    s.update(kw)
    c = chrome(n)
    if c and "chromeColors" not in kw:
        s["chromeColors"] = c
    return s


poster = json.loads((R / "studio/posters/evening-2026-11-28-cover/poster.json").read_text())
ct = poster.get("coverTest", {})
cover = {"type": "cover", "poster": "evening-2026-11-28-cover", "look": ct.get("look", poster.get("look", "thermal-cover")),
         "slot": "signature", "component": "HOOK", "kicker": "", "title": "Inflation just broke the RBI's 6% ceiling", "sub": "", "source": "claude:poster-artist thermal-camera cartoon cover",
         "chromeInk": "light", "chromeColors": {"wm": C["type_soft"], "brand": C["type"], "swipe": C["accent"]},
         "palette": pal(1), "coverTest": ct}

slides = [
    cover,
    clip(2, look="thermometer-ledger-oat", slot="data", component="LOCK-IN", source="data:thermometer ledger, 6.09% over the 6% ceiling",
         copy=["The print came in hot.", "Inflation crossed the line.", "6.09%", "Retail prices rose 6.09% per year in October, from 5.54% in September. Economists expected 5.93%.",
               "Food prices rose 8.94% per year; onions, 116%.", "6% ceiling", "4% target", "Sep 5.54%"],
         cite="notes.md rows F1 (6.09% Oct, 5.54% Sep), F4 (5.93% expected), F5 (food 8.94%), F6 (onions 116%), F3 (6% ceiling, 4% target)"),
    clip(3, look="thermal-contour-field", slot="signature-follow", component="BODY 1", source="claude:thermal contour field behind the text",
         art="the poster-artist's thermal contour art, open space behind the text on a plate", textOn="plate", follow="macro-in-rupees", followArrow="up-left",
         followStyle="ruler", followForm="a sage ruler line climbs the right margin from the follow tab and ends in an arrowhead under the header",
         followPointer="a sage ceiling-ruler line climbs the right margin and turns left to an arrowhead under the header, where Follow sits",
         followCarrier="a ledger tab (outlined card with a dotted rule) at the bottom of the slide", followArrowTip=[0.4, 0.06],
         copy=["Why it matters now", "The RBI already warned.", "It raised its repo rate to 5.50% per year on 7 October. Next, it said, is a hike or a pause.",
               "Festive demand may add more.", "Follow Rupee Mechanics", "for policy moves, explained in rupees."],
         cite="notes.md rows F11 (repo 5.50% on 7 Oct), F12 (hike or pause), F16 (festive demand)"),
    clip(4, look="base-step-lanes", slot="explainer", component="BODY 1b", source="data:base-step lane and fixed-vs-floating bars",
         copy=["The mechanism", "A flat base made it louder.", "Last October: flat.", "This October: counts in full.", "Prices barely moved last October, after the GST cut.",
               "Loans: fixed", "Borrowing: resets fast", "JM Financial says fixed-rate lenders like Shriram Finance face squeezed margins: funding costs reset first."],
         cite="notes.md rows F9 (flat base Oct 2025), F21 (Shriram fixed-rate), F22 (JM Financial: fixed-rate lenders most exposed)"),
    clip(5, chromeColors={"wm": C["type"], "brand": C["type"], "swipe": C["type"]}, look="heat-vent-inversion", slot="wild", component="REHOOK 1", wild=True, source="data:heat-vent slats with a diverging bar chart",
         copy=["The twist", "The stocks it should hurt went up.", "Nestlé India's chief flagged high sugar and oil costs.",
               "Nifty FMCG +5.1%", "Nestlé India +4.4%", "Nifty Bank +2.5%", "Nifty 50 +1.2%", "Shriram Finance −8.0%"],
         cite="notes.md Prices table (12 Nov to 27 Nov closes, NSE + Yahoo agree): Nifty FMCG +5.1%, Nestlé India +4.4%, Nifty Bank +2.5%, Nifty 50 +1.2%, Shriram Finance −8.0%"),
    clip(6, look="dot-census-dusk", slot="proof", component="BODY 3", source="data:43-dot census, 19 lit",
         copy=["The evidence", "It is spreading past food.", "19 of 43", "CPI sub-groups rose 4% or more per year in October, up from 14 in September.", "Core inflation was 4.5% per year."],
         cite="notes.md rows F8 (19 of 43 sub-groups, from 14), F7 (core 4.5%)"),
    clip(7, look="calendar-ledger-rail", slot="explainer", component="CLOSING", source="data:calendar rail",
         cta="Save this. Lenders or food makers first?",
         copy=["The week ahead", "Three dates decide.", "30 Nov", "Q2 GDP, Finance Ministry estimate: 7.35% per year.", "4 Dec", "RBI decision", "14 Dec", "November CPI",
               "Friday decides who pays for it.", "Save this. Lenders or food makers first?"],
         cite="notes.md rows F18 (GDP Mon 30 Nov), F23 (Nestlé CMD on costs), F19 (nowcast 7.35%), F14 (MPC decision Fri 4 Dec), F15 (+25 bps expected), F20 (CPI 14 Dec)"),
    clip(8, look="thermal-bloom-close", slot="follow", component="CTA", type="end", follow="big-calm",
         line="When markets shake, we show the numbers.", cta="Follow Rupee Mechanics for calm, clear takes on the big days.",
         source="claude:thermal bloom close", copy=["When markets shake, we show the numbers.", "Follow Rupee Mechanics for calm, clear takes on the big days."]),
]
slides[7].pop("src"); slides[7]["clip"] = {"src": "studio/carousels/evening-2026-11-28/build/slide-8.png", "frame": 0, "y": 0.5}
slides[7].pop("frame"); slides[7].pop("y")

caption = ("Inflation broke the RBI's 6% ceiling, and the market has two days to get ready.\n\n"
           "Retail inflation was 6.09% in October, up from 5.54% in September, the first breach under the new CPI series. "
           "Part of the jump is a flat base: last October's prices barely moved after the GST cut.\n\n"
           "A hike hits fixed-rate lenders first. Since 12 November, Nifty FMCG is up 5.1% and Nifty Bank 2.5%, while Shriram Finance is down 8.0%.\n\n"
           "The week ahead: Q2 GDP on Mon 30 Nov, the RBI decision on Fri 4 Dec (economists see +25 bps), November CPI on Mon 14 Dec.\n\n"
           "Which feels it first: lenders or food makers? Tell us in the comments. Follow Rupee Mechanics for calm, clear takes on the big days.\n\n"
           "Not investment advice.")
data = {"story": "evening-2026-11-28", "title": "Inflation just broke the RBI's 6% ceiling", "theme": "paper", "facts": NOTES,
        "structure": {"HOOK": 1, "LOCK-IN": 2, "BODY 1": [3, 4], "REHOOK 1": 5, "BODY 2": 5, "BODY 3": 6, "CLOSING": 7, "CTA": 7},
        "fonts": {"head": "Fraunces", "body": "Satoshi"}, "supersample": 2,
        "acronyms": ["CPI", "CTA", "GDP", "GST", "FMCG", "NSE", "RBI", "MPC", "FY27", "JM", "CMD", "Q2"],
        "slides": slides, "caption": caption, "lens": "macro", "postDate": "2026-11-28",
        "practical": {"companies": ["Shriram Finance", "Nestlé India"], "effectSlide": 4,
                      "moves": ["Shriram Finance -8.0%", "Nestlé India +4.4%", "Nifty FMCG +5.1%", "Nifty Bank +2.5% (12→27 Nov)"]}}
(D / "carousel.json").write_text(json.dumps(data, indent=1, ensure_ascii=False))
print("ok", len(slides))
