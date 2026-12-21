"""Exercise scheduled handoffs without dispatching, generating art or writing to real queues."""

import io
import os
import sys
from datetime import datetime, timedelta
from types import SimpleNamespace
from unittest.mock import patch
from urllib.error import HTTPError

import build_now
import edition
import edition_budget
import grammar
import provider_usage
import schedule
import seedream
import studio_prompt


def test_morning_queue(tmp_path, monkeypatch):
    monkeypatch.setattr(schedule, "RUNS", tmp_path / "runs")
    monkeypatch.setattr(build_now, "Q", tmp_path / "studio/schedule/build")
    (tmp_path / "engine").symlink_to(studio_prompt.ROOT / "engine")
    monkeypatch.setattr(studio_prompt, "ROOT", tmp_path)
    monkeypatch.setattr(edition_budget, "ROOT", tmp_path)  # Ignore published editions on fixture dates.
    for day in ("2026-12-15", "2026-12-16"):
        slots = set()
        for run in sorted(schedule.recurring(), key=lambda r: r["at"]):
            at = datetime.fromisoformat(
                day + "T" + run["at"] + ":00+05:30"
            ) + timedelta(minutes=3)
            iid = day + "-" + run["id"]

            def queued():
                return any(row[1] == iid for row in schedule.due(at, "github"))

            assert queued()
            slug = schedule.start(iid)
            assert not queued()
            kind = run["kind"]
            build_now.request(slug, kind, item=iid, by="scheduler")
            (req,) = build_now.Q.glob("build-????????-??????-" + slug + ".json")
            with patch.dict(os.environ, REQ=req.stem, KIND=kind, SLUG=slug, ITEM=iid):
                prompt = studio_prompt.build("/dev/null", "planner")
            assert slug in prompt and "{{SLUG}}" not in prompt
            if kind not in ("menu", "flowviz"):
                assert edition.applies(slug, {}) and grammar.applies(slug, {})
                assert edition_budget.family(slug, kind) == edition.format_for(slug, {})
                assert f"edition.py {slug} --draft" in prompt and "--bars" in prompt
            slots.add(run["id"])
        # every slot switched on in recurring.json was queued and prompted; the switches are the editor's (RM Inbox), so the
        # set follows them (21 Dec: post-market and both deep dives switched off) instead of a fixed list
        assert slots == {r["id"] for r in schedule.recurring()}
        assert slots <= {"premarket", "postmarket", "midday", "evening", "midday-menu", "evening-menu", "flowviz"}


def test_wallet(monkeypatch):
    monkeypatch.setenv("BYTEPLUS_ACCESS_KEY_ID", "")
    assert provider_usage.usage_snapshot("byteplus")["reason"] == "setup"
    monkeypatch.setenv("BYTEPLUS_ACCESS_KEY_ID", "fixture")
    monkeypatch.setenv("BYTEPLUS_SECRET_ACCESS_KEY", "fixture")
    data = SimpleNamespace(
        currency="USD", available_balance="0.00", cash_balance="12", account_id=123
    )
    api = SimpleNamespace(query_balance_acct=lambda _: data)
    monkeypatch.setitem(
        sys.modules,
        "byteplussdkbilling",
        SimpleNamespace(BILLINGApi=lambda _: api, QueryBalanceAcctRequest=dict),
    )
    monkeypatch.setitem(
        sys.modules,
        "byteplussdkcore",
        SimpleNamespace(Configuration=SimpleNamespace, ApiClient=lambda c: c),
    )
    assert provider_usage.byteplus_balance() == {
        "balance": {"currency": "USD", "total": "0.00"}
    }
    data.available_balance = "NaN"
    assert provider_usage.byteplus_balance()["unavailable"]
    with patch.object(
        provider_usage,
        "deepseek_request",
        return_value={"balance_infos": [{"currency": "USD", "total_balance": "1.05"}]},
    ):
        assert provider_usage.usage_snapshot("deepseek")["balance"]["total"] == "1.05"


def test_art_denial():
    error = HTTPError(
        "fixture",
        403,
        "",
        {},
        io.BytesIO(b'{"error":{"code":"InsufficientBalance","message":"private"}}'),
    )
    with patch.object(seedream, "urlopen", side_effect=error):
        try:
            seedream.request_image("fixture", {})
        except seedream.AccessDenied as exc:
            assert "billing" in str(exc) and "private" not in str(exc)
        else:
            raise AssertionError("expected a hard denial")


def test_midday_stock_budget(tmp_path, monkeypatch):
    monkeypatch.setattr(edition_budget, "ROOT", tmp_path)
    slug = "midday-2026-12-15"
    folder = tmp_path / "studio/carousels" / slug
    folder.mkdir(parents=True)
    (folder / "carousel.json").write_text('{"edition":"stock"}')
    assert edition_budget.family(slug, "carousel") == edition.format_for(slug, {"edition": "stock"}) == "stock"
