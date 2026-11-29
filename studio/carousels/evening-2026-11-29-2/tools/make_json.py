#!/usr/bin/env python3
"""Write carousel.json for evening-2026-11-29-2 — shape pilot 1 (case-file, studio/SHAPES.md).
Colours come from color.json (nothing typed here). Cover and slide 3 are the poster-artist's."""
import json
from pathlib import Path

D = Path(__file__).resolve().parents[1]
R = D.parents[2]
C = json.loads((D / "color.json").read_text())
SL = C["slides"]
SLUG = "evening-2026-11-29-2"
HEAD = json.loads((D / "carousel-font.json").read_text())["head"] if (D / "carousel-font.json").exists() else "Zodiak"
pal = lambda n: SL[str(n)]["palette"]
chrome = lambda n: (SL[str(n)].get("chromeColors") or
                    ({"wm": SL[str(n)]["soft"], "brand": SL[str(n)]["ink"], "swipe": SL[str(n)].get("accent_text") or SL[str(n)].get("accent_ink")}))


def clip(n, **kw):
    s = {"type": "clip", "src": f"studio/carousels/{SLUG}/build/slide-{n}.png", "frame": 0, "y": 0.5,
         "chromeInk": SL[str(n)]["chromeInk"], "palette": pal(n), "chromeColors": chrome(n)}
    s.update(kw)
    return s


def poster(name):
    p = R / f"studio/posters/{name}/poster.json"
    return json.loads(p.read_text()) if p.exists() else {}


pj = poster(f"{SLUG}-cover")
ct = pj.get("coverTest", {})
s3 = poster(f"{SLUG}-s3")
cover = {"type": "cover", "poster": f"{SLUG}-cover", "look": ct.get("look", "evidence-tag-backroom"), "slot": "signature", "component": "HOOK",
         "kicker": "", "title": pj.get("title", "SEBI wants GMP gone. Why build a market?"), "sub": "",
         "source": "claude:poster-artist cover (loop)", "chromeInk": "light", "chromeColors": chrome(1), "palette": pal(1), "coverTest": ct,
         "clip": {"src": f"studio/posters/{SLUG}-cover/loop.mp4", "from": 0, "to": 4, "y": 0.5}, "hold": 2.5}
slide3 = clip(3, src=f"studio/posters/{SLUG}-s3/poster.png", kind="document", look=s3.get("look", "advisory-stamp-backroom"), slot="signature-follow", component="BODY 1",
              source="claude:poster-artist slide-3 art", art=s3.get("art", "the cover's tag back on SEBI's stamped advisory"), textOn="open-space",
              follow=s3.get("follow", "updates-why"), followCarrier=s3.get("followCarrier", ""), coverEcho=s3.get("coverEcho", {}), artFact=s3.get("artFact", "SEBI's 23 Nov advisory stamped over the GMP figure"),
              heading=s3["copy"][0], openLine=s3["copy"][2],
              pays="slide 2's 'who said ₹2,000 was fair?' → nobody official: SEBI calls the number unofficial, unverified, unregulated",
              copy=s3.get("copy", []), cite="notes.md F3 (SEBI PR 75/2026, 23 Nov)")

slides = [
    cover,
    clip(2, kind="number", look="price-ruler-file", slot="data", component="LOCK-IN", source="data:a price ruler ₹1,700–2,050 to scale",
         heading="An exchange’s shares, quoted off-exchange.", openLine="Who set it? Off-exchange dealers.",
         pays="the cover's 'who sets an IPO's price before it lists?' → for National Stock Exchange of India, off-exchange dealers quoted near ₹2,000",
         art="a price ruler on the case-file sheet, the ₹1,785–2,000 gap shaded, Exhibit A tag", chartArea=0.25,
         artFact="to scale: the ₹2,000 quoted price vs the ₹1,785 IPO price, the ₹215 a share gap shaded",
         labels=["Quoted price, early Sep: about ₹2,000", "IPO price: ₹1,785", "Gap: about ₹215 a share", "Exhibit A"],
         copy=["An exchange’s shares, quoted off-exchange.", "₹2,000", "In September 2026, National Stock Exchange of India was about to list. That was its quoted price, off-exchange.",
               "Quoted price, early Sep: about ₹2,000", "IPO price: ₹1,785", "Gap: about ₹215 a share", "Exhibit A", "Who set it? Off-exchange dealers."],
         cite="notes.md F8 (about ₹2,000 privately, early Sep 2026: Outlook Money + Invest with Mithun), F7 (IPO price ₹1,785; listed 24 Sep 2026)"),
    slide3,
    clip(4, kind="steps", look="trust-chain-file", slot="explainer", component="BODY 1b", source="data:a three-link chain, the last open; SBI Funds Management bars to scale",
         heading="How grey market deals work.", openLine="One-off? Here are five IPOs.",
         pays="slide 3's 'how does such a deal work?' → agree a price, pay privately, hope it settles",
         art="a handshake chain, the last link open in orange; a dotted bar (premium quoted) over a solid bar (listing-day gain), to scale", chartArea=0.45,
         artFact="the last link is open: nothing guarantees the deal; bars to scale: ≈₹2,600 premium quoted vs ₹1,022 listing-day gain on listing day for 26 SBI Funds Management shares",
         labels=["Agree a price", "Pay privately", "Hope it settles", "For example: 26 SBI Funds Management shares", "at the ₹574 IPO price = ₹14,924.", "Premium quoted: ≈₹2,600", "Listing-day gain, 21 Jul: ₹1,022"],
         copy=["How grey market deals work.", "Two people agree a price for IPO shares before listing. If one backs out, the other bears the loss.",
               "Agree a price", "Pay privately", "Hope it settles", "For example: 26 SBI Funds Management shares", "at the ₹574 IPO price = ₹14,924.", "Premium quoted: ≈₹2,600",
               "Listing-day gain, 21 Jul: ₹1,022", "One-off? Here are five IPOs."],
         cite="notes.md F4 (SEBI: no settlement guarantee), F13 (SBI Funds Management: IPO ₹574, lot 26, premium ₹96–105, opened ₹613.30 on 21 Jul 2026; 26 × ₹574 = ₹14,924; 26 × ≈₹100 ≈ ₹2,600; 26 × ₹39.30 = ₹1,022)"),
    clip(5, kind="data-art", look="betting-slip-scoreboard", slot="wild", component="REHOOK 1", wild=True, source="data:a betting slip, premium said vs listing day, five IPOs",
         heading="Premium said vs listing paid.", openLine="So why would SEBI want an exchange for this?",
         pays="slide 4's 'one-off?' → no: five IPOs, three misses circled",
         art="a torn betting slip across the slide: five IPOs, the grey market's call vs the listing-day result, misses circled in orange", chartArea=0.5,
         artFact="the grey market premium just before listing vs the listing-day open for five IPOs; circled where it missed (Bharat Coking Coal, SBI Funds Management, Lenskart Solutions)",
         labels=["IPO", "Premium said", "Listing day", "Bharat Coking Coal", "≈57%", "+96%", "SBI Funds Management", "≈17%", "+7%",
                 "National Stock Exchange of India", "≈2–5%", "+1%", "Jio Platforms", "≈22%", "+21%", "Lenskart Solutions", "≈2%", "−2%",
                 "Circled: the premium missed the listing.", "Exhibit D"],
         copy=["Premium said vs listing paid.", "Grey market premium just before listing, against the first trade on the exchange.",
               "IPO", "Premium said", "Listing day", "Bharat Coking Coal", "≈57%", "+96%", "SBI Funds Management", "≈17%", "+7%",
               "National Stock Exchange of India", "≈2–5%", "+1%", "Jio Platforms", "≈22%", "+21%", "Lenskart Solutions", "≈2%", "−2%",
               "Circled: the premium missed the listing.", "Exhibit D", "So why would SEBI want an exchange for this?"],
         cite="notes.md F12 (Bharat Coking Coal), F13 (SBI Funds Management), F14 (National Stock Exchange of India), F15 (Jio Platforms), F16 (Lenskart Solutions): premium two sources, listing two sources each"),
    clip(6, kind="quote", look="chairman-beside-his-words", slot="proof", component="BODY 2", source="photo:SEBI chairman, duotone, beside his quote",
         photo=f"studio/carousels/{SLUG}/assets/tuhin-kanta-pandey.jpg",
         heading="SEBI’s answer: an exchange.", openLine="What would change for you?",
         pays="slide 5's 'why would SEBI want an exchange for this?' → to bring these trades onto a regulated exchange",
         art="the chairman's photo framed on the case-file sheet beside his words, Exhibit E", chartArea=0,
         artFact="who said it and what: SEBI's chairman, his own words, and the next step (a consultation paper, no date)",
         labels=["“A separate", "exchange, a", "trading exchange,", "for pre-IPO", "shares.”", "Tuhin Kanta Pandey, SEBI chairman",
                 "Next: a consultation paper,", "a draft the public can comment on.", "No date yet.", "Exhibit E"],
         copy=["SEBI’s answer: an exchange.", "On 28 November, SEBI’s chairman said it is working on a separate exchange for companies about to list.",
               "“A separate", "exchange, a", "trading exchange,", "for pre-IPO", "shares.”", "Tuhin Kanta Pandey, SEBI chairman",
               "Next: a consultation paper,", "a draft the public can comment on.", "No date yet.", "Exhibit E", "What would change for you?"],
         cite="notes.md F1 (Pandey, 28 Nov: Investing.com + Marketcalls), F2 (only companies preparing an IPO), F11 (no timeline)"),
    clip(7, kind="versus", look="today-planned-cards", slot="explainer", component="CLOSING",
         source="data:today vs planned cards", heading="Grey market vs an exchange.",
         cta="Would you buy shares before listing on such an exchange? Yes or no, in the comments.",
         art="two cards on the back-alley wall: today (dark, the cover's taped tag) and planned (lit, a door with a blank sign)", chartArea=0.5,
         artFact="what each side is: today private deals with no settlement guarantee and no exchange to complain to; planned an exchange only for firms about to list, more disclosure, operator and date to be decided",
         labels=["Today", "Private deals", "No settlement guarantee", "No exchange to complain to", "Planned", "Only firms about to list", "More disclosure", "Operator, date: to be decided"],
         copy=["Grey market vs an exchange.", "Today: private deals. SEBI’s planned exchange would add rules and disclosure.",
               "Today", "Private deals", "No settlement guarantee", "No exchange to complain to", "Planned", "Only firms about to list", "More disclosure", "Operator, date: to be decided",
               "Would you buy shares before listing on such an exchange? Yes or no, in the comments."],
         cite="notes.md F4 (today: no settlement guarantee, no exchange redressal), F2 (only companies preparing an IPO; more disclosure), F11 (operator and timeline not known)"),
    {"type": "end", "chromeInk": SL["8"]["chromeInk"], "palette": pal(8), "look": "open-door-close", "slot": "follow", "component": "CTA", "follow": "ipo-know-price",
     "line": "New IPO? Know the price before you apply.", "cta": "Follow Rupee Mechanics for every big listing, explained.",
     "art": "the exchange door, open and lit, the evidence tag hanging inside",
     "artFact": "the price tag now hangs inside a lit door: a price set in the open",
     "source": "claude:open door close", "copy": ["New IPO? Know the price before you apply.", "Follow Rupee Mechanics for every big listing, explained.", "Price, in the open"],
     "chromeColors": chrome(8), "clip": {"src": f"studio/carousels/{SLUG}/build/slide-8.png", "frame": 0, "y": 0.5}},
]
for n in (2, 4, 5, 6, 7):
    slides[n - 1].setdefault("art", "")

caption = ("Before an IPO lists, who sets its price? Often private deals in the grey market.\n\n"
           "In September 2026, National Stock Exchange of India was about to list. Off any exchange, its shares were quoted near ₹2,000; the IPO price was ₹1,785.\n\n"
           "On 23 November SEBI asked brokers to stop publishing grey market premiums: such deals carry \"no settlement guarantee or investor protection\".\n\n"
           "How close was the premium? Bharat Coking Coal: about 57% said, +96% on listing day. SBI Funds Management: about 17% said, +7%. "
           "National Stock Exchange of India: 2–5% said, +1%. Jio Platforms: about 22% said, +21%. Lenskart Solutions: about 2% said, −2%.\n\n"
           "On 28 November SEBI's chairman said it is working on a separate exchange for companies about to list. A consultation paper comes first; no date yet.\n\n"
           "Would you buy shares before listing on such an exchange? Yes or no, in the comments. "
           "Follow Rupee Mechanics for every big listing, explained.\n\nNot investment advice.")
data = {"story": SLUG, "title": "SEBI's pre-IPO exchange", "theme": "noir", "facts": f"studio/carousels/{SLUG}/notes.md",
        "structure": {"HOOK": 1, "LOCK-IN": 2, "BODY 1": [3, 4], "REHOOK 1": 5, "BODY 2": 6, "REHOOK 2": 6, "CLOSING": 7, "CTA": 7},
        "fonts": {"head": HEAD, "body": "Satoshi"}, "supersample": 2,
        "acronyms": ["SEBI", "IPO", "IPOs", "GMP", "BSE", "NSE", "SBI"],
        "slides": slides, "caption": caption, "lens": "regulation", "postDate": "2026-11-30", "version": "v2 — the editor's verdict 2026-11-29 (cold reader, plain cover, the IPO list)",
        "shape": "case-file",
        "shapeWhy": "who sets an IPO's price before it lists looks like a mystery: the post follows the clues (a private price, SEBI's advisory, how a deal works, the premium's record, SEBI's plan)",
        "insight": {"line": "Shares about to list already trade, privately and off any exchange, with no guarantee; SEBI wants that trade on a regulated exchange.", "slide": 2},
        "dinnerNumber": {"text": "+96%", "slide": 5, "cite": "F12"},
        "rupeeMaths": {"text": "at the ₹574 IPO price = ₹14,924.", "slide": 4},
        "screenshot": {"slide": 5, "why": "five named IPOs, the grey market premium vs the listing day, misses circled: it stands alone when forwarded"},
        "ctaKind": "comment-pick",
        "music": {"track": "rm-synth-squeeze", "start": 0, "gain_db": -2, "lufs": -16},
        "artShelf": {"bookmark": "none", "why": json.loads((R / f"studio/posters/{SLUG}-cover/poster.json").read_text())["coverTest"].get("lineage", "")},
        "practical": {"companies": ["National Stock Exchange of India", "SBI Funds Management", "Bharat Coking Coal", "Jio Platforms", "Lenskart Solutions"], "note": "a regulation story: the reader's money (the SBI Funds Management rupee maths) is the practical side (editor 2026-11-29)"}}
(D / "carousel.json").write_text(json.dumps(data, indent=1, ensure_ascii=False))
print("ok", len(slides))
