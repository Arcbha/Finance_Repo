from pathlib import Path
D = Path(__file__).resolve().parents[1]


def sub(path, pairs):
    t = path.read_text()
    for a, b in pairs:
        assert a in t, a
        t = t.replace(a, b)
    path.write_text(t)


sub(D / 'build/slides.html', [
    ('top:858px;width:620px">It soaked', 'top:836px;width:620px">It soaked'),
    ('top:1000px;width:620px">From 1 December', 'top:962px;width:620px">From 1 December'),
    ('top:900px;width:860px">NBFCs', 'top:860px;width:860px">NBFCs'),
    ("That tops the RBI's emergency rate (5.75% interest a year) and its repo rate (5.50%).", "That tops the emergency rate (5.75% interest) and the repo rate (5.50% interest)."),
    ("is overnight money still above 5.75% interest?", "is overnight money above the 5.75% emergency rate?"),
])
sub(D / 'tools/make_json.py', [
    ("That tops the RBI's emergency rate (5.75% interest a year) and its repo rate (5.50%).", "That tops the emergency rate (5.75% interest) and the repo rate (5.50% interest)."),
    ("is overnight money still above 5.75% interest?", "is overnight money above the 5.75% emergency rate?"),
])
