from pathlib import Path
p = Path(__file__).resolve().parents[1] / "build/slides.html"
s = p.read_text()
rep = [
    ("margin:-8px 0 12px -6px", "margin:0 0 28px -6px"),
    ("txt(svg, 880, y(6) + 40, '6% ceiling'", "txt(svg, 880, y(6) - 14, '6% ceiling'"),
    ("txt(svg, 880, y(5.54) + 10, 'Sep 5.54%'", "txt(svg, 880, y(5.54) + 24, 'Sep 5.54%'"),
    ("el('rect', { x: 72, y: 1040, width: 900, height: 120,", "el('rect', { x: 72, y: 1030, width: 900, height: 150,"),
    ("y1: 1100, y2: 1100, stroke: k, 'stroke-width': 1", "y1: 1112, y2: 1112, stroke: k, 'stroke-width': 1"),
    ("txt(svg, 100, 1088, 'Follow Rupee Mechanics'", "txt(svg, 100, 1074, 'Follow Rupee Mechanics'"),
    ("txt(svg, 100, 1136, 'for policy", "txt(svg, 100, 1152, 'for policy"),
    ('<div class="pill gap40" style="width:860px">', '<div class="pill" style="width:860px">'),
]
for a, b in rep:
    assert a in s, a
    s = s.replace(a, b)
p.write_text(s)
