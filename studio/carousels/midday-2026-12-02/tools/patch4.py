from pathlib import Path

D = Path(__file__).resolve().parents[1]
h = (D / "build/slides.html").read_text()
h = h.replace("Lenders' shares moved before Friday's <span", "Lenders moved before Friday's <span")
h = h.replace('left:690px;top:140px;width:318px;height:500px', 'left:730px;top:140px;width:278px;height:500px')
h = h.replace('top:62px;width:540px">The number', 'top:62px;width:640px">The number')
h = h.replace('top:232px;width:540px">Your', 'top:232px;width:640px">Your')
h = h.replace('margin-top:28px;height:540px;width:600px', 'margin-top:28px;height:540px;width:700px')
(D / "build/slides.html").write_text(h)
for f in ("tools/write_json.py", "notes.md"):
    t = (D / f).read_text().replace("Lenders' shares moved before Friday's decision", "Lenders moved before Friday's decision")
    (D / f).write_text(t)
print("ok")
