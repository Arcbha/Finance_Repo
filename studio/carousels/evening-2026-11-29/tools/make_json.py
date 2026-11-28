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
                    else {"wm": SL[str(n)]["soft"], "brand": SL[str(n)]["ink"], "swipe": SL[str(n)]["accent"]})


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


pj = poster(f"{SLUG}-cover")
ct = pj.get("coverTest", {})
cover = {"type": "cover", "poster": f"{SLUG}-cover", "look": ct.get("look", pj.get("look", "peacock-bench-cover")),
         "slot": "signature", "component": "HOOK", "kicker": "", "title": pj.get("title", "Gold fell. Kalyan didn't."), "sub": "",
         "source": "claude:poster-artist cover", "chromeInk": "light", "chromeColors": chrome(1), "palette": pal(1), "coverTest": ct}

slide3 = clip(3, look=poster(f"{SLUG}-s3").get("look", "peacock-tray-follow"), slot="signature-follow", component="BODY 1",
              source="claude:poster-artist slide-3 art", art="the poster-artist's slide-3 art, open space behind the text", textOn="open-space",
              follow="foresight-risk",
              followCarrier="the shop floor's beaded brass threshold rail, the accent follow line set into the floor under it",
              coverEcho={"element": "the tarnished-brass temple-jewellery peacock (and its sapphire, and the tiny jeweller)",
                         "cover": "a giant, neck bowed from the top of the frame to the ground, dropping the lit sapphire into the jeweller's raised hand; tail settings all empty",
                         "s3": "small and calm, perched on the end of the jeweller's counter, tail hanging down with two settings lit again, head bent to watch the jeweller set that sapphire into a necklace on a velvet bust",
                         "context": "slide 3 says buyers came back as gold eased: the gold no longer looms, it sits at the counter like a regular while the stone becomes a sale and shoppers walk back in"},
              copy=["What happened", "Buyers came back as gold eased.",
                    "Titan said shoppers returned to stores from 31 October. Kalyan saw strong volume growth in the first 40 days of this quarter.",
                    "Its July–September profit rose 64%, to ₹427 crore.", "Follow Rupee Mechanics", "for foresights on the stories that matter."],
              cite="notes.md rows F5 (Q2 profit +64% to ₹427 crore), F11 (Titan from 31 Oct; Kalyan first 40 days of Q3)")

slides = [
    cover,
    clip(2, look="split-bars-brass", slot="data", component="LOCK-IN", source="data:diverging bars, Kalyan +86% vs gold about -30%",
         copy=["The split", "Gold fell. The stock didn't.", "+86%", "Kalyan Jewellers, in six months.", "Gold is about 30% below its January peak.",
               "Kalyan, six months", "Gold, from January peak", "-30%"],
         cite="notes.md rows F2 (+86% six months), F1 (gold about -30% from January peak)"),
    slide3,
    clip(4, look="three-levers-bench", slot="explainer", component="BODY 1b", source="data:three numbered levers on a brass rail",
         copy=["The mechanism", "Three levers when gold falls.", "Buyers return.", "Titan: shoppers back from 31 October.",
               "Kalyan: strong volumes in Q3's first 40 days.", "Gold loans shrink.", "Repaid in gold, so a lower price cuts the rupees owed.",
               "A duty hike paid.", "Duty rose 6% to 15% in May: a one-time ₹73 crore gain in Q2."],
         cite="notes.md rows F11 (Titan 31 Oct, Kalyan first 40 days), F9 (gold metal loans), F6 (₹73 crore), F7 (duty 6% to 15%)"),
    clip(5, look="touchstone-streak-stacks", slot="wild", component="REHOOK 1", wild=True, source="data:touchstone slab with gold and charge stacks (index)",
         copy=["The twist", "Gold falling is not the risk.", "Making charges are about 7-25% of gold's value. Cheaper gold shrinks them in rupees.",
               "Gold at peak", "Gold now, -30%", "Making charge shrinks with gold", "Gold in stock is marked down too"],
         cite="notes.md rows F10 (making charges about 7-25%), F1 (gold -30%), F13 (Sep-quarter results came before November's slide); stacks are an index illustration (gold 100/70, charge 25% of gold)"),
    clip(6, look="peer-diverging-bars", slot="proof", component="BODY 3", source="data:diverging bars from the 2026 closes",
         copy=["The evidence", "Same gold, different results.", "2026 so far", "Kalyan Jewellers", "+36%", "Titan", "+15%", "Senco Gold", "-6%",
               "Kalyan is also up 32% in the last month."],
         cite="notes.md rows F3 (Kalyan +36%, Titan +15%, Senco -6% in 2026), F4 (Kalyan +32% one month)"),
    clip(7, look="watch-rail-velvet", slot="explainer", component="CLOSING", source="data:watch-list rail", cta="Save this. Cheaper gold or fatter making charges?",
         copy=["What to watch", "Watch three things.", "December-quarter results", "Jan-Feb: inventory, margins, making charges", "Wedding-season volumes",
               "ATM's two more stores", "December quarter", "Gold fell. Kalyan didn't. The December quarter shows how long that lasts.",
               "Save this. Cheaper gold or fatter making charges?"],
         cite="notes.md rows F13 (Dec-quarter results Jan-Feb), F11 (demand), F12 (ATM two more stores in Dec and Mar quarters)"),
    {"type": "end", "chromeInk": "dark", "palette": pal(8), "look": "brass-ring-close", "slot": "follow", "component": "CTA", "follow": "price-no-surprise",
     "line": "Up 20% or down 20%, we explain it.", "cta": "Follow Rupee Mechanics so a big move never catches you off guard.",
     "source": "claude:brass-ring close", "copy": ["Up 20% or down 20%, we explain it.", "Follow Rupee Mechanics so a big move never catches you off guard."],
     "chromeColors": SL["8"]["chromeColors"], "clip": {"src": f"studio/carousels/{SLUG}/build/slide-8.png", "frame": 0, "y": 0.5}},
]

caption = ("Gold fell about 30% from its January peak. Kalyan Jewellers did not: up 86% in six months.\n\n"
           "Three levers: buyers return as gold eases, gold loans are repaid in gold so they shrink in rupees, and May's duty rise (6% to 15%) "
           "left a one-time ₹73 crore gain in Q2 profit (up 64% to ₹427 crore).\n\n"
           "The twist: gold falling is not the risk. Making charges, about 7-25% of gold's value, shrink in rupees as gold gets cheaper, "
           "and the December quarter shows what it did to inventory and margins.\n\n"
           "In 2026 so far: Kalyan +36%, Titan +15%, Senco Gold -6%.\n\n"
           "Which matters more: cheaper gold or fatter making charges? Tell us in the comments. Follow Rupee Mechanics so a big move never catches you off guard.\n\n"
           "Not investment advice.")
data = {"story": SLUG, "title": "Gold fell. Kalyan didn't.", "theme": "peacock-bench", "facts": NOTES,
        "structure": {"HOOK": 1, "LOCK-IN": 2, "BODY 1": [3, 4], "REHOOK 1": 5, "BODY 2": 5, "BODY 3": 6, "CLOSING": 7, "CTA": 7},
        "fonts": {"head": "Familjen Grotesk", "body": "Satoshi"}, "supersample": 2,
        "acronyms": ["ATM", "CTA", "NSE", "Q2", "Q3", "FY27"],
        "slides": slides, "caption": caption, "lens": "stock", "postDate": "2026-11-29",
        "practical": {"companies": ["Kalyan Jewellers", "Titan", "Senco Gold"], "effectSlide": 4,
                      "moves": ["Kalyan Jewellers +86% (6m)", "Kalyan +36% (2026)", "Titan +15% (2026)", "Senco Gold -6% (2026)"]}}
(D / "carousel.json").write_text(json.dumps(data, indent=1, ensure_ascii=False))
print("ok", len(slides))
