"""P1: the 06:45 readiness report — zero model calls, honest classification."""
import readiness
import json as _json
from pathlib import Path as _Path
TRIAL = _json.loads((_Path(__file__).resolve().parent.parent / "studio/model-routing.json").read_text())["provider_readiness"]["hold_slugs"][0]

PROV = {"deepseek": {"key": True, "ok": False, "note": "DeepSeek balance $0.00 is empty"}, "claude": {"tokens": ["CLAUDE_TOKEN_A"]},
        "codex": {"login": True}}
MKT = {"ok": True, "session": "2026-12-21", "mode": "observe", "closes": {"Nifty 50": {"close": "1", "change": "+0%", "date": "x"}}}


def test_a_post_on_the_code_path_reads_as_optimised():
    """the phases are read with the post's name: a controller post used to be called partial because the general switch was off"""
    r = readiness.report(TRIAL, "premarket", providers=PROV, market=MKT)
    assert r["model_calls"] == 0
    assert all(r["deployed"].values())
    assert r["switches"]["provider hold (no migration)"] and r["switches"]["DeepSeek containment"]
    assert r["classification"] == "optimised trial" and r["not_active"] == [] and r["route"]["path"] == "code"
    assert r["routing"]["on_provider_missing"].startswith("waiting-provider")
    assert any("DeepSeek" in w for w in r["warnings"])
    assert "## Who makes each stage" in readiness.markdown(r)


def test_a_premarket_post_left_on_the_old_path_is_an_alert():
    """premarket-2026-12-24 was in one switch list only (2026-12-23)"""
    r = readiness.report("premarket-2099-01-05", "premarket", providers=PROV, market=MKT)
    assert r["classification"] == "partial optimisation trial"
    assert any(w.startswith("route: 17 of 17 stages run on the old planner path") for w in r["warnings"])


def test_non_trial_slug_shows_the_legacy_handoff():
    r = readiness.report("midday-2026-12-22", "midday", providers=PROV, market={"ok": None})
    assert r["routing"]["on_provider_missing"].startswith("Sol coordinator")
    assert any("poster-artist" in x for x in r["legacy_paths"])


def test_provider_presence_and_low_balance(monkeypatch):
    import provider_ready
    monkeypatch.delenv("DEEPSEEK_API_KEY", raising=False)
    monkeypatch.setenv("RM_CLAUDE_CONFIGURED", "true")
    monkeypatch.setenv("RM_CODEX_CONFIGURED", "true")
    providers = provider_ready.status()
    assert providers["claude"]["tokens"] and providers["codex"]["login"]
    providers["deepseek"] = dict(key=True, ok=True, note="balance low")
    result = readiness.report(TRIAL, "premarket", providers=providers, market=MKT)
    assert result["warnings"] == ["DeepSeek: balance low"]
