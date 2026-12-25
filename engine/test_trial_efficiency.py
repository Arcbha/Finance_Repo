from unittest.mock import patch
import cold_read as cr
import creative_director as cd
import editorial_coordinator as ec
import flash_agent as fa
import step_result
import studio_role
import pytest


@pytest.mark.parametrize("stage", ["render", "cover-render", "layout", "slide-3-spacing", "export", "fix-contrast"])
def test_trial_mechanical_no_reasoning(stage):
    assert not fa.reason_for_stage(stage, True)
    assert fa.reason_for_stage(stage, False)


@pytest.mark.parametrize("stage", ["facts", "cover", "slides", "verify", "layout-copy", "research", "fix", "selection"])
def test_keep_reasoning_for_judgment(stage):
    assert fa.reason_for_stage(stage, True)


@pytest.mark.parametrize("financial", [True, False])
def test_review_requires_financial_and_freshness_inputs(tmp_path, financial, monkeypatch):
    monkeypatch.setenv("RM_STUDIO_ROLE_SOCKET", "unused")
    with patch.object(cr, "combined", return_value=True), patch.object(cr, "folder", return_value=tmp_path), \
         patch.object(cr, "audit_gate", return_value=[]), patch.object(step_result, "record"), \
         patch.object(cr, "money_gate", return_value=["unsupported"] if financial else []), \
         patch.object(cr, "brief", return_value="reader only") as brief, patch.object(studio_role, "call_role_server") as send:
        assert cr.run("p") == 4
        send.assert_not_called()
        if financial:
            brief.assert_not_called()


def test_empty_opus_reply_does_not_trigger_blind_repair():
    with patch.object(cd, "brief", return_value=("brief", ["a.jpg"])), patch.object(cd, "call", return_value=" ") as ask:
        _, issues, calls, _ = cd.direct("p", write=False, context="bench")
        assert calls == ask.call_count == 1 and issues


def test_failed_last_attempt_cannot_restart_on_sonnet():
    cfg = dict(order=["sol", "claude-sonnet"], max_calls=1)
    with patch.object(ec, "config", return_value=cfg), patch.object(ec, "prompt_for", return_value="test"), \
         patch.object(ec, "call", side_effect=RuntimeError("limit")) as ask:
        _, problems, calls, _ = ec.plan_post("p", write=False, context="bench")
        assert calls == ask.call_count == 1 and problems


def test_planning_reuse_is_exact_and_revalidated(tmp_path, monkeypatch):
    import preflight
    slug = "premarket-2026-12-22"
    d = tmp_path / "studio/carousels" / slug
    d.mkdir(parents=True)
    (d / "notes.md").write_text("facts")
    (d / "carousel.json").write_text("{}")
    monkeypatch.setattr(ec, "ROOT", tmp_path)
    monkeypatch.setattr(ec, "config", lambda: {"trial_slugs": [slug]})
    with patch.object(ec, "plan_post", return_value=({"ok": True}, [], 1, [])) as buy, \
         patch.object(ec, "prompt_for", return_value="rules") as prompt, \
         patch.object(preflight, "check", return_value={}) as check, patch.object(step_result, "record") as record:
        assert ec.production_plan(slug) == ([], 1)
        assert ec.production_plan(slug) == ([], 0)
        assert record.call_args.args[1].status == "skipped"
        assert buy.call_count == 1
        for f in ("notes.md", "carousel.json"):
            (d / f).write_text('{"title": "changed"}')
            assert ec.production_plan(slug) == ([], 1)
        prompt.return_value = "new rules"
        assert ec.production_plan(slug) == ([], 1)
        assert ec.production_plan(slug, force=True) == ([], 1)
        check.return_value = {"financial": ["bad figure"]}
        buy.return_value = (None, ["bad"], 1, [])
        assert ec.production_plan(slug) == (["bad"], 1)
        assert not (d / "coordinator-pass.sha256").exists()
