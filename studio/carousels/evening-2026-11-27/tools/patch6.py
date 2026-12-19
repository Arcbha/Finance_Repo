from pathlib import Path
D = Path(__file__).resolve().parents[1]
for f in (D / 'build/slides.html', D / 'tools/make_json.py'):
    t = f.read_text()
    for a, b in [("That tops the emergency rate (5.75% interest) and the repo rate (5.50% interest).", "That is above the repo rate of 5.50% and the emergency rate of 5.75%."),
                 ("is overnight money above the 5.75% emergency rate?", "is overnight money above the emergency rate of 5.75%?")]:
        assert a in t, a
        t = t.replace(a, b)
    f.write_text(t)
