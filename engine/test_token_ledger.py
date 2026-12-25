"""engine/token_ledger.py on the receipts of the night of 23-24 December 2026 (plan step 1: "reproduce the two overnight totals")."""
import json
import shutil
from pathlib import Path

import post_cost
import pytest
import token_ledger as tl

FIX = Path(__file__).parent / "fixtures/tokens"
MIDDAY, CHIPS = "midday-2026-12-21-v2", "premarket-2026-12-18-v2"


@pytest.fixture
def root(tmp_path, monkeypatch):
    shutil.copytree(FIX, tmp_path / "r")
    monkeypatch.setattr(post_cost, "ROOT", tmp_path / "r")
    return tmp_path / "r"


def ledger(root):
    p = root / "studio/model-usage/2026-12.json"
    return p, json.loads(p.read_text())


@pytest.mark.parametrize("slug, builds, total, models", [
    (MIDDAY, 9, 610_746, {"deepseek": 72_802, "sol": 158_218, "opus": 27_433, "sonnet": 352_293}),
    (CHIPS, 6, 243_841, {"deepseek": 68_430, "sol": 52_443, "opus": 26_812, "sonnet": 96_156})])
def test_the_overnight_totals_come_out_of_the_receipts(root, slug, builds, total, models):
    t = tl.post(slug, root)["lifetime"]
    assert (t["attempts"], t["tokens"]) == (builds, total)
    assert {m: r["tokens"] for m, r in t["models"].items()} == models


@pytest.mark.parametrize("slug", [MIDDAY, CHIPS])
def test_every_token_has_one_kind_and_one_stage(root, slug):
    for a in tl.post(slug, root)["attempts"]:
        for r in a["models"].values():
            assert sum(r[k] for k in tl.KINDS) == r["tokens"], a["run"]
        assert sum(n for by in a["stages"].values() for n in by.values()) == a["tokens"], a["run"]
        assert "not placed" not in a["stages"], a["run"]


def test_a_receipt_saved_twice_adds_nothing(root):
    before = tl.post(MIDDAY, root)["lifetime"]
    p, book = ledger(root)
    (root / "studio/carousel-usage.json").write_text(json.dumps(book))         # the second ledger holds the same builds
    p.write_text(json.dumps(book, indent=1))
    assert tl.post(MIDDAY, root)["lifetime"] == before
    assert tl.save(root).read_text() == tl.save(root).read_text()


def test_a_new_attempt_is_added_once(root):
    p, book = ledger(root)
    last = max(k for k in book["runs"] if MIDDAY in k)
    book["runs"][last.rsplit(":", 1)[0] + ":2"] = {**book["runs"][last], "phase": "continuation"}
    p.write_text(json.dumps(book))
    assert tl.post(MIDDAY, root)["lifetime"]["tokens"] == 610_746 + 67_276


def test_reviews_and_repairs_are_told_apart(root):
    t = tl.post(MIDDAY, root)["lifetime"]
    assert t["reviews"][0] >= 5 and t["reviews"][1] >= 3 and t["repair_tokens"] == 7_256


def test_only_the_builds_since_the_last_fresh_start_count_as_this_try(root):
    got = tl.post(MIDDAY, root)
    assert [a["start"] for a in got["attempts"]] == ["fresh"] * 4 + ["resume"] * 5
    assert got["since_fresh"]["attempts"] == 6 and got["since_fresh"]["tokens"] == 483_453


def test_an_unread_call_is_named_and_never_zero(root):
    book, unknown = tl.tokens_of({"measurements": [{"model": "sonnet", "tokens": None, "role": "cold-reader"}]})
    assert unknown == ["sonnet call without a token reading"] and book["sonnet"]["calls"] == 1
    assert tl.tokens_of({"measurements": [{"model": "deepseek", "tokens": None, "requests": 0}]}) == ({}, [])


def test_pictures_and_quota_readings_are_not_model_tokens():
    rows = [{"model": "seedream", "tokens": 8000, "spend": .02}, {"model": "seedance", "tokens": 44590}, {"model": "codex-account", "session_pct": 3}]
    assert tl.tokens_of({"measurements": rows}) == ({}, [])


def test_five_in_a_row_needs_finished_posts_within_the_target():
    p = lambda outcome, n=90_000, unread=0, path="controller": {"path": path, "outcome": outcome, "lifetime": {"tokens": n, "unread": unread}}  # noqa: E731
    ok = p("publishable")
    assert tl.streak([ok, p(""), ok, p("publishable", path="planner"), ok]) == 3
    assert tl.streak([ok, p("needs-repair"), ok]) == 1
    assert tl.streak([ok, p("publishable", 110_001), ok]) == 1
    assert tl.streak([ok, p("publishable", unread=1)]) == 1


def test_a_receipt_says_which_engine_made_it():
    got = tl.stamp(tl.HERE, MIDDAY)
    assert len(got["engine"]) >= 10 and len(got["commit"]) >= 10
    assert "18_free_motion" in got["phases"]


def test_the_dashboard_file_is_small(root):
    from datetime import datetime, timezone
    got = tl.slim(tl.overview(root, now=datetime(2026, 12, 24, 6, tzinfo=timezone.utc)))
    assert [p["slug"] for p in got["posts"]] == [MIDDAY, CHIPS] and got["price"]["controller tests"]["tokens"] == 854_587
    assert len(json.dumps(got)) < 20_000


def test_a_request_that_went_on_after_a_limit_pays_once(root):
    """E-247: build-20261224-221946 (gold loans) went on five times after a limit; its $0.2028 was counted on all six attempts."""
    before = tl.post(MIDDAY, root)
    p, book = ledger(root)
    last = max(before["attempts"], key=lambda a: a["usd"].get("total") or 0)["run"]     # the build that bought the pictures ($0.24)
    assert before["lifetime"]["usd"] > 0.2
    for n in (2, 3):
        book["runs"][last.rsplit(":", 1)[0] + f":{n}"] = {**book["runs"][last], "status": "limited" if n == 2 else "failed"}
    p.write_text(json.dumps(book))
    after = tl.post(MIDDAY, root)
    assert after["lifetime"]["usd"] == before["lifetime"]["usd"]
    mine = [a for a in after["attempts"] if a["request"] == last.rsplit(":", 1)[0]]
    assert [a["kind"] for a in mine][1:] == ["continuation", "continuation"]
    assert [a["waited"] for a in mine][1:] == [True, False]
    assert sum(1 for a in mine if "counted_in" not in a) == 1
    assert after["lifetime"]["kinds"]["continuation"] == before["lifetime"]["kinds"]["continuation"] + 2


def test_first_pass_acceptance_is_read_off_each_build(root):
    t = tl.post(MIDDAY, root)["lifetime"]
    assert t["first_pass"][1] >= t["first_pass"][0] >= 0
    assert t["first_pass_rate"] is None or 0 <= t["first_pass_rate"] <= 1
