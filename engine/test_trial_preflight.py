"""creative-trial/build.py check (E-645): a start that would be refused, doubled or held back is seen before a machine is asked for. Four of 18 overnight starts were lost to that"""
import importlib.util
import json
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import pytest

ROOT = Path(__file__).resolve().parents[1]
AT = datetime(2099, 1, 5, 15, 0, tzinfo=ZoneInfo("Asia/Kolkata"))


@pytest.fixture
def build(tmp_path, monkeypatch):
    spec = importlib.util.spec_from_file_location("trial_build", ROOT / "studio/benchmarks/creative-trial/build.py")
    b = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(b)
    import build_now
    monkeypatch.setattr(build_now, "slot_near", lambda t: None)
    monkeypatch.setattr(b, "HERE", tmp_path)
    monkeypatch.setattr(b, "ROOT", tmp_path)
    monkeypatch.setitem(b.LIMITS, "stop", "2099-01-05T20:00:00+05:30")

    def ask(slug="evening-2099-01-05-v2", stamp="20990105-145500", added="2099-01-05T14:55:00+05:30"):
        monkeypatch.setattr(b, "TRIAL", {"slug": slug, "stamp": stamp, "added": added, "link": "x"})
        monkeypatch.setattr(b, "SLUG", slug)
        monkeypatch.setattr(b, "REQUEST", f"build-{stamp}-{slug}")
        return b.unfit(AT)
    b.ask = ask
    return b


def test_a_fresh_story_can_start(build):
    assert build.ask() == []


def test_a_wrong_name_stamp_or_hour_is_told(build):
    assert "edition" in build.ask(slug="tax-2099-01-05")[0]
    assert "one moment" in build.ask(stamp="20990105-145600")[0]
    assert "an hour old" in build.ask(stamp="20990105-120000", added="2099-01-05T12:00:00+05:30")[0]


def test_a_request_that_finished_later_or_lost_its_post_is_told(build, tmp_path):
    q = tmp_path / "parked/studio/schedule/build"
    q.mkdir(parents=True)
    (q / "build-20990105-140000-evening-2099-01-05-v2.json").write_text(json.dumps({"finished": "2099-01-05T14:58:00+05:30"}))
    why = build.ask()
    assert "same request" in why[0] and "without its parked post" in why[1]


def test_a_start_after_the_last_paid_hour_is_told(build, monkeypatch):
    monkeypatch.setitem(build.LIMITS, "stop", "2099-01-05T15:00:00+05:30")
    assert "paid work ended" in build.ask()[0]


def test_a_scheduled_edition_close_by_holds_it(build, monkeypatch):
    import build_now
    monkeypatch.setattr(build_now, "slot_near", lambda t: "postmarket-2099-01-05")
    assert build.ask() == ["held back for postmarket-2099-01-05: start after it"]
