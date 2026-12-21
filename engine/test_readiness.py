"""P1: the 06:45 readiness report — zero model calls, honest classification."""
import readiness

PROV = {"deepseek": {"key": True, "ok": False, "note": "DeepSeek balance $0.00 is empty"}, "claude": {"tokens": ["CLAUDE_TOKEN_A"]},
        "codex": {"login": True}}
MKT = {"ok": True, "session": "2026-12-21", "mode": "observe", "closes": {"Nifty 50": {"close": "1", "change": "+0%", "date": "x"}}}


def test_trial_slug_report_is_partial_while_structured_phases_are_off():
    r = readiness.report("premarket-2026-12-22", "premarket", providers=PROV, market=MKT)
    assert r["model_calls"] == 0
    assert all(r["deployed"].values())
    assert r["switches"]["provider hold (no migration)"] and r["switches"]["DeepSeek containment"]
    assert r["classification"] == "partial optimisation trial" and any("2_slide_build" in x for x in r["not_active"])
    assert r["routing"]["on_provider_missing"].startswith("waiting-provider")
    assert any("DeepSeek" in w for w in r["warnings"])
    md = readiness.markdown(r)
    assert "partial optimisation trial" in md and "Legacy paths still enabled" in md


def test_non_trial_slug_shows_the_legacy_handoff():
    r = readiness.report("midday-2026-12-22", "midday", providers=PROV, market={"ok": None})
    assert r["routing"]["on_provider_missing"].startswith("Sol coordinator")
    assert any("poster-artist" in x for x in r["legacy_paths"])
