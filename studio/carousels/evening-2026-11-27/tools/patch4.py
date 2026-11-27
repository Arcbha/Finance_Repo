from pathlib import Path
D = Path(__file__).resolve().parents[1]


def sub(path, pairs):
    t = path.read_text()
    for a, b in pairs:
        assert a in t, a
        t = t.replace(a, b)
    path.write_text(t)


sub(D / 'build/slides.html', [
    ('top:802px;width:620px">It soaked', 'top:858px;width:620px">It soaked'),
    ('top:944px;width:620px">From 1 December', 'top:1000px;width:620px">From 1 December'),
    ('top:860px;width:860px">NBFCs', 'top:900px;width:860px">NBFCs'),
    ("emergency rate (5.75% a year) and its repo rate (5.50% a year).", "emergency rate (5.75% interest a year) and its repo rate (5.50%)."),
    ("still above 5.75% a year?", "still above 5.75% interest?"),
])
sub(D / 'tools/make_json.py', [
    ("emergency rate (5.75% a year) and its repo rate (5.50% a year).", "emergency rate (5.75% interest a year) and its repo rate (5.50%)."),
    ("above 5.75% a year?", "above 5.75% interest?"),
])
sub(D.parents[1] / 'posters/evening-2026-11-27-cover/poster.html', [
    ('top:668px;font-size:26px', 'top:622px;font-size:26px'),
])
