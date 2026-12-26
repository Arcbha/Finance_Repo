"""engine/learning_board.py: the day rows behind RM Inbox → Learning & Improvement, on the saved receipts of 23-24 December 2026."""
import json
import shutil
from pathlib import Path

import learning_board as lb
import post_cost
import pytest
import token_ledger

FIX = Path(__file__).parent / "fixtures/tokens"
MIDDAY = "midday-2026-12-21-v2"


@pytest.fixture
def root(tmp_path, monkeypatch):
    shutil.copytree(FIX, tmp_path / "r")
    monkeypatch.setattr(post_cost, "ROOT", tmp_path / "r")
    return tmp_path / "r"


def put(root, path, data):
    p = root / path
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(data))


def total(rows, key):
    return round(sum(r.get(key, 0) for r in rows.values()), 4)


def finish(root, slug, at="2026-12-24T18:40:00Z", publish="ready"):
    put(root, f"studio/jobs/{slug}.json", {"status": "done", "publish": publish, "history": [{"stage": "done", "at": at}]})
    (root / "studio/carousels" / slug / "audit.txt").write_text("PASS\n")


def test_the_days_add_up_to_the_token_ledger(root):
    rows, posts = lb.days(root), token_ledger.overview(root, days=36_500)["posts"]
    assert total(rows, "tokens") == sum(p["lifetime"]["tokens"] for p in posts) > 0
    assert total(rows, "builds") == sum(p["lifetime"]["attempts"] for p in posts)
    assert [total(rows, "reviews"), total(rows, "rechecks")] == [sum(p["lifetime"]["reviews"][i] for p in posts) for i in (0, 1)]
    assert [total(rows, "steps_first"), total(rows, "steps")] == [sum(p["lifetime"]["first_pass"][i] for p in posts) for i in (0, 1)]


def test_a_day_is_an_indian_day():
    assert lb.day("2026-12-24T18:40:00Z") == "2026-12-25" == lb.day("2026-12-25T00:10:00+05:30")
    assert lb.day(None) is None is lb.day("soon")


def test_only_a_clean_end_completes_a_post_and_it_carries_every_build(root):
    finish(root, MIDDAY)
    row = lb.days(root)["2026-12-25"]
    whole = token_ledger.post(MIDDAY, root)["lifetime"]
    assert row["completed"] == 1 and row["done_tokens"] == whole["tokens"] and row["done_builds"] == whole["attempts"]
    finish(root, MIDDAY, publish="needs-repair")
    row = lb.days(root)["2026-12-25"]
    assert row["needs_repair"] == 1 and "completed" not in row and "done_tokens" not in row


def test_a_failed_build_before_the_end_is_no_first_try(root):
    finish(root, MIDDAY)
    assert total(lb.days(root), "first_try") == 0                       # it failed several times on its way
    book = root / "studio/model-usage/2026-12.json"
    runs = json.loads(book.read_text())["runs"]
    book.write_text(json.dumps({"runs": {k: {**r, "status": "done"} for k, r in runs.items()}}))
    for f in (root / "studio/schedule/build").glob("*.json"):
        f.write_text(json.dumps({**json.loads(f.read_text()), "status": "done"}))
    assert total(lb.days(root), "first_try") == 1


def test_a_request_that_died_without_a_receipt_still_counts_as_a_failure(root):
    test_a_failed_build_before_the_end_is_no_first_try(root)
    put(root, "studio/schedule/build/build-x.json", {"slug": MIDDAY, "status": "dead", "added": "2026-12-22T10:00:00+05:30"})
    assert total(lb.days(root), "first_try") == 0


def test_repeats_come_from_the_paid_calls(root):
    def row(step, at, **more):
        return {"step": step, "req": "b1", "attempt": "1.1", "at": f"2026-12-24T{at}+00:00", "status": "answered", **more}
    was = lb.days(root)
    put(root, "studio/carousels/x/.paid-calls.json", {
        "a": row("slides", "10:00:00"), "b": row("slides", "10:01:00"), "c": row("slides", "10:02:00"),      # two more answers in one build
        "d": row("slides", "12:00:00", req="b2"),                                                            # a later build: its own first
        "e": row("review", "12:01:00"), "f": row("review", "12:02:00"),                                      # two halves of one look
        "g": row("plan", "13:00:00", resent_after="2026-12-24T09:00:00+00:00")})
    now = lb.days(root)
    assert total(now, "asked_again") - total(was, "asked_again") == 2
    assert total(now, "paid_twice") - total(was, "paid_twice") == 1


def test_a_picture_bought_for_a_filled_place_is_counted_once():
    picture = {"model": "seedream", "role": "slide", "slide_number": 3, "spend": 0.02, "at": "t"}
    runs = {"a:1": {"measurements": [picture, {**picture, "slide_number": 4}]}, "b:1": {"measurements": [picture, {"model": "sol", "tokens": 5}]}}
    assert lb.bought([{"run": "a:1", "at": "x"}, {"run": "b:1", "at": "y"}], runs) == [("t", 0.02)]
    cover = {"model": "seedream", "role": "cover", "at": "t"}
    assert lb.bought([{"run": "a:1", "at": "x"}], {"a:1": {"measurements": [cover, cover]}}) == []            # two options of one build


def test_a_reel_is_one_post_however_often_it_was_asked(root):
    for i, (status, at) in enumerate((("failed", "11:10"), ("done", "11:40"))):
        put(root, f"studio/schedule/build/build-{i}-flow.json", {"slug": "flow-2026-12-24", "kind": "flowviz", "status": status,
            "added": "2026-12-24T11:00:00+05:30", "finished": f"2026-12-24T{at}:00+05:30"})
    row = lb.days(root)["2026-12-24"]
    assert (row["reels_attempted"], row["reels_completed"]) == (1, 1)


def test_recovery_keeps_each_day_and_saving_twice_changes_nothing(root):
    card = {"at": "2026-12-24T12:00:00Z", "original": {"cleared": 5, "earlier": 2}, "builds_failed": 9, "completed_posts": ["a"], "posts": 4}
    put(root, "studio/benchmarks/history.json", card)
    one = lb.save(root).read_text()
    assert lb.save(root).read_text() == one
    put(root, "studio/benchmarks/history.json", {**card, "at": "2026-12-25T12:00:00Z", "original": {"cleared": 7, "earlier": 2}})
    got = json.loads(lb.save(root).read_text())["recovery"]
    assert [got[d]["cleared"] for d in ("2026-12-24", "2026-12-25")] == [5, 7]


def test_every_build_writes_it():
    text = (Path(__file__).parent / "build_now.py").read_text()
    assert "learning_board.save(ROOT)" in text
