import json
import pytest
from PIL import Image
from offline_viewer import render


def test_preserve_provenance_and_stale_scores(tmp_path):
    data = dict(title="<unsafe>",slug="trial",certification="Words by hand",
                scores={"reader":{"score":4,"of":5,"current":False},
                        "visual":{"rows":[dict(what="Contrast",mark="pass")]}})
    (tmp_path/"index.json").write_text(json.dumps({"trials":[data]}))
    (tmp_path/"trial").mkdir()
    Image.new("RGB",(1600,996)).save(tmp_path/"trial/grid.jpg")
    page = render(tmp_path)
    assert "<unsafe>" not in page and "Manual edits" in page
    assert "Earlier or unverified version · 4/5" in page and "Contrast" in page
    assert "Copy · No saved assessment" in page
    assert 'src="data:image/jpeg;base64,' in page


def test_rejects_cross_directory_input(tmp_path):
    t = {"title":"Demo","slug":"../outside"}
    (tmp_path/"index.json").write_text(json.dumps({"trials":[t]}))
    with pytest.raises(ValueError,match="unsafe slug"):
        render(tmp_path)
