#!/usr/bin/env python3
"""Write carousel.json for evening-2026-11-29 (colours come from color.json; nothing typed here).
Cover and slide 3 are the poster-artist's (studio/posters/evening-2026-11-29-cover / -s3); tolerated absent until they exist."""
import json
from pathlib import Path

D = Path(__file__).resolve().parents[1]
R = D.parents[2]
C = json.loads((D / "color.json").read_text())
SL = C["slides"]
SLUG = "evening-2026-11-29"
NOTES = f"studio/carousels/{SLUG}/notes.md"
pal = lambda n: SL[str(n)]["palette"]
chrome = lambda n: ({"wm": C["type_soft"], "brand": C["type"], "swipe": C["accent"]} if SL[str(n)].get("chromeInk") == "light"
                    else {"wm": SL[str(n)]["soft"], "brand": SL[str(n)]["ink"], "swipe": SL[str(n)].get("accent_ink") or SL[str(n)]["accent"]})


def clip(n, **kw):
    s = {"type": "clip", "src": f"studio/carousels/{SLUG}/build/slide-{n}.png", "frame": 0, "y": 0.5,
         "chromeInk": SL[str(n)]["chromeInk"], "palette": pal(n)}
    s.update(kw)
    if "chromeColors" not in kw:
        s["chromeColors"] = chrome(n)
    return s


def poster(name):
    p = R / f"studio/posters/{name}/poster.json"
    return json.loads(p.read_text()) if p.exists() else {}


pj = poster(f"{SLUG}-v4-cover")
ct = pj.get("coverTest", {})
s3 = poster(f"{SLUG}-v4-s3")
cover = {"type": "cover", "poster": f"{SLUG}-v4-cover", "look": ct.get("look", pj.get("look", "two-lakh-bundles-cover")),
         "slot": "signature", "component": "HOOK", "kicker": "", "title": pj.get("title", "Same ₹1 lakh: gold shrank, Kalyan Jewellers nearly doubled."), "sub": "",
         "source": "claude:poster-artist cover (loop)", "chromeInk": SL["1"]["chromeInk"], "chromeColors": chrome(1), "palette": pal(1), "coverTest": ct,
         "clip": {"src": f"studio/posters/{SLUG}-v4-cover/loop.mp4", "from": 0, "to": 4, "y": 0.5}, "hold": 2.5}
s3c = s3.get("copy", ["Kalyan Jewellers borrows gold and repays in gold.", "", "Cheaper debt is one part. What about sales?", "Follow Rupee Mechanics"])
slide3 = clip(3, src=f"studio/posters/{SLUG}-v4-s3/poster.png", kind="character", look=s3.get("look", "borrowed-gold-scale"), slot="signature-follow", component="BODY 1",
              source="claude:poster-artist slide-3 art", art=s3.get("art", "the cover's diamond-eyed feather, cut into a quill, writing the cheaper repayment on a gold-loan slip"), textOn="open-space",
              follow=s3.get("follow", "foresight-risk"), followCarrier=s3.get("followCarrier", "inlaid into the bank counter's velvet front under its brass rail, set as the counter's own lettering beside a thin brass inlay line"), coverEcho=s3.get("coverEcho", {}),
              artFact=s3.get("artFact", "a gold metal loan: the same grams owed, fewer rupees to repay when gold is cheaper"),
              heading=s3c[0], openLine=s3c[2] if len(s3c) > 2 else "", pays="slide 2's 'a gold seller, up while gold fell?' → its debt is in gold: cheaper gold, smaller debt",
              copy=s3c, cite="notes.md F9 (gold metal loans, two sources)")
slides = [
    cover,
    clip(2, kind="versus", look="two-bundles-tray", slot="data", component="LOCK-IN", source="data:two ₹ note bundles to scale on the tray",
         heading="₹1 lakh each, six months apart.", openLine="A gold seller, up while gold fell?",
         pays="the cover's claim → the two ₹1 lakh results, to scale, with dates",
         art="the reader's two ₹1 lakh bundles on the jeweller's tray, stacked to scale (0.79 vs 1.86, same scale), a dashed ₹1 lakh line", chartArea=0.5,
         artFact="to scale: ₹1 lakh in gold → about ₹80,000 (about −20%); ₹1 lakh in Kalyan Jewellers shares → ₹1.86 lakh (+86%), 27 May → 27 Nov 2026",
         labels=["Gold, about −20%", "about ₹80,000", "Kalyan Jewellers shares", "₹1.86 lakh, +86%", "₹1 lakh on 27 May", "For example only,", "before tax and fees."],
         copy=["₹1 lakh each, six months apart.", "On 27 May, ₹1 lakh each went into gold and Kalyan Jewellers. Here they are on 27 November.",
               "Gold, about −20%", "about ₹80,000", "Kalyan Jewellers shares", "₹1.86 lakh, +86%", "₹1 lakh on 27 May", "For example only,", "before tax and fees.",
               "A gold seller, up while gold fell?"],
         cite="notes.md F2 (Kalyan Jewellers +86%, 27 May–27 Nov: Mint + Yahoo), F14 and F15 (gold on MCX ₹1,57,859 → ₹1,25,350/₹1,26,000: about −20%, computed; ₹1 lakh maths computed from these)"),
    slide3,
    clip(4, kind="document", look="results-sheet-stamp", slot="explainer", component="BODY 1b", source="proof:the July–September results typeset as a sheet",
         heading="Kalyan Jewellers’ July–September, line by line.", openLine="But July–September ended before November’s gold slide.",
         pays="slide 3's 'what about sales?' → more shoppers, more profit, one one-time slice",
         art="the results typeset on an engraved brass sheet, the ₹73 crore line stamped 'once'", chartArea=0.3,
         artFact="the quarter's revenue (₹10,322 crore, up 31%) and profit (₹427 crore, up 64%); the ₹73 crore land sale stamped 'once'",
         labels=["Revenue", "₹10,322 crore, up 31%", "Profit", "₹427 crore, up 64%", "Land sale", "₹73 crore", "once",
                 "October–December, first 40 days:", "“strong volume growth”, Kalyan Jewellers said."],
         copy=["Kalyan Jewellers’ July–September, line by line.", "Reported in November: more shoppers and more profit. One slice came only once, from selling land.",
               "Revenue", "₹10,322 crore, up 31%", "Profit", "₹427 crore, up 64%", "Land sale", "₹73 crore", "once",
               "October–December, first 40 days:", "“strong volume growth”, Kalyan Jewellers said.", "But July–September ended before November’s gold slide."],
         cite="notes.md F5 (Q2: revenue ₹10,322 crore +31%, profit ₹427 crore +64%), F6 (₹73 crore one-time land gain), F11 (first 40 days of Q3), F13"),
    clip(5, kind="data-art", look="fee-coin-shrinks", slot="wild", component="REHOOK 1", wild=True, source="data:gold bars and fee coins, each pair to scale",
         heading="Cheaper gold, smaller fee.", openLine="Is every jeweller winning, then?",
         pays="slide 4's 'that quarter ended before November's slide' → what the slide does to the fee",
         art="under velvet folds, two gold bars (₹1.58 lakh, ₹1.25 lakh) and two fee coins (₹15,800, ₹12,500), each pair sized to the figures", chartArea=0.5,
         artFact="for 10 grams at a 10% making charge: gold ₹1.58 lakh → fee ₹15,800 on 27 May; gold ₹1.25 lakh → fee ₹12,500 on 27 Nov; bars and coins to scale",
         labels=["For example: 10 grams, 10% making charge.", "Charges run up to 25% of gold’s value.", "27 May", "Gold: ₹1.58 lakh", "Fee: ₹15,800", "27 November", "Gold: ₹1.25 lakh", "Fee: ₹12,500"],
         copy=["Cheaper gold, smaller fee.", "The making charge is the jeweller’s fee for the work: a share of gold’s price, so it falls with gold.",
               "For example: 10 grams, 10% making charge.", "Charges run up to 25% of gold’s value.", "27 May", "Gold: ₹1.58 lakh", "Fee: ₹15,800",
               "27 November", "Gold: ₹1.25 lakh", "Fee: ₹12,500", "Is every jeweller winning, then?"],
         cite="notes.md F10 (making charges up to 25%), F14 and F15 (gold 27 May / 27 Nov; the 10% example computed: ₹15,786 ≈ ₹15,800, ₹12,535 ≈ ₹12,500)"),
    clip(6, kind="chart", look="peers-from-one-baseline", slot="proof", component="BODY 3", source="data:three jewellery chains from one baseline, 2026",
         heading="Same gold, different results.", openLine="The next real test has a date.",
         pays="slide 5's 'is every jeweller winning?' → no: Senco Gold fell",
         art="three bars from one gold baseline on the brass sheet, with the reader's ₹1 lakh in each", chartArea=0.5,
         artFact="1 Jan → 27 Nov 2026: Kalyan Jewellers +36% (₹1 lakh → ₹1.36 lakh), Titan +15% (₹1.15 lakh), Senco Gold −6% (₹0.94 lakh), bars to scale",
         labels=["Kalyan Jewellers", "+36%", "₹1 lakh → ₹1.36 lakh", "Titan, Tanishq’s owner", "+15%", "₹1 lakh → ₹1.15 lakh", "Senco Gold", "−6%", "₹1 lakh → ₹0.94 lakh"],
         copy=["Same gold, different results.", "Three listed jewellery chains, 1 January to 27 November 2026. The same gold market, three different share moves.",
               "Kalyan Jewellers", "+36%", "₹1 lakh → ₹1.36 lakh", "Titan, Tanishq’s owner", "+15%", "₹1 lakh → ₹1.15 lakh", "Senco Gold", "−6%", "₹1 lakh → ₹0.94 lakh",
               "The next real test has a date."],
         cite="notes.md F3 (2026 so far: Kalyan Jewellers +36%, Titan +15%, Senco Gold −6%: Mint + Yahoo), F17 (Titan owns Tanishq)"),
    clip(7, kind="photo", look="chairman-in-showroom", slot="explainer", component="CLOSING", source="photo:the chairman in his showroom, duotone",
         photo=f"studio/carousels/{SLUG}/assets/kalyanaraman-family-bt-up.png",
         heading="The next test: January–February.", cta="Send this to the friend who bought gold in May.",
         art="the chairman seated in his showroom, duotone, in a brass frame on the velvet folds", chartArea=0,
         artFact="who answers next: Kalyan Jewellers' chairman, whose October–December results come out in January–February",
         labels=["T. S. Kalyanaraman,", "chairman and managing", "director, Kalyan Jewellers"],
         copy=["The next test: January–February.", "Kalyan Jewellers’ October–December results, due January–February, are the first to count November’s gold slide.",
               "T. S. Kalyanaraman,", "chairman and managing", "director, Kalyan Jewellers", "Send this to the friend who bought gold in May."],
         cite="notes.md F13 (Dec-quarter results Jan–Feb), photo: Business Today 2020 (notes.md § Photo v2)"),
    {"type": "end", "chromeInk": "dark", "palette": pal(8), "look": "brass-ring-close", "slot": "follow", "component": "CTA", "follow": "price-no-surprise",
     "line": "Gold up or down, we explain your money.", "cta": "Follow Rupee Mechanics so every big move makes sense.",
     "art": "an open velvet ring box on the brass tray, a sapphire ring lit inside it", "artFact": "the jeweller's tray, closed on a lit ring: the story's world, at rest",
     "source": "claude:brass-ring close", "copy": ["Gold up or down, we explain your money.", "Follow Rupee Mechanics so every big move makes sense."],
     "chromeColors": SL["8"]["chromeColors"], "clip": {"src": f"studio/carousels/{SLUG}/build/slide-8.png", "frame": 0, "y": 0.5}},
]
caption = ("A gold jeweller’s shares beat gold itself. ₹1 lakh put into Kalyan Jewellers shares on 27 May became about ₹1.86 lakh by 27 November (+86%). "
           "The same ₹1 lakh put into gold fell to about ₹80,000 (about −20%). For example only, before tax and fees.\n\n"
           "Why a gold seller rose while gold fell: Kalyan Jewellers borrows gold and repays in gold, so cheaper gold means fewer rupees to repay. "
           "Its July–September quarter: revenue ₹10,322 crore (up 31%), profit ₹427 crore (up 64%), including a one-time ₹73 crore gain from selling land.\n\n"
           "The catch: the making charge is a share of gold's price, so it shrinks when gold falls. 10 grams at a 10% charge: ₹15,800 in May, ₹12,500 in November.\n\n"
           "In 2026 so far: Kalyan Jewellers +36%, Titan (Tanishq's owner) +15%, Senco Gold −6%. The October–December results, due January–February, are the next test.\n\n"
           "Send this to the friend who bought gold in May. Follow Rupee Mechanics so every big move makes sense.\n\nGold prices are MCX futures: the 27 May June contract close (₹1,57,859 per 10 g) against the 27 November level (₹1,25,350–1,26,000), so the gold move is approximate.\n\nNot investment advice.")
data = {"story": SLUG, "title": "A gold jeweller’s shares beat gold itself", "theme": "noir", "facts": NOTES,
        "structure": {"HOOK": 1, "LOCK-IN": 2, "BODY 1": [3, 4], "REHOOK 1": 5, "BODY 2": 5, "REHOOK 2": 6, "BODY 3": 6, "CLOSING": 7, "CTA": 7},
        "fonts": {"head": "General Sans", "body": "Satoshi"}, "supersample": 2,
        "acronyms": ["ATM", "CTA", "NSE", "MCX", "Q2", "Q3", "FY27"],
        "slides": slides, "caption": caption, "lens": "stock", "postDate": "2026-11-30",
        "version": "v4 — the morning-window palette (Coolors seeds) and the feather world the editor approved (2026-11-29: 'This visual direction works'); the cover as one plain sentence + the numbers (COVER-PLAYBOOK §1c); General Sans (Bodoni Moda broke)",
        "shape": "your-money",
        "shapeWhy": "gold is a wallet story: one reader's ₹1 lakh, in gold or in the jeweller on the same day, explains the split better than any chart",
        "insight": {"line": "Kalyan Jewellers borrows gold and repays in gold: cheaper gold means fewer rupees to repay.", "slide": 3},
        "dinnerNumber": {"text": "₹1.86 lakh, +86%", "slide": 2, "cite": "F2, F18"},
        "rupeeMaths": {"text": "about ₹80,000", "slide": 2},
        "screenshot": {"slide": 2, "why": "both ₹1 lakh results with dates, the company named, our wordmark: stands alone on WhatsApp"},
        "ctaKind": "send-to",
        "artShelf": {"bookmark": "none", "why": "v2 of a published post: the post's own world (temple-jewellery brass bench) continues; the editor: own art is fine when appealing and in context"},
        "practical": {"companies": ["Kalyan Jewellers", "Titan", "Senco Gold"], "effectSlide": 4,
                      "moves": ["Kalyan Jewellers +86% (6m)", "Kalyan Jewellers +36% (2026)", "Titan +15% (2026)", "Senco Gold −6% (2026)"]}}
(D / "carousel.json").write_text(json.dumps(data, indent=1, ensure_ascii=False))
print("ok", len(slides))
