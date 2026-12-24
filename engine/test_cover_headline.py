"""an option's cover headline is held to the dry run's 'names something a reader can check' before any picture is bought
(test 33, premarket-2026-12-17-v2, E-228)"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import creative_director as C  # noqa: E402


def _post(tmp_path, monkeypatch):
    d = tmp_path / "studio/carousels/premarket-2099-01-01"
    d.mkdir(parents=True)
    (d / "carousel.json").write_text(json.dumps({"slides": [
        {"type": "cover", "poster": "premarket-2099-01-01-cover"},
        {"heading": "The Sensex lost 922 points on Wednesday", "dek": "Weak global cues weigh on today's open."}]}))
    monkeypatch.setattr(C, "ROOT", tmp_path)
    return "premarket-2099-01-01"


def test_a_mood_headline_goes_back_to_the_cover_call(tmp_path, monkeypatch):
    slug = _post(tmp_path, monkeypatch)
    spec = {"options": [{"id": "a", "claim": {"lines": ["Sensex sinks for", "a *third* day"]}},
                        {"id": "c", "claim": {"lines": ["Three falls.", "Now the *open*."]},
                         "dek": {"lines": ["The Sensex lost 922.59 points on Wednesday."]}}]}
    out = C.cover_headlines(spec, slug)
    assert len(out) == 1 and out[0].startswith("c: the cover headline names nothing")


def test_a_figure_or_a_name_is_enough(tmp_path, monkeypatch):
    slug = _post(tmp_path, monkeypatch)
    spec = {"options": [{"id": "a", "claim": {"text": "922 points in three days"}},
                        {"id": "c", "claim": {"lines": ["Sensex: three", "falls in a row"]}}]}
    assert C.cover_headlines(spec, slug) == []
