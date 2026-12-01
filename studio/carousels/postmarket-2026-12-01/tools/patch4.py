import re
from pathlib import Path
D = Path(__file__).resolve().parents[1]


def sub(p, pairs):
    s = p.read_text()
    for a, b in pairs:
        assert a in s, a
        s = s.replace(a, b)
    p.write_text(s)


sub(D / "build/slides.html", [
    ('Repo rate to 6% per year</div>', 'Repo rate to 6% per year.</div>'),
    ('The consensus, odds of 40%', 'The consensus: odds of 40%.'),
    ("Nomura's call, odds of 60%", 'Nomura sees odds of 60%.'),
    ('border:2px solid #1E8F86;background:rgba(30,143,134,.12)', 'border:2px solid #1E8F86;background:#15123A'),
    ('id="fol3" style="left:84px;top:1126px;color:#1E8F86;font-size:28px"', 'id="fol3" style="left:84px;top:1126px;color:#1E8F86;font-size:28px;font-weight:800"'),
])
sub(D / "tools/write_json.py", [
    ('"Repo rate to 6% per year"', '"Repo rate to 6% per year."'),
    ('"The consensus, odds of 40%", "Nomura\'s call, odds of 60%"', '"The consensus: odds of 40%.", "Nomura sees odds of 60%."'),
])
n = D / "notes.md"
t = n.read_text()
i = t.index("## Structure\nHOOK:")
j = t.index("## Assets")
t = t[:i] + """## Structure
HOOK: Nifty brakes hard after its best month since 2020
4S: subject ✓ · stakes ✓ · simple ✓ · superclear ✓
LOCK-IN (contrast): Nifty trimmed November's gain
BODY 1 — insight: holders cashed in before a rate-decision week.
REHOOK 1: Tata Investment Corporation and Tata Chemicals jumped anyway
BODY 2 — insight: a listing push lifted two stocks while every sector fell.
REHOOK 2: About $834 million was added across the group's stocks
BODY 3 — insight: the rupee held and foreign money kept coming.
CLOSING: The RBI speaks on 4 December
CTA: Follow The Rupee Magazine before the next rate decision

## Taste calls
- Depth (not flat) on slides 2, 4, 5, 7, 8: kept; the light data slides are deliberately calm (split screen, board, typeset note, two bars) and carry hatching and shadow; the post is better with room to read than with a texture wash.
- Palette rotation on slide 1: the cover's colours live in its own poster color.json (colorist), so slide 1 declares none.
- Whitespace on slide 2: the split screen and the three-figure strip are one idea; the labels are short.

""" + t[j:]
n.write_text(t)
