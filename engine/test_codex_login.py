"""E-617: the Codex login looks after itself. Made-up logins and a made-up GitHub; no real one is read, printed or sent anywhere."""
import base64
import json
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))
import codex_login as cl  # noqa: E402

NOW = datetime(2026, 12, 29, 12, tzinfo=timezone.utc)


def jwt(days):
    return "h." + base64.urlsafe_b64encode(json.dumps({"exp": int((NOW + timedelta(days=days)).timestamp())}).encode()).decode().rstrip("=") + ".s"


def auth(left=9, age=1, refresh="r"):
    return json.dumps({"tokens": {"access_token": jwt(left), "refresh_token": refresh}, "last_refresh": (NOW - timedelta(days=age)).isoformat().replace("+00:00", "Z")})


@pytest.mark.parametrize("text,state", [("", "missing"), ("{", "invalid"), ("[]", "invalid"), ('{"tokens": {}}', "invalid"), (auth(), "ok"), (auth(left=3), "due"), (auth(age=7), "due"),
                                        (auth(left=-1), "due"), (auth(left=-1, refresh=""), "expired"), (auth(left=2, refresh=""), "ok")])
def test_a_login_is_judged_by_its_dates(text, state):
    assert cl.login(text, NOW)["state"] == state


def github(code=200, stored="2026-12-20T10:00:00Z", ends=None):
    return lambda path, token: (code, {"github-authentication-token-expiration": ends} if ends else {}, {"updated_at": stored} if code == 200 else {})


def test_the_saving_tokens_own_end_is_announced_three_weeks_early():
    assert cl.saver("", "a/b")["state"] == "no-token"
    assert cl.saver("t", "a/b", NOW, github(401))["state"] == cl.saver("t", "a/b", NOW, github(403))["state"] == "token-refused"
    assert cl.saver("t", "a/b", NOW, github(502))["state"] == "unknown"                  # GitHub's own trouble is not a dead token
    assert cl.saver("t", "a/b", NOW, github(ends="2027-01-10 10:00:00 UTC"))["state"] == "ends-soon"
    assert cl.saver("t", "a/b", NOW, github(ends="2027-06-10 10:00:00 +0530"))["state"] == "ok"
    got = cl.health(auth(), "t", "a/b", NOW, github(ends="2027-01-10 10:00:00 UTC"))
    assert got["level"] == "warn" and "ends soon" in got["note"]
    assert cl.health("", "t", "a/b", NOW, github())["level"] == "stop" and cl.health(auth(), "t", "a/b", NOW, github())["level"] == "ok"


@pytest.mark.parametrize("said,kind", [("HTTP 401 Unauthorized", "login"), ("refresh_token_reused", "login"), ("You've hit your usage limit", "limit"), ("429 Too Many Requests", "limit"),
                                       ("HTTP Error 500: Internal Server Error", "outage"), ("stream disconnected before completion", "outage"), ("the headline is too long", "other")])
def test_a_dead_login_a_limit_and_an_outage_are_three_things(said, kind):
    assert cl.classify(said) == kind


def test_a_save_is_read_back_retried_and_never_covers_a_newer_login(tmp_path):
    f = tmp_path / "a.json"
    f.write_text("{}")
    state = {"stored": "2026-12-20T10:00:00Z", "tries": 0}
    get = lambda p, t: (200, {}, {"updated_at": state["stored"]})  # noqa: E731

    def put(path, token, repo, after=2):
        state["tries"] += 1
        if state["tries"] >= after:
            state["stored"] = "2026-12-29T12:00:05Z"
            return True
        return False
    assert cl.save(f, "t", "a/b", NOW, get, put, lambda s: None) == "saved" and state["tries"] == 2
    state["tries"] = 0                                                      # stored at 12:00:05, after this job began: a person's or another run's
    assert cl.save(f, "t", "a/b", NOW, get, put, lambda s: None) == "newer-stored" and state["tries"] == 0
    assert cl.save(f, "", "a/b", NOW, get, put, lambda s: None) == "no-token"
    assert cl.save(f, "t", "a/b", NOW, github(403), put, lambda s: None) == "token-refused"
    assert cl.save(f, "t", "a/b", NOW, github(), lambda *a: False, lambda s: None) == "failed"


FAKE = r'''
import json, sys, pathlib, os
home = pathlib.Path(os.environ["CODEX_HOME"])
assert "RM_SECRETS_TOKEN" not in os.environ and "CODEX_AUTH_JSON" not in os.environ
for line in sys.stdin:
    m = json.loads(line)
    if m.get("method") == "account/read":
        assert m["params"] == {"refreshToken": True}
        how = sys.argv[1]
        if how == "new":
            a = json.loads((home / "auth.json").read_text()); a["tokens"] = {"access_token": "h.e30.new", "refresh_token": "r2"}
            (home / "auth.json").write_text(json.dumps(a))
        print(json.dumps({"id": 2, **({"error": {"message": how}} if how != "new" else {"result": {}})}), flush=True)
'''


@pytest.mark.parametrize("how,got", [("new", "renewed"), ("401 refresh_token_reused", "refused"), ("503 service unavailable", "outage")])
def test_codex_renews_its_own_login(tmp_path, monkeypatch, how, got):
    (tmp_path / "auth.json").write_text(auth())
    (tmp_path / "fake.py").write_text(FAKE)
    monkeypatch.setenv("RM_SECRETS_TOKEN", "never-passed-on")
    monkeypatch.setenv("CODEX_AUTH_JSON", "never-passed-on")
    assert cl.renew(tmp_path, (sys.executable, str(tmp_path / "fake.py"), how), wait=20) == got


def test_nothing_is_renewed_where_it_could_not_be_saved(tmp_path, monkeypatch, capsys):
    (tmp_path / "auth.json").write_text(auth(left=-1))
    monkeypatch.setenv("CODEX_HOME", str(tmp_path))
    monkeypatch.delenv("CODEX_AUTH_JSON", raising=False)
    monkeypatch.setenv("RM_CAN_SAVE", "false")
    monkeypatch.setattr(cl, "renew", lambda *a: pytest.fail("renewed"))
    assert cl.main(["renew"]) == 0 and "could not be saved" in capsys.readouterr().out


def test_the_reading_carries_the_state_and_no_value(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("RUNNER_TEMP", str(tmp_path))
    monkeypatch.setenv("GITHUB_OUTPUT", str(tmp_path / "out"))
    monkeypatch.setenv("CODEX_AUTH_JSON", json.dumps({"tokens": {"access_token": ".".join(("h", "e30", "SECRETVALUE")), "refresh_token": "SECRETVALUE2"}}))
    monkeypatch.setenv("RM_SECRETS_TOKEN", "SECRETVALUE3")
    monkeypatch.setattr(cl, "ask", github())
    monkeypatch.setattr(cl.health, "__defaults__", (None, github(), None))
    f = tmp_path / "codex-usage.json"
    f.write_text(json.dumps({"windows": [{"left": 80}]}))
    assert cl.main(["health", str(f)]) == 0
    row = json.loads(f.read_text())
    assert row["login"]["level"] == "ok" and row["windows"] and "available=true" in (tmp_path / "out").read_text()
    (tmp_path / "codex-login-state.json").write_text(json.dumps({"result": "renewed", "login": {"state": "ok"}}))
    (tmp_path / "codex-login-saved.json").write_text(json.dumps({"result": "failed"}))
    cl.main(["health", str(f)])
    row = json.loads(f.read_text())
    assert row["login"]["level"] == "stop" and row["reason"] == "login"          # said on the day it happens
    (tmp_path / "codex-login-saved.json").write_text(json.dumps({"result": "saved"}))
    cl.main(["health", str(f)])
    assert json.loads(f.read_text())["login"]["level"] == "ok"
    assert "SECRETVALUE" not in f.read_text() + capsys.readouterr().out


def test_an_app_signs_its_own_pass_and_asks_for_secrets_alone(tmp_path):
    key = subprocess.run(["openssl", "genrsa", "2048"], capture_output=True, text=True).stdout
    (tmp_path / "k.pem").write_text(key)
    pub = subprocess.run(["openssl", "rsa", "-in", str(tmp_path / "k.pem"), "-pubout"], capture_output=True, text=True).stdout
    (tmp_path / "p.pem").write_text(pub)
    head, body, sign = cl.app_jwt("123", key).split(".")
    (tmp_path / "s").write_bytes(base64.urlsafe_b64decode(sign + "=="))
    ok = subprocess.run(["openssl", "dgst", "-sha256", "-verify", str(tmp_path / "p.pem"), "-signature", str(tmp_path / "s")], input=f"{head}.{body}".encode(), capture_output=True)
    assert ok.returncode == 0 and json.loads(base64.urlsafe_b64decode(body + "=="))["iss"] == "123"
    asked = []

    def send(path, token, payload=None):
        asked.append((path, payload))
        return {"id": 7} if path.endswith("/installation") else {"token": "short-lived"}
    assert cl.app_token("123", key, "a/b", send) == "short-lived" and asked[1] == ("/app/installations/7/access_tokens", {"repositories": ["b"], "permissions": {"secrets": "write"}})
    env = {"RM_APP_ID": "1", "RM_APP_KEY": "k", "RM_SECRETS_TOKEN": "old", "GITHUB_REPOSITORY": "a/b"}
    assert cl.saving_token(env, lambda *a: "new") == "new" and cl.saving_token(env, lambda *a: "") == "old" and cl.saving_token({}, None) == ""


def test_every_job_that_holds_the_login_stands_in_one_line_and_can_save():
    import yaml
    for f in sorted((ROOT / ".github/workflows").glob("*.yml")):
        flow = yaml.safe_load(f.read_text())
        for name, job in (flow.get("jobs") or {}).items():
            holds = [s for s in job.get("steps") or [] if "secrets.CODEX_AUTH_JSON }}" in json.dumps(s.get("env") or {}) or "secrets.CODEX_AUTH_JSON ||" in json.dumps(s.get("env") or {})]
            if not holds or f.name == "readiness.yml":                 # reads its state, runs no Codex
                continue
            line = job.get("concurrency") or flow.get("concurrency") or {}
            assert "rm-codex-account" in str(line.get("group")) and line.get("queue") == "max", f"{f.name}/{name}"
            if "self-hosted" in str(job.get("runs-on")):            # keeps its login on its own disk
                continue
            assert any("codex_auth.sh save" in str(s.get("run")) and "always()" in str(s.get("if")) for s in job["steps"]), f"{f.name}/{name}"
    assert yaml.safe_load((ROOT / ".github/workflows/usage.yml").read_text())["concurrency"]["cancel-in-progress"] is False


def test_readiness_says_a_dead_login_before_the_morning_post(monkeypatch):
    import provider_ready
    monkeypatch.setenv("RM_CODEX_CONFIGURED", "true")
    monkeypatch.setenv("RM_CODEX_LOGIN", "expired")
    monkeypatch.delenv("DEEPSEEK_API_KEY", raising=False)
    assert provider_ready.status()["codex"]["login"] is False
    monkeypatch.setenv("RM_CODEX_LOGIN", "due")
    assert provider_ready.status()["codex"]["login"] is True
