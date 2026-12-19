from pathlib import Path
T = Path(__file__).resolve().parent
H = T.parent / "build/slides.html"
s = H.read_text()
R = [
    # slide 2: a bigger numeral, narrower text column
    ("right:-170px;top:430px;font:700 1500px/0.8", "right:-330px;top:330px;font:700 1900px/0.8"),
    ('<div class="b" style="width:640px;margin-top:40px">Bangladesh 18%', '<div class="b" style="width:560px;margin-top:40px">Bangladesh 18%'),
    ('<div class="open" style="width:600px;margin-top:48px">', '<div class="open" style="width:520px;margin-top:48px">'),
    ("left:906px;top:800px;width:130px", "left:880px;top:820px;width:130px"),
    # slide 3: a gentler gradient so the follow line keeps its contrast
    ('<div class="s dk" id="s3">', '<div class="s" id="s3" style="background:linear-gradient(180deg,var(--g0) 0%,var(--g1) 55%,var(--shapeA) 100%)">'),
    ("So what does a tax do to a shirt?</span>", "What does that do to a shirt?</span>"),
    # slide 6: fewer words
    ("About 75–80% of sales go to the US", "75–80% of sales go to the US"),
    ("More than 60% of sales go to the US", "Over 60% of sales go to the US"),
    ("Shrimp. The US bought $2.3 billion of India’s seafood.", "Shrimp exporter"),
    ("A higher US tax can cut exporters' profit. From 25 to 27 Nov the four rose; the Nifty 50 fell 0.8%. No source ties the moves to the talks.",
     "A US tax can cut profit. No source ties the moves to the talks."),
    ('>Nifty 50</span><span id="nifty"', '>Nifty 50 fell</span><span id="nifty"'),
]
for a, b in R:
    assert a in s, a
    s = s.replace(a, b)
H.write_text(s)

M = T / "make_json.py"
m = M.read_text()
R2 = [
    ('"About 75–80% of sales go to the US"', '"75–80% of sales go to the US"'),
    ('"More than 60% of sales go to the US"', '"Over 60% of sales go to the US"'),
    ('"Shrimp. The US bought $2.3 billion of India’s seafood."', '"Shrimp exporter"'),
    ("A higher US tax can cut exporters' profit. From 25 to 27 Nov the four rose; the Nifty 50 fell 0.8%. No source ties the moves to the talks.",
     "A US tax can cut profit. No source ties the moves to the talks."),
    ('"Nifty 50", "−0.8%"]', '"Nifty 50 fell", "−0.8%"]'),
    ('"Nifty 50",\n                 "A US tax', '"Nifty 50 fell",\n                 "A US tax'),
    ('"So what does a tax do to a shirt?"', '"What does that do to a shirt?"'),
    ('openLine="So what does a tax do to a shirt?"', 'openLine="What does that do to a shirt?"'),
    ('''labels=["2 Dec The US team's talks end.", "5 Jan Comments on the proposal are due.", "25 Jan Hearings begin.",
                 "Steel, aluminium, car parts, patented medicines and chips have their own US duties."]''',
     '''labels=["2 Dec The US team's talks end.", "5 Jan Comments on the proposal are due.", "25 Jan Hearings begin."]'''),
    ('"component": "HOOK", "look": "tote-bag-two-prices"', '"component": "HOOK", "look": "tote-bag-two-prices"'),
]
for a, b in R2:
    if a in m:
        m = m.replace(a, b)
    else:
        print("skip", a[:50])
m = m.replace('"hold": 2.5}', '"hold": 2.5, "swipe": False}')
M.write_text(m)
