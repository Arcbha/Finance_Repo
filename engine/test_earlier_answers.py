"""E-407: a retry judges the answers earlier attempts bought by today's code before it asks (saved lines of evening-2026-12-25-v2, slide 5)"""
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import edition  # noqa: E402
import slide_build as sb  # noqa: E402

GOOD = {"dek": "The company's profit as a share of sales was higher on an adjusted basis.", "rows": [{"name": "Reported", "value": "23.09%"}]}


@pytest.fixture
def post(tmp_path, monkeypatch):
    monkeypatch.setattr(sb, "folder", lambda slug: tmp_path)
    monkeypatch.setattr(sb, "merge", lambda spec, nums, a: [spec["slides"][n - 1].update(a[str(n)]) for n in nums])

    def make(*calls):
        (tmp_path / ".paid-calls.json").write_text(json.dumps({str(i): {"step": "slides", "at": str(i), "status": "rejected", "req": req, "refused_reply": [reply, {}]}
                                                               for i, (req, reply) in enumerate(calls)}))
        return {"slides": [{"title": "x"}, {"heading": "Straive reports a margin", "cite": "F04"}, {"type": "end"}]}
    return make


def run(spec, valid, unclear=lambda s: False):
    s = lambda: spec["slides"][1]  # noqa: E731
    return sb.earlier_answers("x", spec, [2], lambda nums: {} if valid(s()) else {2: ["no"]}, lambda n: unclear(s()))


def test_an_answer_that_passes_today_is_used(post):
    spec = post(("one", {"2": {"dek": "too long", "rows": []}}), ("one", {"2": GOOD}), ("two", {"2": {"dek": "worse"}}))
    assert run(spec, lambda s: s.get("dek") == GOOD["dek"]) == [2] and spec["slides"][1]["rows"] == GOOD["rows"]


def test_nothing_passes_and_the_slide_is_as_it_was(post):
    spec = post(("one", {"2": GOOD}))
    was = json.loads(json.dumps(spec))
    assert run(spec, lambda s: False) == [] and spec == was


def test_a_correction_builds_on_its_own_attempt(post):
    spec = post(("one", {"2": {"dek": "a", "kicker": "K"}}), ("one", {"2": {"dek": "b"}}), ("two", {"2": {"dek": "c"}}))
    assert run(spec, lambda s: s.get("dek") == "b" and s.get("kicker") == "K") == [2]


def test_the_clearer_one_wins_and_another_facts_answer_never(post):
    spec = post(("one", {"2": {"dek": "clear"}}), ("two", {"2": {"dek": "unclear"}}))
    assert run(spec, lambda s: s.get("dek"), lambda s: s["dek"] == "unclear") == [2] and spec["slides"][1]["dek"] == "clear"
    spec = post(("one", {"2": {"dek": "unclear"}}))
    assert run(spec, lambda s: s.get("dek"), lambda s: True) == [2]
    spec = post(("one", {"2": {"dek": "other", "answers": {"fact": "F09"}}}))
    assert run(spec, lambda s: s.get("dek")) == []


def test_the_group_is_the_people_not_the_whole_phrase():
    s = {"heading": "Straive reports a higher margin", "dek": "Investors can compare both."}
    assert edition.group_named("investors weighing eqt-backed straive shares", s)
    assert not edition.group_named("shareholders who bought near the peak", s)
    assert edition.group_core("bank funding teams") == "bank funding teams"
    assert edition.group_core("existing shareholders") == "existing shareholders"
