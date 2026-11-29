#!/usr/bin/env python3
"""Write carousel.json for midday-2026-11-29-v2 (colours come from color.json; nothing typed here)."""
import json
from pathlib import Path

D = Path(__file__).resolve().parents[1]
R = D.parents[2]
SLUG = "midday-2026-11-29-v2"
C = json.loads((D / "color.json").read_text())
SL = C["slides"]
NOTES = f"studio/carousels/{SLUG}/notes.md"
pal = lambda n: SL[str(n)]["palette"]


def chrome(n):
    s = SL[str(n)]
    if s.get("chromeColors"):
        return s["chromeColors"]
    if s.get("chromeInk") == "light":
        return {"wm": C["type_soft"], "brand": C["type"], "swipe": C["accent"]}
    return {"wm": s["ink"], "brand": s["ink"], "swipe": s["accent"]}


def clip(n, **kw):
    s = {"type": "clip", "src": f"studio/carousels/{SLUG}/build/slide-{n}.png", "frame": 0, "y": 0.5,
         "chromeInk": SL[str(n)]["chromeInk"], "palette": pal(n), "chromeColors": chrome(n)}
    s.update(kw)
    return s


poster = json.loads((R / f"studio/posters/{SLUG}-cover/poster.json").read_text())
ct = poster.get("coverTest", {})
cover = {"type": "cover", "poster": f"{SLUG}-cover", "look": ct.get("look", "bombay-house-boardroom"), "slot": "signature",
         "component": "HOOK", "kicker": "", "title": "Tata Sons may get a price tag", "sub": "",
         "source": "claude:poster-artist Bombay House + caricatures cover", "chromeInk": "light", "chromeColors": {"wm": C["type_soft"], "brand": C["type"], "swipe": C["type"]},
         "palette": pal(1), "coverTest": ct}

slides = [
    cover,
    clip(2, look="sixty-eight-coins", slot="data", component="LOCK-IN", art="a grid of 68 coins on Bombay House stone: the ₹449 Cr paid is one pink coin, the book value is all 68",
         source="data:cost vs book value as 1 coin vs 68 coins", artFact="₹30,705 Cr book ÷ ₹449 Cr cost ≈ 68",
         copy=["What the books say", "Seven Tata firms paid ₹449 crore.", "₹30,705 Cr", "Tata Sons is the unlisted holding company that owns the group. Their 12.1% of it is booked at about 68 times the cost."],
         cite="notes.md rows 8 (12.1%, seven listed Tata companies), 9 (₹449.13 Cr cost, ₹30,705 Cr book, Mar 2025); Derived: 30,705 / 449.13 ≈ 68"),
    clip(3, look="boardroom-baize-vote", slot="signature-follow", component="BODY 1", source="poster-artist: studio/posters/midday-2026-11-29-v2-s3",
         art="the Tata Sons boardroom on 30 Nov: the three men from the cover around the green baize table, drawn in code",
         textOn="open-space", follow="updates-why", followStyle="ink", followCarrier="an orchid-pink line at the foot of the boardroom, its tail in verdigris",
         copy=["What happened", "The board meets.", "Tata Sons' board meets Mon 30 Nov. On the agenda: listing, so its shares trade on the stock exchange.",
               "Tata Trusts asked the High Court to stop it, over Chandrasekaran's reappointment. It refused on 27 Nov.", "Follow Rupee Mechanics", "for the day's biggest market story, in plain English."],
         coverEcho={"element": "the three caricatures (Chandrasekaran, Noel Tata, Venu Srinivasan)", "cover": "outside Bombay House under the blank price tag",
                    "s3": "inside, around the baize table for Monday's meeting", "context": "the board that decides whether the price gets written"},
         cite="notes.md rows 1 (board meets 30 Nov, listing on agenda), 2 (High Court refused the trusts interim relief, 27 Nov), 4 (their case: Chandrasekaran's reappointment), 19-20 (the three men, their roles)"),
    clip(4, look="bombay-house-rbi-stamp", slot="explainer", component="BODY 1b", art="a duotone photo of Bombay House, Tata Sons' head office, under an RBI stamp 'List within 3 years', the four dates on a rail",
         source="photo:assets/bombay-house-hq.jpg (Wikimedia Commons) + data:RBI rail", photo="studio/carousels/midday-2026-11-29-v2/assets/bombay-house-hq.jpg",
         copy=["RBI says: list it.", "RBI treats Tata Sons as a big non-bank lender. Those must list within 3 years.",
               "Sep 2022: RBI named it a top-tier lender.", "Mar 2024: It asked to drop its licence.", "30 Sep 2025: The deadline passed.", "Sep 2026: RBI said no."],
         cite="notes.md rows 10 (RBI rule), 11 (Sep 2022, deadline 30 Sep 2025 missed), 12 (Mar 2024 request, rejected Sep 2026)"),
    clip(5, look="river-of-notes-two-buildings", slot="wild", component="REHOOK 1", wild=True,
         art="on the boardroom baize, a river of pink rupee notes flies from the drawn Tata Consultancy Services tower to a drawn Bombay House; a thin verdigris thread runs back",
         source="claude:drawn buildings + dividend river", artFact="₹28,291 Cr dividends TCS → Tata Sons, FY26",
         copy=["The twist", "The cash flows up to Tata Sons.", "₹28,291 Cr", "Tata Consultancy Services paid Tata Sons this in dividends for FY26. Tata Sons owns 71.74% of it."],
         cite="notes.md rows 16 (71.74% of Tata Consultancy Services), 17 (₹28,291 Cr dividend, FY26)"),
    clip(6, look="share-certificate-blank-tag", slot="proof", component="BODY 2", art="a Tata Chemicals share certificate for 100 shares with this week's +3.6% move on it and a blank '₹ ?' price tag on a string",
         source="claude:drawn share certificate", artFact="2.53% of Tata Sons ≈ ₹6,400 Cr at book, no market price",
         copy=["Your share, in rupees", "100 Tata Chemicals shares.", "₹66,205", "Friday's close was ₹662.05 a share. Tata Chemicals owns 2.53% of Tata Sons: about ₹6,400 crore at book value. A listing would replace that with a market price, up or down."],
         cite="notes.md rows 8 (Tata Chemicals 2.53%), 9 (Tata Sons book ~₹2.54 lakh crore); Prices (Tata Chemicals ₹662.05, 27 Nov, NSE + Yahoo agree); Derived: 100 × 662.05; 2.53% × 2.54 lakh Cr; Prices: Tata Chemicals +3.6% week to 27 Nov, no source ties it to the news"),
    clip(7, look="two-chairmen-duotone", slot="explainer", component="CLOSING",
         art="duotone photos of the two chairmen side by side under the watch rail: N. Chandrasekaran (Tata Sons) with a pink bar, Noel Tata (Tata Trusts) with a verdigris bar",
         source="photo:assets/chandrasekaran-2011.jpg (Wikimedia Commons) + assets/noel-tata-banner.jpg (tatatrusts.org)", photo="studio/carousels/midday-2026-11-29-v2/assets/chandrasekaran-2011.jpg",
         cta="Save this. Which Tata stock do you own?",
         copy=["Two dates to watch.", "Mon 30 Nov: The board meets.", "Jan 2027: The court hears the Trusts’ case.",
               "Tomorrow a board meets on one company. Its decision stays subject to the court's final orders.", "Save this. Which Tata stock do you own?"],
         cite="notes.md rows 1 (board 30 Nov), 2 (court: outcome subject to final orders), 3 (January 2027), 19-20 (the two chairmen)"),
    clip(8, look="blank-tag-bombay-house-lines", slot="follow", component="CTA", type="end", art="the cover's blank '₹ ?' price tag hanging off a line drawing of Bombay House's facade", follow="ipo-know-price",
         line="New IPO? Know the price before you apply.", cta="Follow Rupee Mechanics for every big listing, explained.",
         source="claude:drawn tag + facade lines", copy=["New IPO? Know the price before you apply.", "Follow Rupee Mechanics for every big listing, explained."]),
]
slides[7].pop("src")
slides[7]["clip"] = {"src": f"studio/carousels/{SLUG}/build/slide-8.png", "frame": 0, "y": 0.5}
slides[7].pop("frame"); slides[7].pop("y")

caption = ("Tata Sons may get a market price for the first time. Its board meets on Monday 30 November, with listing on the agenda. It is a split board: chairman N. Chandrasekaran was reappointed on 17 September by a 4–1 vote, and Noel Tata, who chairs Tata Trusts, voted against.\n\n"
           "Seven listed Tata companies paid ₹449 crore for their 12.1% of Tata Sons. Their books now carry it at ₹30,705 crore, about 68 times the cost. "
           "The money runs the other way too: Tata Consultancy Services paid Tata Sons ₹28,291 crore in dividends for FY26.\n\n"
           "RBI wants it listed within 3 years of being classed a large non-bank lender; that deadline passed on 30 September 2025. "
           "The Bombay High Court refused to stop Monday's meeting, and any outcome stays subject to its final orders, with a hearing in January 2027.\n\n"
           "Your share, as an example: 100 Tata Chemicals shares were ₹66,205 at Friday's close. The company's 2.53% of Tata Sons is about ₹6,400 crore at book value, with no market price yet; a listing would give it one. Tata Steel and Tata Motors own 3.06% each. Over the week to Friday's close Tata Chemicals rose 3.6% and Tata Steel fell 7.9%; no source ties those moves to this news.\n\n"
           "Which Tata stock do you own? Tell us in the comments. Follow Rupee Mechanics for every big listing, explained.\n\n"
           "Photos: Bombay House and N. Chandrasekaran, Wikimedia Commons; Noel Tata, Tata Trusts.\n\n"
           "Not investment advice.")
data = {"story": "midday-2026-11-29", "title": "Tata Sons may get a price tag", "theme": "paper", "facts": NOTES,
        "structure": {"HOOK": 1, "LOCK-IN": 2, "BODY 1": [3, 4], "REHOOK 1": 5, "BODY 2": 6, "CLOSING": 7, "CTA": 7},
        "fonts": {"head": "Sentient", "body": "Satoshi"}, "supersample": 2,
        "acronyms": ["RBI", "FY26", "NSE", "CTA"],
        "slides": slides, "caption": caption, "lens": "company", "postDate": "2026-11-29",
        "practical": {"companies": [], "named": ["Tata Sons", "Tata Consultancy Services", "Tata Chemicals"], "effectSlide": 6,
                      "moves": ["Tata Consultancy Services +8.3% (week to 27 Nov)", "Tata Chemicals +3.6%", "Tata Steel -7.9%"]}}
(D / "carousel.json").write_text(json.dumps(data, indent=1, ensure_ascii=False))
print("ok", len(slides))
