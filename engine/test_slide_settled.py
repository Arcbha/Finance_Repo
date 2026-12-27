"""What stopped evening-2026-12-27-v6 at its slides, settled by code (E-598)."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import edition
import slide_build as sb

HEAD = "Philadelphia Semiconductor Index drops more than 3% for the week"
SAID = ("The chip index tracks US semiconductor makers. By 23 December it had shed more than 3% that week. "
        "Indian investors who own shares linked to chips should note this weak start.")


def echo(copy, heading=HEAD):
    s = {"heading": heading, "dek": "", "block": "para", "copy": [copy]}
    sb.heading_echo(s)
    return s["copy"][0]


def test_a_sentence_that_only_repeats_the_headline_goes():
    assert echo(SAID) == ("The chip index tracks US semiconductor makers. "
                          "Indian investors who own shares linked to chips should note this weak start.")


def test_it_stays_with_a_figure_of_its_own_or_when_the_next_points_back():
    for keep in (SAID.replace("that week", "to 5,120 points"), SAID.replace("Indian investors who own", "That matters to those who own")):
        assert "3%" in echo(keep)


def test_two_sentences_are_left_to_the_writer():
    assert "3%" in echo("By 23 December it had shed more than 3% that week. Chip makers led the fall.")


def terms(fact, copy, monkeypatch):
    monkeypatch.setattr(edition, "applies", lambda *a: False)
    spec = {"slides": [{"type": "cover"}, {"type": "clip", "block": "para", "fact": fact, "copy": [copy]}, {"type": "end"}]}
    sb.plain_terms("evening-2099-01-05", spec, {}, set())
    return spec["slides"][1]["copy"][0]


def test_a_quarter_point_stays_in_the_facts_own_words(monkeypatch):
    fact = "Markets were largely pricing in a quarter-point rate hike."
    assert terms(fact, "US rates go up by 0.25 percentage points.", monkeypatch) == "US rates go up by a quarter of a percentage point."
    assert terms("The rate rises by 0.25%.", "It rises by 0.25%.", monkeypatch) == "It rises by 0.25%."
    assert "10.25%" in terms(fact, "The rate is 10.25% now.", monkeypatch)


def test_the_federal_reserve_is_explained_before_its_verb():
    slides = [{"type": "cover"}, {"type": "clip", "copy": ["Watch whether the Federal Reserve delivers the increase."]}, {"type": "end"}]
    edition.explain(slides)
    assert slides[1]["copy"] == ["Watch whether the Federal Reserve (the US central bank) delivers the increase."]


def test_the_saved_answers_of_the_stopped_post_now_pass_without_a_new_call(monkeypatch):
    slug = "evening-2026-12-27-v6"
    d = Path(__file__).parents[1] / "engine/fixtures/slide_settled.json"
    saved = json.loads(d.read_text())
    monkeypatch.setattr(sb, "load", lambda s: json.loads(json.dumps(saved["spec"])))
    kept = {}
    monkeypatch.setattr(sb, "save", lambda s, spec: kept.update(spec))
    monkeypatch.setattr(sb, "facts", lambda s: saved["facts"])
    monkeypatch.setattr(sb, "log_row", lambda *a, **k: None)
    replies = iter(saved["replies"])
    monkeypatch.setattr(sb, "folder", lambda s: Path("/tmp/slide-settled"))
    Path("/tmp/slide-settled").mkdir(exist_ok=True)
    assert sb.plan(slug, ask_fn=lambda msg: next(replies)) == 0
    s5, s7 = kept["slides"][4], kept["slides"][6]
    assert "3%" not in s5["copy"][0]
    assert "the US central bank" in " ".join([s7["dek"], *s7["copy"]])


def test_a_restart_takes_them_from_the_paid_answers(monkeypatch, tmp_path):
    saved = json.loads((Path(__file__).parent / "fixtures/slide_settled.json").read_text())
    (tmp_path / ".paid-calls.json").write_text(json.dumps(saved["paid"]))
    kept = {}
    monkeypatch.setattr(sb, "load", lambda s: json.loads(json.dumps(saved["spec"])))
    monkeypatch.setattr(sb, "save", lambda s, spec: kept.update(spec))
    monkeypatch.setattr(sb, "facts", lambda s: saved["facts"])
    monkeypatch.setattr(sb, "log_row", lambda *a, **k: None)
    monkeypatch.setattr(sb, "folder", lambda s: tmp_path)
    monkeypatch.setattr(sb, "ask", lambda msg: (_ for _ in ()).throw(AssertionError("a model was asked")))
    assert sb.plan("evening-2026-12-27-v6") == 0
    assert kept["slides"][4]["art"] and kept["slides"][6]["art"]
