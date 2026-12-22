"""P0-B task 1: a trial post never migrates to Sol / Claude when its provider is missing; it waits as waiting-provider."""
import json
import os
import subprocess
from pathlib import Path

import provider_ready as pr
import json as _json
from pathlib import Path as _Path
TRIAL = _json.loads((_Path(__file__).resolve().parent.parent / "studio/model-routing.json").read_text())["provider_readiness"]["hold_slugs"][0]

ROOT = Path(__file__).resolve().parent.parent


def test_trial_slug_is_held_and_others_are_not():
    assert pr.hold(TRIAL)
    assert not pr.hold("midday-2026-12-22")
    assert not pr.hold("")


def test_hold_list_includes_creative_trials():
    r = {"creative_director": {"trial_slugs": ["a"]}, "provider_readiness": {"hold_slugs": ["b"]}}
    assert pr.hold_slugs(r) == {"a", "b"}


def test_wait_blocks_the_job_with_the_reason(tmp_path, monkeypatch):
    import jobs
    saved = {}
    monkeypatch.setattr(jobs, "load", lambda i: {"id": i, "status": "open"})
    monkeypatch.setattr(jobs, "save", lambda j, msg: saved.update(j))
    monkeypatch.setattr(pr, "alert", lambda slug, why: saved.setdefault("alert", why))
    note = pr.wait(TRIAL, "DeepSeek balance $0.00 is empty")
    assert saved["status"] == "blocked" and saved["waiting"] == pr.WAITING
    assert "WAITING-PROVIDER" in saved["blocked"] and "no automatic move" in note
    assert saved["history"][-1]["stage"] == pr.WAITING


def test_every_flash_unavailable_exit_goes_through_the_hold_check():
    sh = (ROOT / "engine/planner_studio_run.sh").read_text()
    body = sh.split("unavailable() {", 1)[1]
    fn, rest = body.split("\n}\n", 1)
    assert "exit 76" in fn and "provider_ready.py hold" in fn
    assert "exit 3" not in rest, "a Flash-unavailable exit bypasses unavailable()"
    assert '[ "$rc" -eq 76 ]' in (ROOT / "engine/studio_run.sh").read_text()


def test_unavailable_on_a_trial_slug_exits_76_not_3(tmp_path):
    """run the real shell function with the wait step stubbed: trial → 76, other → 3"""
    sh = (ROOT / "engine/planner_studio_run.sh").read_text()
    fn = "unavailable() {" + sh.split("unavailable() {", 1)[1].split("\n}\n", 1)[0] + "\n}\n"
    stub = tmp_path / "engine"; stub.mkdir()
    (stub / "provider_ready.py").write_text(
        "import sys\nif sys.argv[1]=='hold': sys.exit(0 if sys.argv[2]==%r else 1)\nprint('WAITING-PROVIDER')\n" % TRIAL)
    for slug, want in ((TRIAL, 76), ("midday-2026-12-22", 3)):
        r = subprocess.run(["bash", "-c", fn + 'unavailable "no key"'], cwd=tmp_path, env={**os.environ, "SLUG": slug},
                           capture_output=True, text=True)
        assert r.returncode == want, (slug, r.stdout, r.stderr)


def test_routing_names_tomorrows_trial():
    r = json.loads((ROOT / "studio/model-routing.json").read_text())
    assert TRIAL in r["provider_readiness"]["hold_slugs"]


def test_flash_probe_stops_immediately_on_402():
    src = (ROOT / "engine/planner_studio_run.sh").read_text()
    probe = src[src.index("ok=;"):src.index('[ -n "$ok" ] || unavailable')]
    for code, calls in ((402, 1), (200, 1), (503, 5)):
        stub = f'curl() {{ echo probe >&2; echo {code}; }}\nsleep() {{ :; }}\nworkers=deepseek\n'
        result = subprocess.run(["bash", "-c", stub + probe], capture_output=True, text=True, check=True)
        assert result.stderr.splitlines() == ["probe"] * calls
