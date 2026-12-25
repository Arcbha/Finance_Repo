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


def test_a_standing_state_says_no_event(tmp_path, monkeypatch):
    """test 57 (gold loans, E-244): three Sonnet reviews refused "Manappuram Finance lends against a moving gold price"; the event
    (JPMorgan's downgrade) was in the facts"""
    slug = _post(tmp_path, monkeypatch)
    spec = {"options": [{"id": "a", "claim": {"lines": ["Manappuram", "Finance lends", "against a *moving*", "gold price"]}},
                        {"id": "c", "claim": {"lines": ["JPMorgan *cuts*", "Manappuram", "to Neutral"]}}]}
    out = C.cover_headlines(spec, slug)
    assert len(out) == 1 and out[0].startswith("a: the cover headline") and "says no event" in out[0]


def test_events_in_many_shapes_pass():
    for head in ["Sensex *sinks* 1.09%", "Nifty slips, Belrise *jumps*", "Can index buying *steady* Vedanta?", "US inflation *eases*",
                 "Chip *selloff* reaches Asia", "Lowest bid. The wires *wait*.", "Kotak can buy 9.99% of IndusInd", "Nifty *brakes* hard",
                 "Gold loans face a *slower* quarter", "Oil falls below $90"]:
        assert C.says_what_changed(head), head
    for head in ["Belrise Industries looks *beyond* car parts", "Pre-market news: all you need to know.", "Trump pulls the strings"]:
        assert not C.says_what_changed(head), head
