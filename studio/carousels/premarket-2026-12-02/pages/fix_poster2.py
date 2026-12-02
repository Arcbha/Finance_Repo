import json
p = 'studio/posters/premarket-2026-12-02-cover/poster.json'
d = json.load(open(p))
d["references"] = ["studio/carousels/premarket-2026-12-02/taste-sheet.jpg"]
ct = d["coverTest"]
a = ct.get("artwork") or {}
a["chose"] = None
a["why"] = "the editor chose the wild option (c): our own LED-board cover; the engraving is released unused. Taste drawn on: fine-line halftone/dot portrait (bookmark 20261128-191440-shots-37), re-made as an LED dot wall"
a["taste"] = {"from": ["20261128-191440-shots-37"], "took": "the halftone/dot portrait: a photograph turned into dots, as an LED news board"}
ct["artwork"] = a
ct["inspiration"] = [{"ref": "bookmark 20261128-191440-shots-37 (taste sheet)", "took": "dot/halftone portrait grammar", "ours": "an LED news board of panels, one lit dot per cell, with typeset topic labels"}]
d["artwork"] = a
json.dump(d, open(p, "w"), indent=1, ensure_ascii=False)
print("ok")
