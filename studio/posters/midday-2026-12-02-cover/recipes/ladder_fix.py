"""Cover type on the house ladder: kicker 28, both headline lines the same hero size (140), spaced >= 28 apart."""
import json
from pathlib import Path

D = Path(__file__).resolve().parent.parent
s = (D / "poster.html").read_text()
s = s.replace(".k{font:700 34px/1.2", ".k{font:700 28px/1.2")
s = s.replace('style="top:128px" data-t="headline">Friday', 'style="top:124px" data-t="headline">Friday')
s = s.replace("left:66px;top:178px;font-weight:800;font-size:170px;line-height:1;", "left:66px;top:186px;font-weight:800;font-size:140px;line-height:1.1;")
s = s.replace("left:66px;top:356px;font-weight:800;font-size:150px;line-height:1;", "left:66px;top:368px;font-weight:800;font-size:140px;line-height:1.1;")
s = s.replace("PK.fitWidth('#l1', 940); PK.fitWidth('#l2', 940);", "")
s = s.replace("left:148px;top:566px;width:792px", "left:148px;top:560px;width:792px")
(D / "poster.html").write_text(s)
p = json.loads((D / "poster.json").read_text())
p["coverTest"]["typePx"] = 140
(D / "poster.json").write_text(json.dumps(p, indent=1, ensure_ascii=False))
print("ok")
