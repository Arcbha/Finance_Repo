#!/usr/bin/env python3
"""Writes carousel.json for midday-2026-12-01 (colours only from color.json tokens)."""
import json
from pathlib import Path
D = Path(__file__).resolve().parents[1]
ROOT = D.parents[2]
C = json.loads((D / "color.json").read_text())
P = json.loads((ROOT / "studio/posters/midday-2026-12-01-cover/poster.json").read_text())
SL = "studio/carousels/midday-2026-12-01/build/slide-%d.png"

LIGHT = {"chromeInk": "dark", "chromeColors": {"wm": C["type"], "brand": C["type"], "swipe": C["accent_ink"]}}
DARK = {"chromeInk": "light", "chromeColors": {"wm": C["support"], "brand": C["type_on_dark"], "swipe": C["accent_on_green"]}}


def pal(g, a):
    return {"ground": g, "accent": a}


def clip(n):
    return {"src": SL % n, "frame": 0, "y": 0.5}


slides = [
    {"type": "cover", "poster": "midday-2026-12-01-cover", "title": "India's sales tax jumped 27%. Only 8% was real.", "kicker": "", "sub": "",
     "slot": "signature", "component": "HOOK", "look": "hollow-paper-pig-on-the-cutting-mat", "motif": "object", "layout": "stack-top-left",
     "medium": "editor-art", "kind": "cover", "source": "claude:poster-artist, 3D papercraft rebuilt from the editor's pink papercraft picture",
     **LIGHT, "palette": pal(C["cover"]["ground"][0], C["accent"]), "coverTest": P["coverTest"],
     "clip": {"src": "studio/posters/midday-2026-12-01-cover/loop.mp4", "from": 0, "to": 4}, "hold": 2.5, "swipe": False},
    {"type": "clip", "src": SL % 2, "frame": 0, "y": 0.5, **DARK, "palette": pal(C["slides"]["2"]["palette"]["ground"], C["slides"]["2"]["palette"]["accent"]),
     "look": "riso-numeral-on-paper-fibre", "slot": "data", "component": "LOCK-IN", "kind": "number", "motif": "numeral", "layout": "numeral-bleed", "medium": "shader",
     "heading": "Tax collected hit ₹2.17 lakh crore.", "openLine": "So where did the extra ₹46,000 crore come from?",
     "pays": "slide 3: refunds, imports and a weak year-ago month explain the extra",
     "art": "the extra ₹46,000 crore as one giant riso numeral, pink ink misregistered over green on GPU paper fibre, split by a hard edge into November 2025 and November 2026",
     "artFact": "₹1.70 lakh crore (Nov 2025) to ₹2.17 lakh crore (Nov 2026): ₹46,272 crore more", "chartArea": 0.5,
     "labels": ["1 December · November’s collection", "crore more than a year ago", "November 2025", "₹1.70 lakh crore", "November 2026", "₹2.17 lakh crore"],
     "source": "shader:paper fibre + type", "cite": "notes.md F1 (₹2,16,548 cr), F2 (₹1,70,276 cr)",
     "copy": ["1 December · November’s collection", "Tax collected hit ₹2.17 lakh crore.", "₹46,000", "crore more than a year ago", "November 2025", "₹1.70 lakh crore", "November 2026", "₹2.17 lakh crore", "So where did the extra ₹46,000 crore come from?"]},
    {"type": "clip", "src": SL % 3, "frame": 0, "y": 0.5, **LIGHT, "palette": pal(C["slides"]["3"]["palette"]["ground"], C["slides"]["3"]["palette"]["accent"]),
     "chromeColors": {"wm": C["type"], "brand": C["type"], "swipe": C["counter"]},
     "look": "paper-pig-carries-the-cut-shell", "slot": "signature-follow", "component": "BODY 1", "kind": "character", "motif": "object", "layout": "stack-top-left", "medium": "3d",
     "heading": "The 27% counts all of the tax, before refunds.", "openLine": "Start with the money that went back.",
     "pays": "slide 4: what a refund is, and how much of every ₹100 went back",
     "source": "claude:poster-artist, 3D papercraft (stage3d) on a pale pink field", "textOn": "open-space",
     "art": "the cover's small green paper pig, out of the hollow pink shell, now carrying the cut-away shell on its back: the money handed back",
     "artFact": "nearly half of the extra money went back to businesses as refunds",
     "follow": "own", "followStyle": "cut-line",
     "followCarrier": "a dashed cut line, as on a paper-craft pattern sheet, with the follow words printed along it",
     "labels": ["Where the extra went"], "coverEcho": {"element": "the small solid green paper pig and the hollow pink shell", "cover": "the green pig stands inside the cut-open pink pig on the mat",
      "s3": "the green pig has left the shell and carries the cut-away pink shell on its back: money handed back", "context": "refunds took nearly half of the extra GST collected"},
     "insight": True,
     "cite": "notes.md F1, F2 (gross +₹46,272 cr), F6 (refunds +₹20,669 cr), F4 (weak year-ago base), F5 (imports)",
     "copy": ["Where the extra went", "The 27% counts all of the tax, before refunds.", "Nearly half the extra went back as refunds. Imports and a weak year-ago month did the rest.",
              "Start with the money that went back.", "Follow The Rupee Magazine for the real number."]},
    {"type": "clip", "src": SL % 4, "frame": 0, "y": 0.5, **DARK, "palette": pal(C["slides"]["4"]["palette"]["ground"], C["slides"]["4"]["palette"]["accent"]),
     "look": "two-clay-tanks-refund-drain", "slot": "explainer", "component": "BODY 1b", "kind": "data-art", "motif": "machine", "layout": "split-horizontal", "medium": "3d",
     "heading": "A refund is tax handed back.", "openLine": "And last November was no normal month.",
     "pays": "slide 5: GST was cut on 375 items in Sept 2025, so last November was small",
     "art": "two 3D paper tanks, one per November, a pink layer at the foot of each: the share of every ₹100 handed back (7 then, 18 now), a valve and pool on the right one",
     "artFact": "₹7 of every ₹100 collected at home handed back in Nov 2025, ₹18 in Nov 2026", "chartArea": 0.5,
     "labels": ["Refunds", "Nov 2025, handed back per ₹100", "₹7", "Nov 2026, handed back per ₹100", "₹18"],
     "source": "3d:stage3d tanks", "cite": "notes.md F7 (₹26,813 cr), F3 (₹1,51,850 cr), F4 and derived Nov 2025 (₹8,742 cr of ₹1,24,299 cr)",
     "copy": ["Refunds", "A refund is tax handed back.", "₹18 of every ₹100 collected at home went back as refunds. A year ago, ₹7.", "Nov 2025, handed back per ₹100", "₹7",
              "Nov 2026, handed back per ₹100", "₹18", "And last November was no normal month."]},
    {"type": "clip", "src": SL % 5, "frame": 0, "y": 0.5, **LIGHT, "palette": pal(C["slides"]["5"]["palette"]["ground"], C["slides"]["5"]["palette"]["accent"]),
     "look": "riso-split-pothole-and-border", "slot": "wild", "component": "REHOOK 1", "kind": "versus", "motif": "halftone", "layout": "split-vertical", "medium": "shader", "wild": True,
     "heading": "Last November was a dented month.", "openLine": "So what did the government actually keep?",
     "pays": "slide 6: the part that stayed, +8.2% from home sales",
     "art": "a riso print cut by one hard edge: left a pink halftone panel with −2.3% (home collections a year ago), right a green halftone panel with +40.7% (import tax)",
     "artFact": "Nov 2025 home collections −2.3%; Nov 2026 import tax +40.7%", "chartArea": 0.5,
     "labels": ["The base year", "Home collections, Nov 2025", "−2.3%", "Import tax, Nov 2026", "+40.7%"],
     "source": "shader:riso field + halftone panels", "cite": "notes.md F4 (−2.3%), F13 (GST cut on 375 items), F5 (+40.7%), F16 (record imports)",
     "copy": ["The base year", "Last November was a dented month.", "Home collections, Nov 2025", "−2.3%", "Import tax, Nov 2026", "+40.7%",
              "GST was cut on 375 items in September 2025. Imports did the rest, with record oil and gold.", "So what did the government actually keep?"]},
    {"type": "clip", "src": SL % 6, "frame": 0, "y": 0.5, **DARK, "palette": pal(C["slides"]["6"]["palette"]["ground"], C["slides"]["6"]["palette"]["accent"]),
     "look": "hundred-squares-on-a-green-field", "slot": "proof", "component": "BODY 2", "kind": "chart", "motif": "grid", "layout": "cards-grid", "medium": "chart",
     "heading": "Home sales left ₹1.25 lakh crore.", "openLine": "So why did one carmaker’s numbers look like a festival?",
     "pays": "slide 7: Maruti Suzuki India Limited sent a record number of cars to dealers",
     "art": "a hundred squares, 55 mint that stayed and 45 pink that went back as refunds, under the 8.2% rise",
     "artFact": "of every ₹100 the headline added, ₹45 went back as refunds and ₹55 stayed; net domestic GST +8.2% to ₹1.25 lakh crore", "chartArea": 0.5,
     "labels": ["What stayed", "after refunds, from sales inside India", "Of every ₹100 the headline added:", "₹55 stayed", "₹45 went back as refunds"],
     "source": "chart:hundred squares", "cite": "notes.md F10 (₹1,25,038 cr, +8.2%), rupee maths from F1, F2, F6, F9",
     "copy": ["What stayed", "Home sales left ₹1.25 lakh crore.", "+8.2%", "after refunds, from sales inside India", "Of every ₹100 the headline added:", "₹55 stayed",
              "₹45 went back as refunds", "So why did one carmaker’s numbers look like a festival?"]},
    {"type": "clip", "src": SL % 7, "frame": 0, "y": 0.5, **LIGHT, "palette": pal(C["slides"]["7"]["palette"]["ground"], C["slides"]["7"]["palette"]["accent"]),
     "look": "showroom-duotone-in-a-frame", "slot": "explainer", "component": "CLOSING", "kind": "photo", "motif": "duotone-photo", "layout": "frame-in-frame", "medium": "photo",
     "heading": "GST is paid at the factory gate.", "photo": "studio/carousels/midday-2026-12-01/assets/showroom.jpg",
     "art": "a real Maruti Suzuki showroom front in the post's two-ink duotone with a pink halftone, in a white frame, over the two numbers: cars sent to dealers vs vehicles sold",
     "artFact": "Maruti Suzuki dispatches +25% (record 2,76,120 in Oct) vs all vehicles sold in India −23.8%", "chartArea": 0.5,
     "cta": "Come back in early January: December’s number tests Diwali.",
     "labels": ["Zoom in: one carmaker", "Maruti Suzuki India Limited: cars sent to dealers, Oct", "+25%", "All vehicles sold to buyers in India, Oct", "−23.8%"],
     "source": "photo:assets/showroom.jpg (Wikimedia Commons, Maruti Suzuki showroom, CC BY-SA 4.0)",
     "cite": "notes.md F18 (record 2,76,120 dispatches, +25%), F17 (vehicle retail −23.8%), F19 (Diwali 8 Nov), prices.json (MARUTI +20.8%)",
     "copy": ["Zoom in: one carmaker", "GST is paid at the factory gate.", "Maruti Suzuki India Limited: cars sent to dealers, Oct", "+25%", "All vehicles sold to buyers in India, Oct", "−23.8%",
              "GST passes to buyers, not into profit. Shares of Maruti Suzuki India Limited rose 20.8%, Nifty Auto 10.9%, 30 Oct to 27 Nov.", "Come back in early January: December’s number tests Diwali."]},
    {"type": "end", **LIGHT, "palette": pal(C["slides"]["8"]["palette"]["ground"], C["slides"]["8"]["palette"]["accent"]),
     "look": "press-sheet-crop-marks-and-ink-bars", "slot": "follow", "component": "CTA", "kind": "follow", "motif": "stripes", "layout": "centered-poster", "medium": "shader",
     "art": "a print press sheet: four crop marks and two ink bars (pink, green) on GPU paper, the post's two inks", "artFact": "",
     "follow": "own", "line": "The headline was loud. The number under it was the news.", "cta": "Follow The Rupee Magazine for the number under the number.",
     "source": "claude:press sheet on GPU paper", "copy": ["The headline was loud. The number under it was the news.", "Follow The Rupee Magazine for the number under the number."],
     "clip": clip(8)},
]

caption = (
    "India's goods and services tax (GST) collection jumped 27% in November. Only 8% of that was real growth at home.\n\n"
    "On 1 December the government reported ₹2.17 lakh crore of GST for November, up from ₹1.70 lakh crore a year ago. But refunds more than "
    "doubled to ₹38,865 crore, import tax rose 40.7%, and last November was a weak month: GST was cut on 375 items in September 2025. "
    "What the government kept from sales inside India rose 8.2% to ₹1.25 lakh crore. Of every ₹100 the headline added, about ₹45 went back as refunds.\n\n"
    "GST is paid when a car leaves the factory. In October, Maruti Suzuki India Limited sent a record 2,76,120 vehicles to dealers (+25%) while vehicle "
    "retail across India fell 23.8%. Its shares rose 20.8% from 30 October to 27 November. Diwali fell on 8 November, so December's number, out in early January, is the real test.\n\n"
    "Come back in early January. Follow The Rupee Magazine for the number under the number. Not investment advice.\n\n"
    "Photo: Maruti Suzuki India Limited showroom, Wikimedia Commons (CC BY-SA 4.0)."
)

d = {
    "story": "midday-2026-12-01", "title": "India's sales tax jumped 27%. Only 8% was real.",
    "facts": "studio/carousels/midday-2026-12-01/notes.md",
    "structure": {"HOOK": 1, "LOCK-IN": 2, "BODY 1": [3, 4], "REHOOK 1": 5, "BODY 2": 6, "BODY 3": 7, "CLOSING": 7, "CTA": 7},
    "fonts": {"head": "Bricolage Grotesque", "body": "Satoshi"}, "supersample": 2, "acronyms": ["GST", "NSE", "FADA"],
    "lens": "macro", "postDate": "2026-12-01",
    "shape": "zoom",
    "shapeWhy": "the cover shows the whole number (₹2.17 lakh crore, +27%); each slide zooms into one piece that changes its meaning: the refund drain, last year's dented month, the 8% that stayed, Maruti Suzuki's factory gate",
    "insight": {"line": "The 27% counts money before refunds: nearly half of the extra went back to businesses; imports and a weak year-ago month did most of the rest.", "slide": 3},
    "dinnerNumber": {"text": "₹18 of every ₹100 collected at home went back as refunds. A year ago, ₹7.", "slide": 4, "cite": "F3, F7, F4"},
    "rupeeMaths": {"text": "Of every ₹100 the headline added:", "slide": 6},
    "screenshot": {"slide": 6, "why": "a hundred squares and the 8.2% say the whole correction alone, with our wordmark"},
    "ctaKind": "come-back",
    "artShelf": {"bookmark": "20261128-191440-shots-25", "why": "The share was 40% of the last 10 posts, so this post takes a picture: the pink papercraft speaks the colorist's riso pink and its folded paper reads as a tax piggy bank that looks solid but is hollow."},
    "practical": {"companies": ["Maruti Suzuki India Limited"], "named": ["Maruti Suzuki India Limited"], "effectSlide": 7,
                  "fallback": {"why": "only Maruti Suzuki India Limited is evidenced in the sources; the sector index shows the wider auto move", "impact": "Nifty Auto"},
                  "moves": ["Maruti Suzuki India Limited +20.8% (30 Oct to 27 Nov 2026)", "Nifty Auto +10.9%", "Nifty 50 +11.1%"]},
    "coverTest": P["coverTest"],
    "slides": slides, "caption": caption,
}
(D / "carousel.json").write_text(json.dumps(d, ensure_ascii=False, indent=1))
print("ok", len(slides))
