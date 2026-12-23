import json
import subprocess
import sys
from datetime import datetime, timedelta
from pathlib import Path

import pytest

import flash_agent as fa
import flash_contain
import morning
import trial_start

SLUG = "premarket-2026-12-22"


def test_prepaid_intake(monkeypatch, tmp_path):
    now = datetime(2026, 12, 22, 7, tzinfo=morning.IST)
    cfg = tmp_path / "config"
    cfg.write_text(json.dumps({"feeds": list(range(4))}))
    monkeypatch.setattr(morning, "CFG", cfg)
    monkeypatch.setattr(morning, "OUT", tmp_path)
    gathers = []

    def gather(day, top):
        gathers.append(day)
        folder = tmp_path / str(day)
        folder.mkdir(exist_ok=True)
        (folder / "candidates.md").write_text("news")
        (folder / "candidates.json").write_text(json.dumps({
            "date": str(day), "gathered": now.isoformat(),
            "feed_errors": ["offline"] * len(gathers), "candidates": ["news"]}))

    monkeypatch.setattr(morning, "gather", gather)
    with pytest.raises(ValueError):
        trial_start.prepare("premarket-2026-12-21", now)
    assert "candidates.md" in trial_start.prepare(SLUG, now)
    trial_start.prepare(SLUG, now + timedelta(minutes=14))
    assert len(gathers) == 1
    with pytest.raises(ValueError, match="2 feeds"):
        trial_start.prepare(SLUG, now + timedelta(minutes=15))
    assert len(gathers) == 2


@pytest.mark.parametrize("trial,code,count", [(1, 3, 1), (1, 75, 2), (0, 1, 2)])
def test_planner_restart(trial, code, count):
    script = Path(__file__).with_name("planner_studio_run.sh").read_text()
    logic = script[script.index('  [ "$rc" -eq 75 ] && echo "Planner'):script.index('\ndone\ntail -c 400')]
    out = subprocess.check_output(["bash", "-c",
        f"trial={trial}; rc={code}; for planner in sol sonnet; do echo started;\n{logic}\ndone; echo rc=$rc"], text=True)
    assert out.count("started") == count
    if count == 1:
        assert "rc=1" in out


@pytest.mark.parametrize("trial,changing,expected", [(True, False, 2), (True, True, 3), (False, False, 3)])
@pytest.mark.parametrize("mixed", [False, True])
def test_shell_rounds(monkeypatch, tmp_path, trial, changing, expected, mixed):
    brief = tmp_path / "brief"
    brief.write_text("verify news")
    monkeypatch.setattr(sys, "argv", ["flash", "--slug", SLUG, "--stage", "facts", "--brief-file", str(brief)])
    monkeypatch.setenv("RM_FLASH_LOG", str(tmp_path / "log"))
    monkeypatch.setattr(flash_contain, "ROOT", tmp_path)
    monkeypatch.setattr(flash_contain, "applies", lambda slug: trial)
    monkeypatch.setattr(fa, "worker_route", lambda: {})
    monkeypatch.setattr(fa, "context_pack", lambda *a: "")
    monkeypatch.setattr(fa.signal, "signal", lambda *a: None)
    tools = []
    calls = iter(range(4))

    def reply(*args, **kwargs):
        i = next(calls)
        if i == (1 if mixed else 3):
            return {"content": [{"type": "text", "text": "DONE"}]}
        if mixed:
            read = {"type": "tool_use", "name": "read", "input": {"path": "news"}}
            shell = {"type": "tool_use", "name": "bash", "input": {"command": "pwd"}}
            return {"content": [dict(b, id=f"{i}-{j}") for j, b in enumerate([read, read, shell, read])]}
        return {"content": [{"type": "tool_use", "id": str(i), "name": "bash",
                             "input": {"command": "pwd", "timeout": 5+i}}]}

    def execute(name, args):
        tools.append(name)
        return str(len(tools)) if changing else "same"

    monkeypatch.setattr(fa, "run_tool", execute)
    monkeypatch.setattr(fa, "call", reply)
    with pytest.raises(SystemExit) as stop:
        fa.main()
    batch = ["read", "bash", "read"] if trial else ["read", "read", "bash", "read"]
    assert tools == (batch if mixed else ["bash"] * expected)
    assert stop.value.code == int(not mixed and expected == 2)


def test_transport_attempts(monkeypatch):
    from io import BytesIO
    from unittest.mock import Mock
    request = Mock(side_effect=[ConnectionRefusedError(), BytesIO(b'{}'), TimeoutError()])
    monkeypatch.setattr(fa.urllib.request, "urlopen", request)
    monkeypatch.setattr(fa.time, "sleep", lambda seconds: None)
    monkeypatch.setattr(fa, "REQUEST_ATTEMPTS", [0])
    assert fa.call([], "test", trial=True) == {}
    assert fa.REQUEST_ATTEMPTS == [2]
    with pytest.raises(RuntimeError, match="No automatic replay"):
        fa.call([], "test", trial=True)
    assert fa.REQUEST_ATTEMPTS == [3]


def test_leads_fresh_compact_and_only_once(tmp_path, monkeypatch):
    now = datetime(2026, 12, 22, 7, tzinfo=morning.IST)
    monkeypatch.setattr(morning, "ROOT", tmp_path)
    monkeypatch.setattr(morning, "OUT", tmp_path)
    folder = tmp_path / "2026-12-22"
    folder.mkdir()
    row = dict(headline="RBI decision", outlets=["ET"], links=["https://example.org"], summary="x"*9000)
    data = dict(date=folder.name, gathered=now.isoformat(), candidates=[row])
    path = folder / "candidates.json"
    path.write_text(json.dumps(data))
    packed = trial_start.leads(SLUG, "", now)
    assert row["headline"] in packed and "https://example.org" in packed and "summary" not in packed
    assert not trial_start.leads(SLUG, "Read RBI decision", now)
    assert not trial_start.leads(SLUG, "", now + timedelta(minutes=15))
    assert not trial_start.leads("midday-2026-12-22", "", now)
    post = tmp_path / "studio/carousels" / SLUG
    post.mkdir(parents=True)
    (post / "notes.md").write_text("already verified")
    assert not trial_start.leads(SLUG, "", now)


@pytest.mark.parametrize("trial,rc,marker,parked", [(1, 1, False, False), (1, 75, True, True), (0, 1, True, False)])
def test_quota_handoff(tmp_path, trial, rc, marker, parked):
    script = Path(__file__).with_name("planner_studio_run.sh").read_text()
    handoff = script.split("    claude-sonnet)", 1)[1].split("      # stages run", 1)[0]
    park = script[script.rindex('if [ "$rc" -eq 75 ]; then'):].split('if [ "$rc" -eq 0 ]; then', 1)[0]
    reset = tmp_path / "codex_studio_reset"
    reset.write_text("2026-12-22T02:30:00+00:00")
    code = f'trial={trial}; CLAUDE_TOKEN_A=fake; resets=("$(cat /tmp/codex_studio_reset)")\n'
    code += f'for planner in claude-sonnet; do\n{handoff}\nrc={rc}\ndone\n{park}'
    result = subprocess.run(["bash", "-uc", code.replace("/tmp/", str(tmp_path) + "/")])
    assert result.returncode == (75 if parked else 0)
    assert reset.exists() == marker
    assert (tmp_path / "planner_parked").exists() == parked


def test_prefetch_saves_texts_and_points_facts_at_them(monkeypatch, tmp_path):
    """token plan S2: article texts fetched in Python before any model; the facts brief points at the files"""
    import article
    monkeypatch.setattr(morning, "ROOT", tmp_path)
    pages = {"https://a.example/1": {"headline": "Nifty set for flat open", "paragraphs": ["GIFT Nifty 26,050."],
                                      "domain": "a.example", "published": "2026-12-22", "words": 3}}

    def read(url):
        if url not in pages:
            raise RuntimeError("403")
        return pages[url], "urllib"
    monkeypatch.setattr(article, "read", read)
    data = {"candidates": [{"links": ["https://a.example/1", "https://b.example/2"]}]}
    reg = trial_start.prefetch(SLUG, data)
    assert [r["ok"] for r in reg] == [True, False]
    assert (tmp_path / "studio/carousels" / SLUG / "sources/S01.md").read_text().startswith("# Nifty set for flat open")
    assert len(trial_start.prefetch(SLUG, data)) == 2          # fetched once per edition, never again
    note = trial_start.fetched_note(SLUG)
    assert "S01" in note and "Do not curl" in note and "S02" not in note


def test_prefetch_never_raises(monkeypatch, tmp_path):
    monkeypatch.setattr(morning, "ROOT", tmp_path)
    assert trial_start.prefetch(SLUG, {"candidates": ["news"]}) == []
    assert trial_start.fetched_note(SLUG) == ""
    assert not (tmp_path / "studio/carousels" / SLUG / "sources").exists()


def test_an_earlier_days_test_post_reads_that_days_shortlist_frozen(monkeypatch, tmp_path):
    """test 21 (premarket-2026-12-18-v2, run on 23 Dec): never gather tonight's news under 18 Dec (E-167)"""
    monkeypatch.setattr(morning, "OUT", tmp_path)
    monkeypatch.setattr(morning, "ROOT", tmp_path)
    monkeypatch.setattr(morning, "gather", lambda *a: pytest.fail("no gather for an earlier day"))
    monkeypatch.setattr(trial_start, "prefetch", lambda slug, data: [{"ok": True}])
    now = datetime(2026, 12, 23, 23, tzinfo=morning.IST)
    with pytest.raises(ValueError, match="no saved shortlist"):
        trial_start.prepare("premarket-2026-12-18-v2", now)
    (tmp_path / "2026-12-18").mkdir()
    (tmp_path / "2026-12-18/candidates.json").write_text(json.dumps({"date": "2026-12-18", "gathered": "2026-12-18T06:40:00+05:30",
                                                                    "candidates": [{"headline": "x", "links": []}]}))
    note = trial_start.prepare("premarket-2026-12-18-v2", now)
    assert "frozen" in note and "never a later figure" in note
    with pytest.raises(ValueError, match="differs"):
        trial_start.prepare("premarket-2026-12-25", now)                  # a later day is never built early
