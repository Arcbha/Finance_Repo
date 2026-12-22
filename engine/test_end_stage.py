"""2026-12-22 night: the controller's own end stage, the cover pick, safe reuse, GIFT freshness, story variety. No network."""
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import cold_read  # noqa: E402
import gift_nifty  # noqa: E402
import produce_end  # noqa: E402

PENDING = "FAIL — 2 gate(s)\n✓ Slide count · 8\n◌ Cover moves · slide 1 is a still · pending end stage\n◌ Sameness review · no sameness.md · pending\n"


def test_pending_only_audit_passes_the_draft_and_lets_the_review_run(tmp_path, monkeypatch):
    d = tmp_path / "studio/carousels/x"
    d.mkdir(parents=True)
    (d / "audit.txt").write_text(PENDING)
    monkeypatch.setattr(produce_end, "ROOT", tmp_path)
    assert produce_end.failing("x") == []
    assert produce_end.failing("x", pending_ok=False)
    assert not any("not PASS" in x for x in cold_read.audit_gate(d))
    (d / "audit.txt").write_text(PENDING + "✗ Follow accent · ΔE 20\n")
    assert produce_end.failing("x") == ["✗ Follow accent"]
    assert "not PASS" in cold_read.audit_gate(d)[0]


def test_pick_waits_for_the_editor_unless_a_test(tmp_path, monkeypatch):
    monkeypatch.setattr(produce_end, "ROOT", tmp_path)
    (tmp_path / "studio/carousels/x").mkdir(parents=True)
    (tmp_path / "studio/carousels/x/carousel.json").write_text(json.dumps({"slides": [{"poster": "x-cover"}]}))
    (tmp_path / "studio/posters/x-cover").mkdir(parents=True)
    (tmp_path / "studio/posters/x-cover/cover-spec.json").write_text(json.dumps({"options": [{"id": "a"}, {"id": "c"}], "chosen": "c"}))
    calls = []
    monkeypatch.setattr(produce_end.subprocess, "run", lambda a, **k: calls.append(a) or produce_end.subprocess.CompletedProcess(a, 0, "", ""))
    monkeypatch.delenv("RM_COVER_PICK", raising=False)
    monkeypatch.setenv("RM_CONTROLLER_TEST", "0")
    assert produce_end.pick("x") == produce_end.PARKED and any("block" in c for c in calls)
    monkeypatch.setenv("RM_COVER_PICK", "a")
    assert produce_end.pick("x") == 0 and produce_end.chosen("x") == "a"
    monkeypatch.delenv("RM_COVER_PICK")
    monkeypatch.setenv("RM_CONTROLLER_TEST", "1")
    assert produce_end.pick("x") == 0 and produce_end.chosen("x") == "c"


def test_gift_reading_must_be_fresh_and_its_percent_right():
    ist = timezone(timedelta(hours=5, minutes=30))
    r = {"value": "25522.50", "previousClose": "25488.00", "pct": "+0.14%", "at": "22-Dec-2026 21:35"}
    assert gift_nifty.stale(r, datetime(2026, 12, 23, 6, 50, tzinfo=ist)) == ""
    assert "h before now" in gift_nifty.stale(r, datetime(2026, 12, 23, 14, 0, tzinfo=ist))
    assert "is not" in gift_nifty.stale({**r, "pct": "+1.00%"}, datetime(2026, 12, 23, 6, 50, tzinfo=ist))


def test_controller_facts_stage_is_the_one_call_pack_with_notes():
    import produce
    st = next(s for s in produce.STAGES if s.name == "facts")
    cmd = " ".join(st.cmd)
    assert "trial_facts.py {slug} /dev/null --fresh" in cmd and "gift_nifty.py notes" in cmd and "notes.md" in st.outputs


def test_an_old_audit_never_passes_a_new_render(tmp_path, monkeypatch):
    import time
    d = tmp_path / "studio/carousels/x"
    d.mkdir(parents=True)
    (d / "audit.txt").write_text(PENDING)
    monkeypatch.setattr(produce_end, "ROOT", tmp_path)
    assert produce_end.failing("x", since=time.time() + 5) == ["audit.txt was not written by this render (the render stopped before its audit)"]
    (d / "audit.txt").write_text("")
    assert produce_end.failing("x") == ["audit.txt is empty"]
