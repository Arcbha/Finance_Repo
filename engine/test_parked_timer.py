"""E-425: a parked build that is due queues by age, and the timer knows the next retry time."""
import json
from datetime import datetime, timedelta

import build_now


def put(q, name, **r):
    (q / f"{name}.json").write_text(json.dumps({"slug": name, "note": name, **r}))


def test_due_parked_queues_by_age_and_retrywait(tmp_path, monkeypatch):
    monkeypatch.setattr(build_now, "Q", tmp_path)
    monkeypatch.setattr(build_now, "dead_reason", lambda *a, **k: "")
    t = datetime.now(build_now.IST)
    put(tmp_path, "build-1", status="limited", retry_at=(t - timedelta(minutes=5)).isoformat(), by="chat")
    put(tmp_path, "build-2", status="pending", by="chat")
    put(tmp_path, "build-3", status="pending", by="scheduler")
    put(tmp_path, "build-4", status="limited", retry_at=(t + timedelta(minutes=10)).isoformat(), by="chat")
    assert [p.stem for p in build_now.waiting(hold=False)] == ["build-3", "build-1", "build-2"]
    assert 540 < build_now.retrywait() <= 601
