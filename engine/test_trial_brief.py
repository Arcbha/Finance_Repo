import json
import studio_prompt as sp
import studio_models


def test_trial_brief_scope(tmp_path, monkeypatch):
    slug = "premarket-2026-12-22"
    original = (sp.ROOT / "engine/prompts/build-now.md").read_text()
    (tmp_path / "engine/prompts").mkdir(parents=True)
    (tmp_path / "engine/prompts/build-now.md").write_text(original)
    folder = tmp_path / "studio/schedule/build"
    folder.mkdir(parents=True)
    monkeypatch.setattr(sp, "ROOT", tmp_path)
    monkeypatch.setattr(studio_models, "role_definitions", lambda: {})
    monkeypatch.setattr(studio_models, "role_matrix", lambda _: {})
    config = {role: {"trial_slugs": [slug]} for role in ("editorial_coordinator", "creative_director")}
    monkeypatch.setattr(studio_models, "routing", lambda: config)
    monkeypatch.setenv("REQ", "check")
    monkeypatch.setenv("SLUG", slug)
    note = "Deep dives (studio/schedule/DEEPDIVE.md — preserve me"
    monkeypatch.setenv("NOTE", note)

    def build(kind):
        (folder / "check.json").write_text(json.dumps(dict(kind=kind, slug=slug)))
        return sp.build(None, "planner")

    trial = build("premarket")
    assert note in trial and "Study (kind" not in trial
    assert "Target 12–18" not in trial and "--draft" not in trial
    for mandatory in ("Pre- / post-market", "Scheduled run", "Cover option", "Live bar", "FINANCIAL",
                      "engine/cold_read.py", "engine/preflight.py", "Done = audit PASS", "engine/editorial_coordinator.py"):
        assert mandatory in trial
    assert "Study (kind" in build("revise")
    config["creative_director"]["trial_slugs"] = []
    old = build("premarket")
    assert "--draft" in old and "Study (kind" in old
    assert len(trial) < 0.85 * len(old)
