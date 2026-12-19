from pathlib import Path
T = Path(__file__).resolve().parent
H = T.parent / "build/slides.html"
s = H.read_text()
a = "background:linear-gradient(180deg,var(--g0) 0%,var(--g1) 55%,var(--shapeA) 100%)"
assert a in s
s = s.replace(a, "background:linear-gradient(180deg,var(--g0) 0%,var(--g1) 100%)")
H.write_text(s)

M = T / "make_json.py"
m = M.read_text()
R = [
    ('labels=["One point apart"]', 'labels=["One point apart: 17% and 18%"]'),
    ('"Who set these prices, and why now?", "One point apart"]', '"Who set these prices, and why now?", "One point apart: 17% and 18%"]'),
    ('labels=["Share prices, 25 to 27 Nov", "Gokaldas Exports"', 'labels=["Gokaldas Exports"'),
    ('"Nifty 50 fell",\n                 "A US tax can cut profit. No source ties the moves to the talks.",\n                 "+3.4%", "+3.2%", "+1.9%", "−0.8%"],',
     '"Nifty 50 fell",\n                 "A US tax can cut profit. No source ties the moves to the talks."],'),
]
for x, y in R:
    assert x in m, x
    m = m.replace(x, y)
M.write_text(m)
