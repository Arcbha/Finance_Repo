from pathlib import Path
D = Path(__file__).resolve().parents[1]
p = D / "build/slides.html"
s = p.read_text()
rep = [
    ("[[0, 0], [.55, 0.06], [1, 0.5]]", "[[0, 0], [.4, 0.14], [1, 0.62]]"),
    ("[[0, .30], [1, 0]]", "[[0, .55], [.6, .22], [1, 0]]"),
    ("el('circle', { cx: 900, cy: 1000, r: 620, fill: 'url(#gl)' }, g);", "el('circle', { cx: 880, cy: 1010, r: 760, fill: 'url(#gl)' }, g);"),
    ("Retail prices rose 6.09% a year in October", "Retail prices rose 6.09% per year in October"),
    ("Food prices rose 8.94% a year; onions, 116%.", "Food prices rose 8.94% per year; onions, 116%."),
    ("5.50% a year on 7 October", "5.50% per year on 7 October"),
    ("rose 4% or more a year in October", "rose 4% or more per year in October"),
    ("Core inflation was 4.5% a year.", "Core inflation was 4.5% per year."),
    ("<span>Q2 GDP growth, nowcast 7.35%</span>", "<span>Q2 GDP nowcast: 7.35% per year.</span>"),
    ('<div class="pill gap32">Save this. Lenders or food makers: who feels it first?</div>', '<div class="pill gap32" style="width:936px">Save this. Lenders or food makers first?</div>'),
]
for a, b in rep:
    if a in s:
        s = s.replace(a, b)
    else:
        print("missing", a[:50])
p.write_text(s)
m = D / "tools/make_json.py"
t = m.read_text()
for a, b in [("6.09% a year in October", "6.09% per year in October"), ("8.94% a year;", "8.94% per year;"), ("5.50% a year on", "5.50% per year on"),
             ("4% or more a year in", "4% or more per year in"), ("4.5% a year.", "4.5% per year."),
             ('"Q2 GDP growth, nowcast 7.35%"', '"Q2 GDP nowcast: 7.35% per year."'),
             ("Save this. Lenders or food makers: who feels it first?", "Save this. Lenders or food makers first?")]:
    t = t.replace(a, b)
m.write_text(t)
n = D / "notes.md"
x = n.read_text()
x = x.replace("a year in October", "per year in October").replace("4.5% a year", "4.5% per year").replace("Lenders or food makers: who feels it first?", "Lenders or food makers first?")
x = x.replace("BODY 3 — evidence:", "REHOOK 2: It is spreading past food.\nBODY 3 — insight:")
n.write_text(x)
