from pathlib import Path
H = Path(__file__).resolve().parents[1] / "build/slides.html"
s = H.read_text()
R = [
    (".sp .u{font:600 28px/1.2 'Satoshi',sans-serif;margin-top:10px}", ".sp .u{font:600 28px/1.2 'Satoshi',sans-serif;margin-top:28px}"),
    ('<div class="sp" style="top:344px">', '<div class="sp" style="top:332px">'),
    ('style="top:548px"><div class="ln">', 'style="top:540px"><div class="ln">'),
    ('<div class="sp" style="top:756px">', '<div class="sp" style="top:736px">'),
    ('top:726px;height:624px', 'top:712px;height:638px'),
    ('left:72px;top:930px;width:760px;text-wrap:balance', 'left:72px;top:944px;width:760px;text-wrap:balance'),
    ('left:72px;top:1010px;width:936px">Deal by', 'left:72px;top:1034px;width:936px">Deal by'),
]
for a, b in R:
    assert a in s, a
    s = s.replace(a, b)
H.write_text(s)
