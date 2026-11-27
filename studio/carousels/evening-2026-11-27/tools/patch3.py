from pathlib import Path
D = Path(__file__).resolve().parents[1]


def sub(path, pairs):
    t = path.read_text()
    for a, b in pairs:
        assert a in t, a
        t = t.replace(a, b)
    path.write_text(t)


sub(D / 'build/slides.html', [
    ("raised the daily cash floor to 99%.", "raised the daily floor to 99% of the requirement."),
    ("From 1 December, the floor is 90% again.", "From 1 December, the floor is 90% of the requirement again."),
    ("and its repo rate (5.50%).", "and its repo rate (5.50% a year)."),
    ("is overnight money still above 5.75%?", "is overnight money still above 5.75% a year?"),
    ('of the daily cash requirement, as banks must keep it.</div>', 'of the cash banks must hold, every day.</div>'),
    ("  2(svg, c, sh) {", "  2(svg, c, sh) {\n    el('circle', { cx: 140, cy: 1080, r: 520, fill: rgrad(svg, 'gx2', sh[2], .35) }, svg);"),
])
sub(D / 'tools/make_json.py', [
    ('"In October, the RBI raised the daily cash floor to 99%."', '"In October, the RBI raised the daily floor to 99% of the requirement."'),
    ('"From 1 December, the floor is 90% again."', '"From 1 December, the floor is 90% of the requirement again."'),
    ("(5.50%).", "(5.50% a year)."),
    ("above 5.75%?", "above 5.75% a year?"),
    ('"99% to 90%", "of the daily cash requirement, as banks must keep it."', '"99% to 90% of the cash banks must hold, every day."'),
])
sub(D.parents[1] / 'posters/evening-2026-11-27-cover/poster.html', [
    ('style="left:832px;top:600px;font-size:26px', 'style="left:832px;top:668px;font-size:26px'),
])
