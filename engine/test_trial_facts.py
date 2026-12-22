"""2026-12-22: the one-call fact pack runs before the planner for a post whose 3_fact_pack phase is on."""
import fact_pack
import post_budget
import trial_facts


def setup(tmp_path, monkeypatch, rows, on=True):
    monkeypatch.setattr(trial_facts, "ROOT", tmp_path)
    monkeypatch.setattr(post_budget, "phase_on", lambda name, slug=None: on)
    monkeypatch.setattr(fact_pack, "candidate_urls", lambda slug, n: ["https://a", "https://b"])
    monkeypatch.setattr(fact_pack, "sources", lambda slug, urls: None)

    def draft(slug, brief=""):
        d = tmp_path / "studio/carousels" / slug
        d.mkdir(parents=True, exist_ok=True)
        (d / "facts.md").write_text("| key | fact |\n|---|---|\n| F01 | x |\n")
        return rows
    monkeypatch.setattr(fact_pack, "draft", draft)
    return tmp_path / "studio/carousels/p/notes.md"


def test_enough_ok_rows_write_notes_and_skip_the_facts_stage(tmp_path, monkeypatch):
    notes = setup(tmp_path, monkeypatch, [{"status": "OK"}] * 5 + [{"status": "HOLD"}])
    note = trial_facts.run("p")
    assert "FACTS DONE" in note and "Do not commission" in note
    assert "| F01 |" in notes.read_text()


def test_too_few_ok_rows_leave_notes_alone(tmp_path, monkeypatch):
    notes = setup(tmp_path, monkeypatch, [{"status": "OK"}] * 2)
    assert "ONE facts stage" in trial_facts.run("p") and not notes.exists()


def test_phase_off_does_nothing(tmp_path, monkeypatch):
    notes = setup(tmp_path, monkeypatch, [{"status": "OK"}] * 5, on=False)
    assert trial_facts.run("p") == "" and not notes.exists()


def test_phase_slugs_switch(monkeypatch):
    import edition_budget
    monkeypatch.setattr(edition_budget, "ECON", {"budget": {"phases": {}, "phase_slugs": {"3_fact_pack": ["x-2099-01-01"]}}})
    assert post_budget.phase_on("3_fact_pack", "x-2099-01-01")
    assert not post_budget.phase_on("2_slide_build", "x-2099-01-01")
    assert not post_budget.phase_on("3_fact_pack", "y-2099-01-01")
