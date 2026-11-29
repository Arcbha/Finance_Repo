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
         "kicker": "", "title": pj.get("title", "SEBI hid the pre-IPO price. Why build a market?"), "sub": "",
         "source": "claude:poster-artist cover (loop)", "chromeInk": "light", "chromeColors": chrome(1), "palette": pal(1), "coverTest": ct,
         "clip": {"src": f"studio/posters/{SLUG}-cover/loop.mp4", "from": 0, "to": 4, "y": 0.5}, "hold": 2.5}
slide3 = clip(3, kind="document", look=s3.get("look", "advisory-stamp-backroom"), slot="signature-follow", component="BODY 1",
              source="claude:poster-artist slide-3 art", art=s3.get("art", "the cover's tag back on SEBI's stamped advisory"), textOn="open-space",
              follow=s3.get("follow", "updates-why"), coverEcho=s3.get("coverEcho", {}), artFact=s3.get("artFact", "SEBI's 23 Nov advisory stamped over the GMP figure"),
              heading=s3.get("heading", "SEBI asks everyone to stop quoting GMP."), openLine=s3.get("openLine", "So how does that trade even happen?"),
              pays="slide 2's 'who said ₹2,000 was fair?' → nobody official: SEBI calls the number unofficial, unverified, unregulated",
              copy=s3.get("copy", []), cite="notes.md F3 (SEBI PR 75/2026, 23 Nov)")

slides = [
    cover,
    clip(2, kind="number", look="price-ruler-file", slot="data", component="LOCK-IN", source="data:a price ruler ₹1,700–2,050 to scale",
         heading="The exchange's own shares skipped the exchange.", openLine="So who said ₹2,000 was fair?",
         pays="the cover's 'why build a market?' → one already exists: the exchange's own shares traded off any exchange at about ₹2,000",
         art="a price ruler on the lit file, the ₹1,800–2,000 gap highlighted, Exhibit A tag", chartArea=0.25,
         artFact="to scale: ₹2,000 off-exchange vs ₹1,800 first trade vs ₹1,785 IPO price; the ₹200 a share gap highlighted",
         labels=["₹2,000 off-exchange", "₹1,800 first trade", "₹1,785 IPO price", "₹200 a share", "Exhibit A"],
         copy=["The exchange's own shares skipped the exchange.", "₹2,000", "National Stock Exchange of India's price off any exchange, before its IPO.",
               "₹2,000 off-exchange", "₹1,800 first trade", "₹1,785 IPO price", "₹200 a share", "Exhibit A", "So who said ₹2,000 was fair?"],
         cite="notes.md F8 (about ₹2,000 off-exchange, Outlook Money + Invest with Mithun), F7 (IPO ₹1,785, first trade ₹1,800 on BSE)"),
    slide3,
    clip(4, kind="steps", look="trust-chain-file", slot="explainer", component="BODY 1b", source="data:a three-link chain, the third open; ₹ bars to scale",
         heading="A grey market deal runs on trust.", openLine="Now picture it on a real exchange.",
         pays="slide 3's 'how does that trade even happen?' → a dealer, a wait, and no one to call",
         art="a three-link chain, the third link open in orange; two bars of rupees to scale", chartArea=0.45,
         artFact="the third link is open: no settlement guarantee; bars to scale: ₹16,000 off-exchange vs ₹14,280 in the IPO, ₹1,720 more",
         labels=["Pay a dealer", "Wait for shares", "No one to call", "1", "2", "3", "Exhibit C",
                 "For example, 8 shares: ₹16,000 off-exchange, ₹14,280 in the IPO.", "₹16,000 off-exchange", "₹14,280 in the IPO", "₹1,720"],
         copy=["A grey market deal runs on trust.", "No settlement guarantee: no one makes sure the shares and money swap.",
               "Pay a dealer", "Wait for shares", "No one to call", "Exhibit C",
               "For example, 8 shares: ₹16,000 off-exchange, ₹14,280 in the IPO.", "₹16,000 off-exchange", "₹14,280 in the IPO", "₹1,720",
               "Now picture it on a real exchange."],
         cite="notes.md F4 (SEBI: no settlement guarantee, no redressal), F7 + F8 (8 shares × ₹2,000 = ₹16,000; × ₹1,785 = ₹14,280)"),
    clip(5, kind="quote", look="chairman-lit-doorway", slot="wild", component="REHOOK 1", wild=True, source="photo:SEBI chairman in a lit doorway, duotone",
         photo=f"studio/carousels/{SLUG}/assets/tuhin-kanta-pandey.jpg",
         heading="“A trading exchange, for pre-IPO shares.”", openLine="Why now?",
         pays="slide 4's 'picture it on a real exchange' → the chairman says exactly that",
         art="the chairman's photo framed by a lit doorway in the dark back room, Exhibit D", chartArea=0,
         artFact="the man who regulates the market stands in the lit doorway: the off-book trade is being invited inside",
         labels=["Tuhin Kanta Pandey", "SEBI chairman,", "28 November", "Exhibit D"],
         copy=["“A trading exchange, for pre-IPO shares.”", "Only for companies preparing an IPO. First, a consultation paper: a draft the public can comment on.",
               "Tuhin Kanta Pandey", "SEBI chairman,", "28 November", "Exhibit D", "Why now?"],
         cite="notes.md F1 (Pandey 28 Nov, Investing.com + Marketcalls), F2 (only companies preparing an IPO)"),
    clip(6, kind="data-art", look="record-stack-timeline", slot="data", component="BODY 2", source="data:a stack of IPO share certificates + a timeline",
         heading="2025 was India's biggest IPO year.", openLine="But the rulebook is still blank.",
         pays="slide 5's 'why now?' → a record ₹1.95 lakh crore year, and a pilot idea from August 2025",
         art="a tall stack of share certificates (the record year) and a timeline: Aug 2025 pilot idea → 28 Nov exchange → rulebook blank", chartArea=0.5,
         artFact="the record year as a towering certificate stack; the timeline ends on an empty dashed dot: the rulebook isn't written",
         labels=["Exhibit E: a record", "Aug 2025", "pilot idea", "28 Nov", "an exchange", "Rulebook", "blank"],
         copy=["2025 was India's biggest IPO year.", "₹1.95", "lakh crore raised by IPOs, an all-time high.", "SEBI first floated a pilot venue in August 2025.",
               "Exhibit E: a record", "Aug 2025", "pilot idea", "28 Nov", "an exchange", "Rulebook", "blank", "But the rulebook is still blank."],
         cite="notes.md F9 (₹1.95 lakh crore in 2025, Business Today + Deccan Chronicle), F6 (Aug 2025 pilot, Free Press Journal + DT Next), F11"),
    clip(7, kind="versus", look="now-later-cards", slot="explainer", component="CLOSING", source="data:now vs later cards",
         heading="Grey market now. An exchange later?", cta="National Stock Exchange of India, BSE or a new exchange: who should run it? Comment your pick.",
         art="two cards, the dark alley's 'now' and the lit floor's 'later', Exhibit F", chartArea=0.5,
         artFact="what each side gives you: now no guarantee, no complaint desk, no real price-setting; later exchange rules, disclosure, safeguards",
         labels=["Now", "No guarantee", "No one to complain to", "No real price-setting", "Later", "Exchange rules", "Disclosure", "Investor safeguards",
                 "Still unknown: who runs it, and when.", "Exhibit F"],
         copy=["Grey market now. An exchange later?", "SEBI said in June only recognised exchanges may run such trading. It hasn't named one.",
               "Now", "No guarantee", "No one to complain to", "No real price-setting", "Later", "Exchange rules", "Disclosure", "Investor safeguards",
               "Still unknown: who runs it, and when.", "Exhibit F",
               "National Stock Exchange of India, BSE or a new exchange: who should run it? Comment your pick."],
         cite="notes.md F4 (now: no guarantee, no redressal, no price discovery), F2 (safeguards, disclosure), F5 (June: only recognised exchanges), F11 (operator, timeline unknown)"),
    {"type": "end", "chromeInk": SL["8"]["chromeInk"], "palette": pal(8), "look": "open-door-close", "slot": "follow", "component": "CTA", "follow": "ipo-know-price",
     "line": "New IPO? Know the price before you apply.", "cta": "Follow Rupee Mechanics for every big listing, explained.",
     "art": "the exchange door, open and lit, the evidence tag hanging inside",
     "artFact": "the price tag now hangs inside a lit door: a price set in the open",
     "source": "claude:open door close", "copy": ["New IPO? Know the price before you apply.", "Follow Rupee Mechanics for every big listing, explained.", "Price, in the open"],
     "chromeColors": chrome(8), "clip": {"src": f"studio/carousels/{SLUG}/build/slide-8.png", "frame": 0, "y": 0.5}},
]
for n in (2, 4, 5, 6, 7):
    slides[n - 1].setdefault("art", "")

caption = ("Before its IPO, National Stock Exchange of India's shares changed hands off any exchange at about ₹2,000. "
           "The IPO price was ₹1,785. The first trade on listing day: ₹1,800.\n\n"
           "On 23 November SEBI asked everyone to stop publishing grey market premium (GMP) figures: \"unofficial, unverified, and unregulated\". "
           "Five days later its chairman said SEBI is looking at \"a trading exchange, for pre-IPO shares\", only for companies preparing an IPO. "
           "A consultation paper comes first; no timeline yet.\n\n"
           "Why it matters: a grey market deal has no settlement guarantee and no one to complain to. "
           "For example, 8 shares at ₹2,000 cost ₹16,000; the same 8 in the IPO cost ₹14,280.\n\n"
           "National Stock Exchange of India, BSE or a new exchange: who should run it? Comment your pick. "
           "Follow Rupee Mechanics for every big listing, explained.\n\nNot investment advice.")
data = {"story": SLUG, "title": "SEBI's pre-IPO exchange", "theme": "noir", "facts": f"studio/carousels/{SLUG}/notes.md",
        "structure": {"HOOK": 1, "LOCK-IN": 2, "BODY 1": [3, 4], "REHOOK 1": 5, "BODY 2": 6, "REHOOK 2": 6, "CLOSING": 7, "CTA": 7},
        "fonts": {"head": HEAD, "body": "Satoshi"}, "supersample": 2,
        "acronyms": ["SEBI", "IPO", "IPOs", "GMP", "BSE", "NSE"],
        "slides": slides, "caption": caption, "lens": "regulation", "postDate": "2026-11-30",
        "shape": "case-file",
        "shapeWhy": "the exchange that runs India's market had its own shares priced off any exchange: that looks wrong, so the post solves it clue by clue (Exhibits A–F)",
        "insight": {"line": "Pre-IPO shares already trade, in a grey market with no guarantee; SEBI is choosing to bring that trade inside an exchange, not only silence its number.", "slide": 2},
        "dinnerNumber": {"text": "₹2,000", "slide": 2, "cite": "F7, F8"},
        "rupeeMaths": {"text": "For example, 8 shares: ₹16,000 off-exchange, ₹14,280 in the IPO.", "slide": 4},
        "screenshot": {"slide": 2, "why": "the claim, the ₹2,000 vs ₹1,785 ruler and our wordmark stand alone when forwarded"},
        "ctaKind": "comment-pick",
        "practical": {"companies": ["National Stock Exchange of India", "BSE"],
                      "note": "a regulation story: the reader's money is the practical side (rupee maths); SEBI hasn't named an operator, so no P&L effect is claimed"}}
(D / "carousel.json").write_text(json.dumps(data, indent=1, ensure_ascii=False))
print("ok", len(slides))
