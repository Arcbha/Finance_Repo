#!/usr/bin/env python3
"""Write carousel.json for midday-2026-11-30 (colours come from color.json; nothing typed here)."""
import json
from pathlib import Path

D = Path(__file__).resolve().parents[1]
R = D.parents[2]
SLUG = "midday-2026-11-30"
C = json.loads((D / "color.json").read_text())
SL = C["slides"]
N = f"notes.md"


def pal(n):
    return SL[str(n)]["palette"]


def chrome(n):
    s = SL[str(n)]
    if s["ground"][0] in (C["plate"], C["base"], C["ground"][1]) or n in (3, 5, 7, 8):
        return {"wm": C["type_soft"], "brand": C["type"], "swipe": s["accent"]}
    return {"wm": s["ink"], "brand": s["ink"], "swipe": s["accent"]}


def ink(n):
    return "light" if n in (3, 5, 7, 8) else "dark"


def clip(n, **kw):
    s = {"type": "clip", "src": f"studio/carousels/{SLUG}/build/slide-{n}.png", "frame": 0, "y": 0.5,
         "chromeInk": ink(n), "palette": pal(n), "chromeColors": chrome(n)}
    s.update(kw)
    return s


poster = json.loads((R / f"studio/posters/{SLUG}-cover/poster.json").read_text())
ct = poster["coverTest"]

cover = {"type": "cover", "poster": f"{SLUG}-cover", "title": "India's US tariff: 25% or 17%? Decided this week.",
         "kicker": "", "sub": "", "slot": "signature", "component": "HOOK", "look": "tote-bag-two-prices",
         "motif": "product", "layout": "annotated-object", "medium": "editor-art", "kind": "cover",
         "source": "claude:poster-artist, the editor's tote-bag bookmark rebuilt in code",
         "chromeInk": "light", "chromeColors": {"wm": C["type_soft"], "brand": C["type"], "swipe": SL["2"]["ink"]},
         "palette": {"ground": C["ground"][0], "accent": C["accent"]}, "coverTest": ct,
         "clip": {"src": f"studio/posters/{SLUG}-cover/loop.mp4", "from": 0, "to": 4}, "hold": 2.5, "swipe": False}

slides = [
    cover,
    clip(2, look="giant-one-cropped", slot="data", component="LOCK-IN", kind="number", motif="numeral", layout="numeral-bleed", medium="type",
         heading="With a deal, India would pay less than Bangladesh.",
         openLine="Who set these prices, and why now?",
         pays="slide 3: on 25 Nov the US proposed the two prices; talks began in Delhi on 30 Nov",
         art="a giant cropped numeral 1 bleeding off the right edge in harbour teal: the one point between India's 17% and Bangladesh's 18%",
         artFact="17% (India with a deal) vs 18% (Bangladesh) = 1 point", chartArea=0.5,
         source="type:a cropped numeral",
         labels=["One point apart: 17% and 18%"],
         copy=["25 November proposal", "With a deal, India would pay less than Bangladesh.",
               "Bangladesh 18% of the price. India 25%, or 17% if it signs.",
               "Who set these prices, and why now?", "One point apart: 17% and 18%"],
         cite="notes.md F2 (17% if India reaches a trade agreement), F4 (Bangladesh up to 18%), F1 (25%)"),
    clip(3, look="tote-on-the-quay", slot="signature-follow", component="BODY 1", kind="character", motif="object", layout="stack-bottom", medium="code-illustration",
         heading="Two prices, one bag.", openLine="What does that do to a shirt?",
         pays="slide 4: a ₹1,000 shirt, taxed 25% or 17% at the US port",
         source="claude: tote set down on a harbour quay, drawn in code with the cover's cotton weave", textOn="open-space",
         art="the cover's cotton tote set down on a harbour quay, the arm that carried it lowering it, the two rates stamped in ink on the cloth and a flat customs label on the bag",
         artFact="the two proposed rates, 25% and 17%, stamped in ink on the bag", chartArea=0.5,
         follow="foresight-risk", followStyle="stitch", followCarrier="a coral line under the story text, sewn on with a dashed stitch like a care label",
         labels=["New Delhi · 30 November: talks begin", "Made in India", "Ship to: United States"],
         coverEcho={"element": "the cotton tote bag with its two prices", "cover": "hanging from a shoulder, bound for the US",
                    "s3": "set down on the quay, its two rates stamped in ink on the cloth, a flat customs label on the side",
                    "context": "the proposal of 25 Nov and the Delhi talks of 30 Nov: the bag waits for its price"},
         copy=["New Delhi · 30 November: talks begin", "Two prices, one bag.",
               "On 25 Nov the US proposed a tax of up to 25%, or 17% with a deal.",
               "What does that do to a shirt?",
               "Follow Rupee Mechanics for foresights on the stories that matter."],
         cite="notes.md F1 (25 Nov proposal up to 25%), F2 (17% with a deal), F7 (talks began 30 Nov in New Delhi)"),
    clip(4, look="customs-slip-over-the-port", slot="explainer", component="BODY 1b", kind="steps", motif="receipt", layout="split-horizontal", medium="document",
         heading="The buyer pays the tax at the port.", openLine="Which rivals pay less? Line them up.",
         pays="slide 5: India against Bangladesh, Cambodia, China and Vietnam, no deal and deal",
         art="a typeset customs slip over a faded duotone photo of the container cranes at Mumbai port",
         artFact="for example, a ₹1,000 shirt: 25% = ₹250, 17% = ₹170, Bangladesh's 18% = ₹180", chartArea=0.5,
         photo=f"studio/carousels/{SLUG}/assets/ship.jpg",
         labels=["US tax on the shirt", "No deal: 25% of the price", "₹250", "With a deal: 17% of the price", "₹170", "Bangladesh: 18% of the price", "₹180"],
         source="photo:assets/ship.jpg (Wikimedia Commons, container ship at Mumbai) + document:customs slip",
         copy=["For example, a ₹1,000 shirt.", "The buyer pays the tax at the port.", "US tax on the shirt",
               "No deal: 25% of the price", "₹250", "With a deal: 17% of the price", "₹170", "Bangladesh: 18% of the price", "₹180",
               "The US buyer asks the maker for a cheaper price, so profit shrinks.", "Which rivals pay less? Line them up."],
         cite="notes.md F1, F2, F4 (rates); Derived: ₹1,000 × 25% = ₹250, × 17% = ₹170, × 18% = ₹180 (illustrative, not a price)"),
    clip(5, look="departure-board-no-deal-vs-deal", slot="wild", component="REHOOK 1", kind="data-art", motif="led-board", layout="split-vertical", medium="texture", wild=True,
         heading="A deal puts India first.", openLine="Which Indian companies feel it?",
         pays="slide 6: four listed exporters, their US sales and their 25-27 Nov moves",
         art="a departure board split hard into No deal | With a deal, five countries a row in split-flap cells; India's row is lit, 4th without a deal and 1st with one",
         artFact="proposed rates: no deal Bangladesh 18, Cambodia 18, China 20, India 25, Vietnam 35; with a deal India 17 leads", chartArea=0.6,
         labels=["No deal", "With a deal", "Bangladesh 18%", "Cambodia 18%", "China 20%", "India 25%", "Vietnam 35%", "India 17%"],
         source="claude:split-flap departure board over the cover's cotton weave",
         copy=["Proposed rates, 25 Nov", "A deal puts India first.", "Which Indian companies feel it?"],
         cite="notes.md F4 (Bangladesh, Cambodia 18%; China up to 20%; Vietnam up to 35%), F1, F2"),
    clip(6, look="four-exporters-cards", slot="proof", component="BODY 2", kind="chart", motif="grid", layout="cards-grid", medium="type",
         heading="Who sells to the US?", openLine="",
         pays="slide 7: 2 Dec, 5 Jan, 25 Jan, and your call on the deal",
         art="four company cards, each with its US share and its 25-27 Nov move computed from prices.json, a Nifty 50 strip beneath", chartArea=0.6,
         artFact="Gokaldas Exports +3.4%, Welspun Living +3.2%, Avanti Feeds +1.9%, Apex Frozen Foods +1.9% vs Nifty 50 -0.8% (25 to 27 Nov)",
         labels=["Gokaldas Exports", "75–80% of sales go to the US", "Welspun Living", "Over 60% of sales go to the US",
                 "Avanti Feeds", "Apex Frozen Foods", "Shrimp exporter", "Nifty 50 fell",
                 "A US tax can cut profit. No source ties the moves to the talks."],
         source="data:prices.json (NSE + Yahoo agree) cards",
         copy=["Share prices, 25 to 27 Nov.", "Who sells to the US?",
               "Gokaldas Exports", "75–80% of sales go to the US", "+3.4%", "Welspun Living", "Over 60% of sales go to the US", "+3.2%",
               "Avanti Feeds", "Shrimp exporter", "+1.9%", "Apex Frozen Foods", "Shrimp exporter", "+1.9%",
               "A US tax can cut profit. No source ties the moves to the talks.", "Nifty 50 fell", "−0.8%"],
         cite="notes.md F9 (Gokaldas US share), F10 (Welspun Living US share), F11 (US seafood about $2.3 billion FY26), F12 (closes 25-27 Nov; no source ties the moves to the talks)"),
    clip(7, look="split-screen-deal-or-not", slot="explainer", component="CLOSING", kind="versus", motif="timeline", layout="split-horizontal", medium="type",
         heading="Talks end 2 December.", openLine="", art="a split screen, Deal by 2 Dec above and No deal below, the dates 2 Dec, 5 Jan, 25 Jan as stops on the line between them",
         artFact="2 Dec talks end; comments due 5 Jan 2027; hearings from 25 Jan 2027", chartArea=0.5,
         cta="Deal by 2 December: yes or no? Say it in the comments.",
         labels=["Deal by 2 Dec", "India pays 17% of the price.", "2 Dec", "talks end", "5 Jan", "comments due", "25 Jan", "hearings begin", "No deal", "India pays 25% of the price."],
         source="type:a dated rail",
         copy=["What decides it", "Talks end 2 December.", "Deal by 2 Dec", "India pays 17% of the price.", "2 Dec", "talks end", "5 Jan", "comments due", "25 Jan", "hearings begin",
               "No deal", "India pays 25% of the price.", "Steel, aluminium, car parts, patented medicines and chips have their own US duties.",
               "Deal by 2 December: yes or no? Say it in the comments."],
         cite="notes.md F3 (comments 5 Jan 2027, hearings from 25 Jan 2027), F7 (talks to 2 Dec), F5 (exclusions)"),
    {"type": "end", "chromeInk": "light", "palette": pal(8), "chromeColors": chrome(8), "look": "made-in-india-label-follow", "slot": "follow",
     "component": "CTA", "kind": "follow", "motif": "type", "layout": "centered-poster", "medium": "type",
     "art": "the cover's Made in India customs label, flat, with a barcode, above the follow line", "artFact": "", "follow": "foresight-editor",
     "line": "Read it before the market does.", "cta": "Follow Rupee Mechanics for such foresights in advance.",
     "source": "claude:flat customs label + follow line", "copy": ["Read it before the market does.", "Follow Rupee Mechanics for such foresights in advance."],
     "clip": {"src": f"studio/carousels/{SLUG}/build/slide-8.png", "frame": 0, "y": 0.5}},
]

caption = (
    "India's goods may pay 25% to enter the US, or 17% if India signs a trade deal. Talks are on in New Delhi from 30 to 2 December.\n\n"
    "It is a proposal, not a deal. On 25 November the US Trade Representative proposed a tariff (a tax on imports) of up to 25% on Indian goods, "
    "17% if India reaches a trade agreement. Bangladesh's proposed rate is 18%, China's up to 20%, Vietnam's up to 35%. "
    "So a deal would put India one point below Bangladesh. Comments on the proposal are due on 5 January 2027 and hearings begin on 25 January.\n\n"
    "For example, on a ₹1,000 shirt the US tax would be ₹250 at 25%, ₹170 at 17% and ₹180 at Bangladesh's 18%. The US buyer pays it, then asks the maker for a cheaper price.\n\n"
    "Gokaldas Exports gets about 75-80% of its sales from the US and Welspun Living more than 60%. The US is also India's biggest seafood buyer, about $2.3 billion in FY26: "
    "Avanti Feeds and Apex Frozen Foods are shrimp exporters. From 25 to 27 November Gokaldas Exports rose 3.4%, Welspun Living 3.2%, Avanti Feeds 1.9% and Apex Frozen Foods 1.9%, "
    "while the Nifty 50 fell 0.8%. No source ties those moves to the talks.\n\n"
    "Steel, aluminium, car parts, patented medicines and chips are outside this tariff.\n\n"
    "Deal by 2 December: yes or no? Say it in the comments. Follow Rupee Mechanics for foresights on the stories that matter.\n\n"
    "Not investment advice.")

doc = {
    "story": SLUG, "title": "India's US tariff: 25% or 17%?", "facts": f"studio/carousels/{SLUG}/notes.md",
    "structure": {"HOOK": 1, "LOCK-IN": 2, "BODY 1": [3, 4], "REHOOK 1": 5, "BODY 2": 6, "CLOSING": 7, "CTA": 7},
    "fonts": {"head": "Instrument Sans", "body": "Satoshi"}, "supersample": 2,
    "acronyms": ["US", "FY26", "NSE"], "lens": "macro", "postDate": "2026-11-30",
    "shape": "versus",
    "shapeWhy": "the story is two duels: deal vs no deal (17% vs 25%) and India vs its garment and seafood rivals (Bangladesh 18%, China 20%, Vietnam 35%); the board, the slip and the split screen each set one rate against another",
    "insight": {"line": "With a deal India's rate would be the lowest of its garment rivals, by one point over Bangladesh; without it, India pays more than Bangladesh, Cambodia and China.", "slide": 2},
    "dinnerNumber": {"text": "Bangladesh 18% of the price. India 25%, or 17% if it signs.", "slide": 2, "cite": "F1, F2, F4"},
    "rupeeMaths": {"text": "For example, a ₹1,000 shirt.", "slide": 4},
    "screenshot": {"slide": 5, "why": "the two-panel departure board shows where India stands with and without a deal; it reads alone, with our wordmark"},
    "ctaKind": "prediction",
    "artShelf": {"bookmark": "20261128-191440-shots-49", "why": ct["artwork"]["why"]},
    "practical": {"companies": ["Gokaldas Exports", "Welspun Living", "Avanti Feeds", "Apex Frozen Foods"],
                  "named": ["Gokaldas Exports", "Welspun Living", "Avanti Feeds", "Apex Frozen Foods"], "effectSlide": 6,
                  "moves": ["Gokaldas Exports +3.4% (25 to 27 Nov)", "Welspun Living +3.2%", "Avanti Feeds +1.9%", "Apex Frozen Foods +1.9%", "Nifty 50 -0.8%"]},
    "slides": slides, "caption": caption, "coverTest": ct,
}
(D / "carousel.json").write_text(json.dumps(doc, indent=1, ensure_ascii=False))
print("ok", len(slides))
