"""Codex login persistence (engine/codex_auth.sh) and the login-expired reading (E-111)."""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))
import provider_usage  # noqa: E402


def sh(script, temp, auth):
    env = {**os.environ, "RUNNER_TEMP": temp, "CODEX_AUTH_JSON": auth, "T": temp}
    env.pop("RM_SECRETS_TOKEN", None)
    return subprocess.run(["bash", "-c", "source engine/codex_auth.sh; " + script], cwd=ROOT, env=env,
                          capture_output=True, text=True, check=True).stdout


class CodexAuthTests(unittest.TestCase):
    def test_refreshed_login_is_kept_and_reused(self):
        old = json.dumps({"tokens": {"access_token": "a1", "refresh_token": "r1"}})
        new = {"tokens": {"access_token": "a2", "refresh_token": "r2"}}
        with tempfile.TemporaryDirectory() as temp:
            sh('mkdir -p "$T/h"; codex_auth_write "$T/h"; codex_auth_keep "$T/h"', temp, old)
            self.assertFalse((Path(temp) / "codex-auth-out.json").exists())      # unchanged login: nothing to save
            sh('printf %s \'' + json.dumps(new) + '\' > "$T/h/auth.json"; codex_auth_keep "$T/h"', temp, old)
            out = Path(temp) / "codex-auth-out.json"
            self.assertEqual(json.loads(out.read_text()), new)
            self.assertEqual(out.stat().st_mode & 0o777, 0o600)
            sh('mkdir -p "$T/h2"; codex_auth_write "$T/h2"', temp, old)            # a later run in the job uses it
            self.assertEqual(json.loads((Path(temp) / "h2/auth.json").read_text()), new)
            sh('GITHUB_REPOSITORY=x/y codex_auth_save || true', temp, old)                # no token: warns, never leaves it on disk
            self.assertFalse(out.exists())

    def test_login_without_refresh_token_is_not_saved(self):
        with tempfile.TemporaryDirectory() as temp:
            sh('mkdir -p "$T/h"; codex_auth_write "$T/h"; '
               'printf %s \'{"tokens":{"access_token":"a2","refresh_token":""}}\' > "$T/h/auth.json"; codex_auth_keep "$T/h"',
               temp, json.dumps({"tokens": {"access_token": "a1", "refresh_token": "r1"}}))
            self.assertFalse((Path(temp) / "codex-auth-out.json").exists())

    def test_dead_login_reads_as_login_reason(self):
        original = provider_usage.codex_usage
        try:
            provider_usage.codex_usage = lambda access_only=False: (_ for _ in ()).throw(
                ValueError("stored Codex login needs renewal"))
            snap = provider_usage.usage_snapshot("codex")
            self.assertEqual((snap.get("unavailable"), snap.get("reason")), (True, "login"))
            provider_usage.codex_usage = lambda access_only=False: (_ for _ in ()).throw(ValueError("Codex app-server closed"))
            self.assertNotIn("reason", provider_usage.usage_snapshot("codex"))
        finally:
            provider_usage.codex_usage = original


if __name__ == "__main__":
    unittest.main()
