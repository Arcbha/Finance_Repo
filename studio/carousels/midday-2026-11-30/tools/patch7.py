from pathlib import Path
T = Path(__file__).resolve().parent
H = T.parent / "build/slides.html"
s = H.read_text()
R = [
    ('<rect x="532" y="476" width="176" height="80" rx="4"', '<rect x="540" y="368" width="168" height="80" rx="4"'),
    ('<text x="544" y="504" font-family="Satoshi" font-weight="700" font-size="22"', '<text x="552" y="396" font-family="Satoshi" font-weight="700" font-size="22"'),
    ('<rect x="544" y="513" width="152" height="3"', '<rect x="552" y="405" width="144" height="3"'),
    ('<text x="544" y="540" font-family="Satoshi" font-weight="600" font-size="16">', '<text x="552" y="432" font-family="Satoshi" font-weight="600" font-size="16">'),
    ('top:826px;height:524px;background:linear-gradient(180deg,var(--tint)', 'top:726px;height:624px;background:linear-gradient(180deg,var(--tint)'),
    ('<div class="sp" style="top:360px">', '<div class="sp" style="top:344px">'),
    ('<div class="stops" data-t="object" style="top:600px">', '<div class="stops" data-t="object" style="top:548px">'),
    ('<div class="sp" style="top:846px">', '<div class="sp" style="top:756px">'),
    ('left:72px;top:1010px;width:760px;text-wrap:balance', 'left:72px;top:930px;width:760px;text-wrap:balance'),
    ('class="pill" style="position:absolute;left:72px;top:1080px;', 'class="pill" style="position:absolute;left:72px;top:1010px;'),
]
for a, b in R:
    if a not in s:
        a2 = a.replace('font-size="16">', 'font-size="16" fill="var(--btn)">')
        assert a2 in s, a
        a, b = a2, b.replace('font-size="16">', 'font-size="16" fill="var(--btn)">')
    s = s.replace(a, b)
H.write_text(s)
