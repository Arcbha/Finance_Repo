"""token plan S7: the combined review follows the per-post phase switch (phase_slugs) as well as the global one"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))
import cold_read  # noqa: E402
import post_budget  # noqa: E402


def test_phase_slug_turns_combined_on(monkeypatch):
    monkeypatch.delenv("RM_BLIND_REVIEW", raising=False)
    seen = []
    monkeypatch.setattr(post_budget, "phase_on", lambda name, slug=None: seen.append((name, slug)) or slug == "evening-2026-12-22")
    assert cold_read.combined("evening-2026-12-22")
    assert ("7_blind_review", "evening-2026-12-22") in seen


def test_routing_lists_tonight_and_tomorrow():
    r = json.loads((Path(__file__).resolve().parents[1] / "studio/model-routing.json").read_text())
    slugs = r["primary"]["economics"]["budget"]["phase_slugs"]["7_blind_review"]
    assert "evening-2026-12-22" in slugs and "postmarket-2026-12-23" in slugs


def test_env_override_still_wins(monkeypatch):
    monkeypatch.setenv("RM_BLIND_REVIEW", "0")
    assert not cold_read.combined("evening-2026-12-22")
