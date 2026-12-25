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
        book["runs"][last.rsplit(":", 1)[0] + f":{n}"] = {**book["runs"][last], "at": f"2026-12-24T0{n + 3}:59:00+05:30", "measurements": [],
                                                           "status": "limited" if n == 2 else "failed"}      # as saved: a wait bought nothing
    p.write_text(json.dumps(book))
    after = tl.post(MIDDAY, root)
    assert after["lifetime"]["usd"] == before["lifetime"]["usd"]
    mine = [a for a in after["attempts"] if a["request"] == last.rsplit(":", 1)[0]]
    assert [a["kind"] for a in mine][1:] == ["continuation", "continuation"]
    assert [a["waited"] for a in mine][1:] == [True, False]
    assert after["lifetime"]["kinds"]["continuation"] == before["lifetime"]["kinds"]["continuation"] + 2


def test_first_pass_acceptance_is_read_off_each_build(root):
    t = tl.post(MIDDAY, root)["lifetime"]
    assert t["first_pass"][1] >= t["first_pass"][0] >= 0
    assert t["first_pass_rate"] is None or 0 <= t["first_pass_rate"] <= 1


# ---- a parked request retries under its own name (Archit 2026-12-25: $1.22 on the gold-loan post, $0.21 really spent) ----

RUN = "build-20261224-221946-midday-2026-12-17-v2"
PIC = {"model": "seedream", "role": "cover", "tokens": 8000, "images": 1, "currency": "USD"}


def retried(root, spends, slug="midday-2026-12-17-v2"):
    """one request, one receipt per attempt; spends[i] = the picture dollars attempt i+1 paid itself"""
    d = root / "studio/carousels" / slug
    d.mkdir(parents=True, exist_ok=True)
    (root / "studio/schedule/build").mkdir(parents=True, exist_ok=True)
    (root / "studio/schedule/build" / f"{RUN}.json").write_text(json.dumps(
        {"slug": slug, "status": "failed", "added": "2026-12-24T22:00:00+05:30", "started": f"2026-12-24T22:{len(spends)}0:00+05:30",
         "finished": f"2026-12-24T22:{len(spends)}9:00+05:30"}))
    rows, book = [], {}
    for i, usd in enumerate(spends, 1):
        def row(sec, step, status="done", calls=()):
            clock = 30 + i * 10
            rows.append({"at": f"2026-12-24T{16 + clock // 60}:{clock % 60:02d}:{sec:02d}Z", "run": RUN, "step": step, "status": status, "calls": list(calls)})
        row(5, "controller:readiness")
        if i == 1:
            row(10, "controller:facts")
        if usd:
            row(20, "cover-options", calls=[{"model": "seedream", "usd": usd, "rc": 0}])
            row(21, "controller:options")
            row(30, "review", "failed", [{"model": "claude-sonnet", "role": "cold-reader", "tokens": 1000, "rc": 0},
                                         {"model": "deepseek", "purpose": "repair", "tokens": 70, "rc": 0}])
            row(31, "controller:review", "failed")
        book[f"{RUN}:{i}"] = {"at": f"2026-12-24T22:{i}9:00+05:30", "slug": slug, "status": "limited" if i < len(spends) else "failed",
                              "measurements": [{**PIC, "spend": usd}, {"model": "sonnet", "role": "cold-reader", "tokens": 1000}] if usd else []}
    (d / "steps.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
    p, had = ledger(root)
    had["runs"].update(book)
    p.write_text(json.dumps(had))
    return slug


@pytest.mark.parametrize("spends", [(0, 0, 0, 0, 0.2), (0.2, 0, 0), (0.05, 0, 0.1), (0.2, 0.2), (0.2,)])
def test_each_attempt_shows_only_its_own_spend(root, spends):
    """incremental, never the request's running total: two equal purchases are both kept, one purchase is never repeated"""
    got = tl.post(retried(root, spends), root)
    assert [a["usd"]["total"] for a in got["attempts"]] == list(spends)
    paid = sum(bool(x) for x in spends)
    assert got["lifetime"]["usd"] == pytest.approx(sum(spends))
    assert got["lifetime"]["reviews"] == [paid, 0] and got["lifetime"]["repair_tokens"] == 70 * paid
    assert [bool(a["stages"].get("review")) for a in got["attempts"]] == [bool(x) for x in spends]


def test_a_retry_is_not_another_fresh_start(root):
    """the retries read the first attempt's facts row: "since its last fresh start" then lost every token before the last retry"""
    slug = retried(root, (0.1, 0, 0.1))
    p, book = ledger(root)
    book["runs"][f"{RUN}:1"]["measurements"].append({"model": "deepseek", "tokens": 500, "requests": 1, "detail": {"input": 500}})
    p.write_text(json.dumps(book))
    (root / "studio/carousels" / slug / ".paid-calls.json").write_text(json.dumps({"a": {
        "step": "facts", "provider": "deepseek", "req": RUN, "at": "2026-12-24T16:40:08+00:00", "reply": {"usage": {"input_tokens": 500}}}}))
    got = tl.post(slug, root)
    assert [a["start"] for a in got["attempts"]] == ["fresh", "resume", "resume"]
    assert got["since_fresh"]["tokens"] == got["lifetime"]["tokens"] == 2500


def test_the_card_counts_one_clock_for_one_request(root):
    slug = retried(root, (0, 0, 0.1))
    assert tl.run_report.whole_post(slug, root)["use"]["minutes"] == 9.0


def test_a_stage_row_without_a_time_does_not_hide_the_dollars(root):
    """the 18 and 21 December posts read "stages not read (KeyError)" and their spend left the total"""
    slug = retried(root, (0.1,))
    p, book = ledger(root)
    book["runs"][f"{RUN}:1"]["measurements"].append({"model": "deepseek", "tokens": 10, "requests": 1, "detail": {"input": 10}})
    p.write_text(json.dumps(book))
    (root / "studio/carousels" / slug / "stages.jsonl").write_text(json.dumps({"stage": "slide-build", "calls": 1}) + "\n")
    a = tl.post(slug, root)["attempts"][0]
    assert not a["unknown"] and a["usd"]["total"] == pytest.approx(0.1, abs=0.001)


def test_the_saved_receipts_and_the_ledger_agree_on_every_picture_and_clip():
    """conservation over the project's real receipts: whatever the providers billed appears once, on one attempt"""
    runs = post_cost.receipts()
    billed = lambda r: sum(float(m.get("spend") or 0) for m in r.get("measurements") or [] if m.get("model") in tl.MEDIA)  # noqa: E731
    wrong = []
    for key in (k for k, r in runs.items() if k.rsplit(":", 1)[0] + ":2" in runs):
        a = tl.attempt(key, runs[key], tl.HERE)
        if a["usd"] and abs(a["usd"]["pictures"] + a["usd"]["video"] - billed(runs[key])) > 0.0002:
            wrong.append((key, a["usd"], billed(runs[key])))
    assert not wrong


# ---- reels on their own benchmark (Archit 2026-12-25 23:11; E-335: a finished flow reel read as needs-repair) ----

def test_a_flow_reel_is_judged_by_its_own_audit(root):
    slug = "flow-2026-12-25"
    (root / "studio/jobs").mkdir(parents=True, exist_ok=True)
    (root / "studio/jobs" / f"{slug}.json").write_text(json.dumps({"status": "done"}))
    d = root / "studio/flowviz" / slug
    d.mkdir(parents=True)
    (d / "audit.txt").write_text("PASS · flowviz · look A\n")
    assert post_cost.outcome(slug) == "publishable"
    (d / "audit.txt").write_text("FAIL · loop\n")
    assert post_cost.outcome(slug) == "needs-repair"


def test_reels_never_join_the_carousel_price_or_streak(root):
    from datetime import datetime, timezone
    got = tl.overview(root, now=datetime(2026, 12, 24, 6, tzinfo=timezone.utc))
    assert not any(p["slug"].startswith("flow-") for p in got["posts"])
    assert set(got["reels"]) == {"price", "posts"} and got["reels"]["price"]["posts"] == len(got["reels"]["posts"])
    empty = tl.reel_bench(set(), root, {})
    assert empty["price"]["posts"] == 0 and empty["price"]["per_finished"] is None
