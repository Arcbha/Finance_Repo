from pathlib import Path
D = Path(__file__).resolve().parents[1]
ROOT = D.parents[2]


def sub(p, pairs):
    s = p.read_text()
    for a, b in pairs:
        assert a in s, a
        s = s.replace(a, b)
    p.write_text(s)


sub(D / "build/slides.html", [
    ('left:576px;top:562px;font-size:140px', 'left:576px;top:562px;font-size:120px'),
    ('left:72px;top:989px;width:900px', 'left:72px;top:999px;width:900px'),
    ('top:985px;width:440px', 'top:995px;width:440px'),
    ('left:72px;top:1118px;width:936px', 'left:72px;top:1128px;width:936px'),
])
sub(ROOT / "studio/posters/postmarket-2026-12-01-cover/poster.html", [
    ('.date{position:absolute;left:72px;top:124px', '.date{position:absolute;left:72px;top:112px'),
    ('.tail{position:absolute;left:72px;top:628px', '.tail{position:absolute;left:72px;top:648px'),
])
