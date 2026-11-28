from pathlib import Path
import re
D = Path(__file__).resolve().parents[1]
p = D / "build/slides.html"
s = p.read_text()
rep = [
    # plain English
    ("The print, evening of 28 November", "The print came in hot."),
    ("October retail inflation, up from 5.54% in September. Economists expected 5.93%.",
     "Retail prices rose 6.09% a year in October, from 5.54% in September. Economists expected 5.93%."),
    ("Food prices rose 8.94%; onions, 116%.", "Food prices rose 8.94% a year; onions, 116%."),
    ("It raised the repo rate to 5.50% on 7 October. Next, it said, is a hike or a pause.",
     "It raised its repo rate to 5.50% a year on 7 October. Next, it said, is a hike or a pause."),
    ("Last October, prices barely moved after the GST cut.", "Prices barely moved last October, after the GST cut."),
    ("A hike hits fixed-rate lenders first, like Shriram Finance. Their borrowing resets fast; their loans don't.",
     "JM Financial says fixed-rate lenders like Shriram Finance face squeezed margins: funding costs reset first."),
    ("CPI sub-groups at 4% or more in October, from 14 in September.",
     "CPI sub-groups rose 4% or more a year in October, up from 14 in September."),
    ("Core inflation was 4.5%.", "Core inflation was 4.5% a year."),
    ("Q2 GDP, nowcast 7.35%", "Q2 GDP growth, nowcast 7.35%"),
    # slide 4 labels as sentences
    ("'Oct 2025: flat'", "'Last October: flat.'"),
    ("'Oct 2026: counts in full'", "'This October: counts in full.'"),
    # slide 7: fewer lines
    ('<div class="h fit">Three dates<br>decide it.</div>', '<div class="h fit">Three dates decide.</div>'),
    ('<span>RBI decision<br><i>economists see +25 bps</i></span>', '<span>RBI decision</span>'),
    ("Inflation already broke the ceiling. Friday decides who pays for it.", "Friday decides who pays for it."),
    # follow tab: no dashed rule through the text
    ("  el('line', { x1: 72, x2: 972, y1: 1100, y2: 1100, stroke: k, 'stroke-width': 1, opacity: .35, 'stroke-dasharray': '4 8' }, svg);\n", ""),
    ("y1: 1112, y2: 1112, stroke: k, 'stroke-width': 1, opacity: .35, 'stroke-dasharray': '4 8' }, svg);", "y1: 1112, y2: 1112, stroke: k, 'stroke-width': 0, opacity: 0 }, svg);"),
]
for a, b in rep:
    if a in s:
        s = s.replace(a, b)
    else:
        print("missing:", a[:50])
# depth: vignette + contour hairlines on every slide
s = s.replace("const grain = svg => {", """const depth = (svg, n) => { const c = S(n), d = svg.querySelector('defs') || el('defs', {}, svg);
  const rg = el('radialGradient', { id: 'vg', cx: .5, cy: .42, r: .75 }, d);
  [[0, 0], [.55, 0.06], [1, 0.5]].forEach(([o, a]) => el('stop', { offset: o, 'stop-color': '#000', 'stop-opacity': a }, rg));
  const gl = el('radialGradient', { id: 'gl', cx: .5, cy: .5, r: .5 }, d);
  [[0, .30], [1, 0]].forEach(([o, a]) => el('stop', { offset: o, 'stop-color': c.accent, 'stop-opacity': a }, gl));
  const g = el('g', {}, svg); svg.insertBefore(g, svg.firstChild.nextSibling || null);
  el('circle', { cx: 900, cy: 1000, r: 620, fill: 'url(#gl)' }, g);
  for (let i = 0; i < 9; i++) el('ellipse', { cx: 900, cy: 1000, rx: 160 + i * 90, ry: 110 + i * 70, fill: 'none', stroke: c.soft, 'stroke-width': 1.5, opacity: .16 }, g);
  el('rect', { x: 0, y: 0, width: 1080, height: 1350, fill: 'url(#vg)' }, svg); };
const grain = svg => { const n = +svg.id.slice(1); if (n !== 5 && n !== 8) depth(svg, n);""")
p.write_text(s)
