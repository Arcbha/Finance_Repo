from pathlib import Path
import re
D = Path(__file__).resolve().parents[1]
# 1) slide 3 depth
p = D / "build/slides.html"
s = p.read_text()
s = s.replace("  txt(svg, 100, 1152, 'for policy moves, explained in rupees.', k, 28, 'start', 600);\n",
              "  txt(svg, 100, 1152, 'for policy moves, explained in rupees.', k, 28, 'start', 600);\n  depth(svg, 3);\n")
p.write_text(s)
# 2) make_json: copy, chrome colours, cover source
m = D / "tools/make_json.py"
t = m.read_text()
rep = [
    ('"title": "Inflation just broke the RBI\'s 6% ceiling", "sub": "",\n         "palette": pal(1), "coverTest": ct}',
     '"title": "Inflation just broke the RBI\'s 6% ceiling", "sub": "", "source": "claude:poster-artist thermal-camera cartoon cover",\n         "chromeInk": "light", "chromeColors": {"wm": C["type_soft"], "brand": C["type"], "swipe": C["accent"]},\n         "palette": pal(1), "coverTest": ct}'),
    ('"The print, evening of 28 November"', '"The print came in hot."'),
    ('"October retail inflation, up from 5.54% in September. Economists expected 5.93%."', '"Retail prices rose 6.09% a year in October, from 5.54% in September. Economists expected 5.93%."'),
    ('"Food prices rose 8.94%; onions, 116%."', '"Food prices rose 8.94% a year; onions, 116%."'),
    ('"It raised the repo rate to 5.50% on 7 October. Next, it said, is a hike or a pause."', '"It raised its repo rate to 5.50% a year on 7 October. Next, it said, is a hike or a pause."'),
    ('"Oct 2025: flat", "Oct 2026: counts in full", "Last October, prices barely moved after the GST cut."', '"Last October: flat.", "This October: counts in full.", "Prices barely moved last October, after the GST cut."'),
    ('"A hike hits fixed-rate lenders first, like Shriram Finance. Their borrowing resets fast; their loans don\'t."', '"JM Financial says fixed-rate lenders like Shriram Finance face squeezed margins: funding costs reset first."'),
    ('"CPI sub-groups at 4% or more in October, from 14 in September."', '"CPI sub-groups rose 4% or more a year in October, up from 14 in September."'),
    ('"Core inflation was 4.5%."', '"Core inflation was 4.5% a year."'),
    ('"Three dates decide it."', '"Three dates decide."'),
    ('"Q2 GDP, nowcast 7.35%", "Fri 4 Dec", "RBI decision", "economists see +25 bps", "Mon 14 Dec", "November CPI",\n               "Inflation already broke the ceiling. Friday decides who pays for it."',
     '"Q2 GDP growth, nowcast 7.35%", "Fri 4 Dec", "RBI decision", "Mon 14 Dec", "November CPI",\n               "Friday decides who pays for it."'),
]
for a, b in rep:
    assert a in t, a[:60]
    t = t.replace(a, b)
# slide 5 chrome colours
t = t.replace('clip(5, look="heat-vent-inversion",', 'clip(5, chromeColors={"wm": SL["5"]["ink"], "brand": SL["5"]["ink"], "swipe": SL["5"]["ink"]}, look="heat-vent-inversion",')
t = t.replace('"effectSlide": 4', '"effectSlide": 4')
m.write_text(t)
# 3) notes ## Structure in the gate's form
n = D / "notes.md"
x = n.read_text()
i = x.index("## Structure")
j = x.index("## Practical")
new = """## Structure
HOOK: Inflation just broke the RBI's 6% ceiling
4S: subject ✓ · stakes ✓ · simple ✓ · superclear ✓
LOCK-IN (proof): Retail prices rose 6.09% a year in October, from 5.54% in September. Economists expected 5.93%.
BODY 1 — insight: the RBI already warned it would hike or pause, and a flat base made the print louder: prices barely moved last October, after the GST cut. (slides 3-4)
REHOOK 1: The stocks it should hurt went up.
BODY 2 — insight: since 12 November food and bank stocks rose while one fixed-rate lender fell; JM Financial says fixed-rate lenders like Shriram Finance face squeezed margins as funding costs reset first. (slides 4-5)
BODY 3 — evidence: 19 of 43 CPI sub-groups rose 4% or more a year in October, up from 14; core inflation was 4.5% a year. (slide 6)
CLOSING: Friday decides who pays for it.
CTA: Save this. Lenders or food makers: who feels it first?

"""
n.write_text(x[:i] + new + x[j:])
