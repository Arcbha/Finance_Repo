from pathlib import Path
T = Path(__file__).resolve().parent
s = (T / "make_json.py").read_text()
blk = (T / "slides_block.py").read_text()
a = s.index("slides = [\n    cover,")
b = s.index("\ncaption = (")
s = s[:a] + blk + s[b:]
R = [
    ('"dinnerNumber": {"text": "Bangladesh 18%. India 25%, or 17% if it signs.", "slide": 2',
     '"dinnerNumber": {"text": "Bangladesh 18% of the price. India 25%, or 17% if it signs.", "slide": 2'),
    ('"rupeeMaths": {"text": "For example, a ₹1,000 shirt: ₹250 tax at 25%, ₹170 at 17%, ₹180 from Bangladesh at 18%.", "slide": 4}',
     '"rupeeMaths": {"text": "For example, a ₹1,000 shirt.", "slide": 4}'),
    ('"artShelf": {"bookmark": ct["artwork"]["chose"]', '"artShelf": {"bookmark": "20261128-191440-shots-49"'),
    ('"palette": {"ground": C["ground"][0], "accent": C["accent"]}, "coverTest": ct}',
     '"palette": {"ground": C["ground"][0], "accent": C["accent"]}, "coverTest": ct,\n         "clip": {"src": f"studio/posters/{SLUG}-cover/loop.mp4", "from": 0, "to": 4}, "hold": 2.5}'),
]
for x, y in R:
    assert x in s, x
    s = s.replace(x, y)
(T / "make_json.py").write_text(s)
