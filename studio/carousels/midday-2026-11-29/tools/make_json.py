#!/usr/bin/env python3
"""Write carousel.json for midday-2026-11-29 (colours come from color.json; nothing typed here)."""
import json
from pathlib import Path

D = Path(__file__).resolve().parents[1]
R = D.parents[2]
SLUG = "midday-2026-11-29"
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
cover = {"type": "cover", "poster": f"{SLUG}-cover", "look": ct.get("look", "bahi-khata-highlighter"), "slot": "signature",
         "component": "HOOK", "kicker": "", "title": "The Tata empire may get a price tag", "sub": "",
         "source": "claude:poster-artist bahi-khata ledger cover", "chromeInk": "light", "chromeColors": chrome(1),
         "palette": pal(1), "coverTest": ct}

slides = [
    cover,
    clip(2, look="ledger-cost-vs-book-bars", slot="data", component="LOCK-IN", art="a ruled bahi-khata page with a tiny cost bar against a full book-value bar",
         source="data:cost vs book value bars",
         copy=["What the books say", "Seven Tata firms paid ₹449 crore.", "₹30,705 Cr", "Today's book value of their 12.1% of Tata Sons: about 68 times the cost.",
               "Paid ₹449 Cr", "Book value, Mar 2025 ₹30,705 Cr"],
         cite="notes.md rows 8 (12.1%, seven listed Tata companies), 9 (₹449.13 Cr cost, ₹30,705 Cr book, Mar 2025)"),
    clip(3, look="open-ledger-empty-price-box", slot="signature-follow", component="BODY 1", source="poster-artist: studio/posters/midday-2026-11-29-s3",
         art="the cover's ledger lying open for the 30 Nov board meeting, the Market price amount box empty, highlighter hovering, 'subject to final orders' bracket",
         textOn="open-space", follow="updates-why", followStyle="ink", followCarrier="a plain accent line at the foot of the ledger desk, under the loose cord",
         followPointer="the ledger's loose cord curls toward the page header, where Follow sits",
         copy=["What happened", "Board votes tomorrow.", "Tata Sons' board meets Mon 30 Nov, with listing on the agenda.",
               "The High Court refused to stop it on 27 Nov.", "Follow Rupee Mechanics", "for the day's biggest market story, in plain English."],
         coverEcho={"element": "the sealed Tata Sons ledger and its highlighter", "cover": "shut and sealed, price highlighted as a blank '₹ ?'",
                    "s3": "open on the 30 Nov board-meeting page, the amount box empty, pen hovering", "context": "the price is about to be written, not written"},
         cite="notes.md rows 1 (board meets 30 Nov, listing on agenda), 2 (High Court refused interim relief, 27 Nov)"),
    clip(4, look="rbi-window-rail", slot="explainer", component="BODY 1b", art="ruled ledger page with the four RBI dates on a rail and the 3-year window as a highlighted band",
         source="data:RBI rail and 3-year window",
         copy=["Why a listing, and why now", "RBI says: list it.", "RBI treats Tata Sons as a big non-bank lender. Those must list within 3 years.",
               "Sep 2022 Put in RBI's top tier", "Mar 2024 Asked to give up its licence", "30 Sep 2025 Listing deadline missed", "Sep 2026 RBI said no to the request",
               "The 3-year window to list"],
         cite="notes.md rows 10 (RBI rule), 11 (Sep 2022, deadline 30 Sep 2025 missed), 12 (Mar 2024 request, rejected Sep 2026), 14 (₹1 lakh crore test)"),
    clip(5, look="stitched-cloth-two-way-money", slot="wild", component="REHOOK 1", wild=True, art="stitched bahi-khata cloth with two arrows between the two ledgers",
         source="data:two-way money flow, stitched cloth",
         copy=["The twist", "The money runs both ways.", "₹28,291 Cr", "Tata Consultancy Services paid Tata Sons this in dividends for FY26. Tata Sons owns 71.74% of it.",
               "Tata Consultancy Services", "Tata Sons", "dividends, FY26", "a say in the group"],
         cite="notes.md rows 16 (71.74% of Tata Consultancy Services), 17 (₹28,291 Cr dividend, FY26)"),
    clip(6, look="book-vs-empty-market-bar", slot="proof", component="BODY 2", art="a filled book-value bar above a dashed empty market-price bar",
         source="data:book value vs missing market price",
         copy=["Your share, in rupees", "100 Tata Chemicals shares.", "₹66,205", "Friday's close was ₹662.05 a share. Tata Chemicals owns 2.53% of Tata Sons: about ₹6,400 crore at book value.",
               "2.53% of Tata Sons, at book value ₹6,400 Cr", "At a market price ₹ ?"],
         cite="notes.md rows 8 (Tata Chemicals 2.53%), 9 (Tata Sons book ~₹2.54 lakh crore); Prices (Tata Chemicals ₹662.05, 27 Nov, NSE + Yahoo agree); Derived: 100 × 662.05; 2.53% × 2.54 lakh Cr"),
    clip(7, look="ledger-watch-rail", slot="explainer", component="CLOSING", art="ruled ledger page with a three-step watch rail", source="data:watch rail",
         cta="Save this. Which Tata stock do you own?",
         copy=["What to watch", "Three things decide it.", "Mon 30 Nov Tata Sons board meets", "Then A possible shareholder vote", "Jan 2027 High Court's final orders",
               "Tomorrow a board votes on one company. The bill, or the bonus, lands in the ones you own.", "Save this. Which Tata stock do you own?"],
         cite="notes.md rows 1 (board 30 Nov), 2 (court: outcome subject to final orders), 3 (January 2027)"),
    clip(8, look="ledger-glow-close", slot="follow", component="CTA", type="end", art="ruled ledger lines under a soft lemon glow", follow="ipo-know-price",
         line="New IPO? Know the price before you apply.", cta="Follow Rupee Mechanics for every big listing, explained.",
         source="claude:ledger glow close", copy=["New IPO? Know the price before you apply.", "Follow Rupee Mechanics for every big listing, explained."]),
]
slides[7].pop("src")
slides[7]["clip"] = {"src": f"studio/carousels/{SLUG}/build/slide-8.png", "frame": 0, "y": 0.5}
slides[7].pop("frame"); slides[7].pop("y")

caption = ("Tata Sons may get a market price for the first time. Its board meets on Monday 30 November, with listing on the agenda.\n\n"
           "Seven listed Tata companies paid ₹449 crore for their 12.1% of Tata Sons. Their books now carry it at ₹30,705 crore, about 68 times the cost. "
           "The money runs the other way too: Tata Consultancy Services paid Tata Sons ₹28,291 crore in dividends for FY26.\n\n"
           "RBI wants it listed within 3 years of being classed a large non-bank lender; that deadline passed on 30 September 2025. "
           "The Bombay High Court refused to stop Monday's meeting, and any outcome stays subject to its final orders, with a hearing in January 2027.\n\n"
           "Your share, as an example: 100 Tata Chemicals shares were ₹66,205 at Friday's close. The company's 2.53% of Tata Sons is about ₹6,400 crore at book value, with no market price yet.\n\n"
           "Which Tata stock do you own? Tell us in the comments. Follow Rupee Mechanics for every big listing, explained.\n\n"
           "Not investment advice.")
data = {"story": SLUG, "title": "The Tata empire may get a price tag", "theme": "paper", "facts": NOTES,
        "structure": {"HOOK": 1, "LOCK-IN": 2, "BODY 1": [3, 4], "REHOOK 1": 5, "BODY 2": 6, "CLOSING": 7, "CTA": 7},
        "fonts": {"head": "Sentient", "body": "Satoshi"}, "supersample": 2,
        "acronyms": ["RBI", "FY26", "NSE", "CTA"],
        "shape": "zoom", "shapeWhy": "the story is a tree of who owns whom: start at tomorrow's board meeting, zoom out to the ownership, then down to one share",
        "slides": slides, "caption": caption, "lens": "company", "postDate": "2026-11-29",
        "practical": {"companies": ["Tata Sons", "Tata Consultancy Services", "Tata Chemicals", "Tata Steel", "Tata Motors"], "effectSlide": 6,
                      "moves": ["Tata Consultancy Services +8.3% (week to 27 Nov)", "Tata Chemicals +3.6%", "Tata Steel -7.9%"]}}
(D / "carousel.json").write_text(json.dumps(data, indent=1, ensure_ascii=False))
print("ok", len(slides))
