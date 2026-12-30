"""Dispatch the Claude roles (Opus artist/colorist, Sonnet words, Haiku workers) and DeepSeek roles without passing provider
secrets to the coordinator. `worker` runs one build stage on Claude Haiku (editor 2026-12-17: "Whatever Deepseek was doing get it
done via Haiku"): engine/flash_agent.py sends it, claude_run.sh gives it account failover."""
import argparse
from datetime import datetime, timedelta, timezone
import json
import os
from pathlib import Path
import re
import socket
import socketserver
import subprocess
import sys
import tempfile
import traceback
import urllib.error

import seedance
import seedream
import spend_guard

from studio_builder import run_builder
from carousel_usage import cli_codex_turn, deepseek_measurement, record_codex_turn, token_count
from provider_usage import usage_snapshot
from studio_models import CODEX_LIMIT, ROOT, allowed_models, codex_retry_at, role_definitions, role_matrix

CLAUDE_SECRETS = ("OAUTH_SECRET", "KEY_SECRET", "CLAUDE_TOKEN_A", "CLAUDE_TOKEN_B")
CREDENTIALS = (*CLAUDE_SECRETS, "DEEPSEEK_API_KEY", "CLAUDE_CODE_OAUTH_TOKEN",
               "ANTHROPIC_API_KEY", "GH_TOKEN", "GITHUB_TOKEN", "CODEX_AUTH_JSON", "OPENAI_API_KEY", "SEEDANCE_API_KEYS")
MAX_REQUEST = 72_000
WORKER_BRIEF = 60_000        # a worker stage: system rules + role playbook + context pack + brief
WORKER_BUDGET_S = 1650      # under the planner's 30-min Bash timeout, so a stage reports instead of being killed
CAROUSEL_KINDS = {"carousel", "premarket", "postmarket", "midday", "evening"}
CAROUSEL_COVER = """
Lead the cover and downstream visual strategy. Write studio/carousels/<slug>/cover-strategy.md
with two distinct cover briefs (a and c), reference image paths, and a brief per proposed slide.
Describe each image's subject, framing, medium, light, texture, motifs and negative space for copy.
Choose the shared palette as colorist and write the two existing color.json files.
Return the strategy to Sol. Stop before generating or editing pixels, laying out the poster, rendering
options or building any slide. Sol generates every new artwork with Seedream and renders the pages.
"""



def codex_login(env):
    """the newest Codex login this job holds, for the Sol coordinator call (its refresh token is dropped by the caller).
    2026-12-22 test build: the role server starts before the planner, so CODEX_HOME was unset and every Sol plan call fell to
    Sonnet. Order: CODEX_HOME, the planner's live home (engine/codex_run.sh writes its path), a login refreshed earlier in the
    job, the CODEX_AUTH_JSON secret."""
    tmp = Path(env.get("RUNNER_TEMP") or os.environ.get("RUNNER_TEMP") or "/tmp")
    cands = []
    if env.get("CODEX_HOME"):
        cands.append(Path(env["CODEX_HOME"]) / "auth.json")
    try:
        cands.append(Path((tmp / "codex-live-home").read_text().strip()) / "auth.json")
    except OSError:
        pass
    cands.append(tmp / "codex-auth-out.json")
    texts = []
    for p in cands:
        try:
            texts.append(p.read_text())
        except OSError:
            pass
    secret = env.get("CODEX_AUTH_JSON") or os.environ.get("CODEX_AUTH_JSON")
    if secret:
        texts.append(secret)
    for t in texts:
        try:
            auth = json.loads(t)
        except ValueError:
            continue
        if isinstance(auth, dict) and (auth.get("tokens") or {}).get("access_token"):
            return auth
    return None

class RoleFailure(Exception):
    def __init__(self, message, retry_at=None, provider=None):
        super().__init__(message)
        self.retry_at = retry_at
        self.provider = provider


def opus_retry_at(credentials):
    from accounts import _readings, load, until

    now = datetime.now(timezone.utc)
    readings = _readings()
    account_state = load()["accounts"]
    wired = {"main": credentials.get("OAUTH_SECRET") or credentials.get("KEY_SECRET"),
             "A": credentials.get("CLAUDE_TOKEN_A"), "B": credentials.get("CLAUDE_TOKEN_B")}
    candidates = []
    for label, token in wired.items():
        state = account_state.get(label, {})
        if not token or state.get("bad_token_at"):
            continue
        resets = [until(state) or now]
        for name in ("weekly", "session"):
            window = readings.get(label, {}).get(name) or {}
            if window.get("left") == 0 and window.get("resets_at"):
                resets.append(datetime.fromisoformat(window["resets_at"]) + timedelta(minutes=2))
        retry = max(resets)
        if retry > now:
            candidates.append(retry)
    return min(candidates, default=now + timedelta(hours=1)).isoformat()


def opus_dominant(used):
    """True when Opus did the work. Claude Code adds small helper models (page summaries, titles) to modelUsage; they are not a
    substitution (2026-12-04: postmarket-2026-12-04 ran 30 min / 32 % of a session on Opus and was thrown away for one helper model).
    Opus must carry at least 90 % of the spend (cost, else tokens)."""
    if not used:
        return True
    keys = ("inputTokens", "outputTokens", "cacheReadInputTokens", "cacheCreationInputTokens")
    cost = all(isinstance(row.get("costUSD"), (int, float)) and row["costUSD"] > 0 for row in used.values())
    weight = {name: row["costUSD"] if cost else sum(int(row.get(key) or 0) for key in keys) for name, row in used.items()}
    total = sum(weight.values())
    return total > 0 and sum(w for name, w in weight.items() if "opus" in name.lower()) >= 0.9 * total


def family_dominant(used, family):
    """opus_dominant for any Claude family (the words roles run on Sonnet, editor 2026-12-09)"""
    if family == "opus":
        return opus_dominant(used)
    if not used:
        return True
    keys = ("inputTokens", "outputTokens", "cacheReadInputTokens", "cacheCreationInputTokens")
    weight = {name: sum(int(row.get(key) or 0) for key in keys) for name, row in used.items()}
    total = sum(weight.values())
    return total > 0 and sum(w for name, w in weight.items() if family in name.lower()) >= 0.9 * total


ROLE_TOOLS = ["Read", "Write", "Edit", "Glob", "Grep", "WebFetch", "WebSearch",
              "Bash(python3:*)", "Bash(python:*)", "Bash(ls:*)", "Bash(cat:*)", "Bash(curl:*)",
              "Bash(mkdir:*)", "Bash(cp:*)", "Bash(mv:*)", "Bash(ffmpeg:*)"]
# a build worker needs the shell the DeepSeek worker had (render, audit, jobs.py, rg, head, sed …); the role server keeps every
# provider key out of its environment except the Claude token claude_run.sh hands to the CLI, exactly as for the Opus roles
WORKER_TOOLS = ["Read", "Write", "Edit", "Glob", "Grep", "WebFetch", "WebSearch", "Bash"]


LEAN_PHASE = "10_lean_roles"
LEAN_NOTE = ("Your shell starts in an empty scratch folder, not the repository. The repository is {root}: run `cd {root}` first "
             "(the shell keeps the folder between commands) and read every path in this brief as relative to it; use absolute "
             "paths under {root} for Read, Write and Edit. CLAUDE.md and AGENTS.md are not loaded: your role instructions below "
             "and the playbooks they name are the rules.\n\n")


def lean(slug):
    """token plan S10a: run an Opus role without the repo's auto-loaded context (switch economics.budget.phases 10_lean_roles)"""
    try:
        import post_budget
        return post_budget.phase_on(LEAN_PHASE, slug)
    except Exception:  # noqa: BLE001 — an unreadable switch is off
        return False


def run_opus(directory, slug, role, model, brief, env):
    text = role_prompt(slug, role, brief)
    if lean(slug):
        try:
            return run_claude(directory, role["name"], model, LEAN_NOTE.format(root=ROOT) + text, {**env, "CLAUDE_RUN_LEAN": str(ROOT)})
        except RoleFailure as exc:
            if exc.args and "unavailable" in str(exc.args[0]):
                raise                          # account limits: the normal mode would hit the same wall
            print(f"lean {role['name']} run failed ({exc.args[0] if exc.args else exc}); once more in the normal mode", file=sys.stderr)
    return run_claude(directory, role["name"], model, text, env)


def run_claude(directory, name, model, text, env, tools=ROLE_TOOLS, budget=1800, detail=None, own_tmp=False):
    """one Claude Code run on <model> with account failover (claude_run.sh); returns the final reply text. `detail`, when given,
    receives the run's usage (tokens, turns, notional cost) for the stage row."""
    credentials = {key: os.environ[key] for key in CLAUDE_SECRETS if key in os.environ}
    with tempfile.TemporaryDirectory(dir=directory, prefix="claude-") as work:
        work = Path(work)
        prompt, log = work / "prompt.md", work / "result.txt"
        prompt.write_text(text)
        attempt_cost = work / "cost.json"
        rt = work / "rt" if own_tmp else Path("/tmp")     # the Opus/Sonnet roles keep /tmp (build_now reads /tmp/claude_account)
        rt.mkdir(exist_ok=True)
        proc = subprocess.run([
            "bash", "engine/claude_run.sh", str(prompt), str(log), *tools,
        ], cwd=ROOT, env={
            **env, **credentials, "CLAUDE_MODEL": model, "CLAUDE_RUN_NOWAIT": "1",
            "CLAUDE_RUN_BUDGET_S": str(budget), "CLAUDE_RUN_MIN_RETRY_S": "240",
            "CLAUDE_COST": str(attempt_cost), **({"CLAUDE_RUN_TMP": str(rt)} if own_tmp else {}),
        }, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=budget + 150)
        if attempt_cost.is_file():
            from claude_cost import COST, close, rj
            current = rj(attempt_cost)
            if detail is not None:      # per-call session % by account (Phase 7 P1: the coordinator benchmark reads it)
                detail["attempts"] = [dict(x) for x in current.get("attempts", [])]
            for attempt in current["attempts"]:
                attempt["role"] = name
            previous = rj(COST)
            if previous:
                current["started"] = previous["started"]
                current["attempts"] = previous["attempts"] + current["attempts"]
            failovers = current["failovers"] + (previous or {}).get("failovers", 0)
            COST.write_text(json.dumps(current) + "\n")
            total = close()
            COST.write_text(json.dumps({**total, "failovers": failovers}) + "\n")
        if proc.returncode == 75:
            raise RoleFailure(f"Both Claude accounts are unavailable for {model}.", opus_retry_at(credentials), "claude")
        out = rt / "claude_out.json"
        if proc.returncode or not log.is_file() or not out.is_file():
            raise RoleFailure(f"Claude {model} {name} did not complete. Check the Claude account pool.")
        reply = json.loads(out.read_text())
        used = reply.get("modelUsage") or {}
        family = next((f for f in ("haiku", "sonnet", "opus") if f in model.lower()), "opus")
        if not family_dominant(used, family):
            raise RoleFailure(f"Claude {name} reported a model other than {family.title()}.")
        if not reply.get("result"):
            raise RoleFailure(f"Claude {model} {name} returned no stage result.")
        if detail is not None:
            detail.update({"usage": reply.get("usage") or {}, "num_turns": reply.get("num_turns"),
                           "cost_usd": reply.get("total_cost_usd"), "model_usage": used,
                           **({"results": reply["results"]} if reply.get("results") else {})})
        return reply["result"]


def role_prompt(slug, role, brief):
    palette = "" if CAROUSEL_COVER in brief else "Use the existing colorist palette and return new colour requests. "
    return (
        f"You are the {role['name']} for studio post {slug}. Run only the requested stage. "
        f"Return the decisions, artifacts and any blockers. {palette}Do not run subagents, repeat paid steps or publish.\n\n"
        f"{role['instructions']}\n\nStage brief:\n{brief}"
    )


def approved(model):
    """a guarded trial (engine/spend_guard.py): the call's whole price is approved before it leaves"""
    try:
        return spend_guard.before(model)
    except spend_guard.Stop as exc:
        raise RoleFailure(str(exc)) from None


def run_astra(directory, slug, role, model, brief, env):
    # Separate CLI turn gives the fallback its own model and usage record.
    with tempfile.TemporaryDirectory(dir=directory, prefix="astra-") as work:
        result = Path(work) / "result.md"
        held = approved("astra")
        proc = subprocess.run([
            "codex", "-a", "never", "exec", "--model", model,
            "--sandbox", "workspace-write", "-c", "sandbox_workspace_write.network_access=true",
            "-c", 'web_search="live"', "-c", "agents.enabled=false", "--json",
            "--output-last-message", str(result), "-",
        ], input=role_prompt(slug, role,
                            "Continue from any saved Opus work for this stage.\n" + brief), cwd=ROOT, env=env,
           text=True, capture_output=True, timeout=1950)
        spend_guard.settle(held, tokens=cli_codex_turn(proc.stdout, model).get("tokens"))
        record_codex_turn(directory, proc.stdout, model, role["name"])
        if proc.returncode and CODEX_LIMIT.search(proc.stdout + proc.stderr):
            raise RoleFailure("Claude Opus and Codex Astra reached their limits.",
                              codex_retry_at(usage_snapshot("codex")), "codex")
        if proc.returncode or not result.is_file() or not result.stat().st_size:
            raise RoleFailure(f"Codex Astra {role['name']} did not complete.")
        return result.read_text()


def _last_codex_error(stdout):
    """the last error event in `codex exec --json` output (the turn that failed says why there, not on stderr)"""
    for line in reversed((stdout or "").splitlines()):
        try:
            ev = json.loads(line)
        except ValueError:
            continue
        if not isinstance(ev, dict) or not (ev.get("type") in ("error", "turn.failed") or "error" in ev):
            continue
        err = ev.get("error")
        msg = ev.get("message") or (err.get("message") if isinstance(err, dict) else err)
        return str(msg or ev)[:300]
    return "no error text"


def creative_block(slug, why):
    """PR 4: the planner's instruction when the creative step fails — block, never the poster-artist agent"""
    return (f"{why}. The cover step failed and nothing was bought. Do not run the poster-artist or write cover pages "
            f"yourself: `python3 engine/jobs.py block {slug} \"creative: <the reason above>\"` and stop.")


def coordinator_planned(slug):
    """the post's carousel.json was planned by engine/editorial_coordinator.py (its lines are written)"""
    f = ROOT / "studio/carousels" / slug / "carousel.json"
    try:
        return json.loads(f.read_text()).get("plannedBy") == "editorial-coordinator"
    except (OSError, ValueError):
        return False


def worker_route():
    """studio/model-routing.json primary.workers: who does the build stages (editor 2026-12-17: Claude Haiku)"""
    primary = json.loads((ROOT / "studio/model-routing.json").read_text()).get("primary") or {}
    return primary.get("workers") or {"provider": "deepseek", "model": "deepseek-flash"}


def where(exc):
    """the kind of an unexpected error and the engine line it came from, never its message (it may quote a request)"""
    frame = traceback.extract_tb(exc.__traceback__)[-1]
    own = [f for f in traceback.extract_tb(exc.__traceback__) if Path(f.filename).parent == Path(__file__).parent]
    frame = own[-1] if own else frame
    return f"{type(exc).__name__} at {Path(frame.filename).name}:{frame.lineno}"


class RoleServer(socketserver.UnixStreamServer):
    def __init__(self, path, slug, prior_models, request_kind=None, cover_only=False):
        if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", slug):
            raise ValueError("Invalid studio slug.")
        self.slug = slug
        self.request_kind = request_kind
        self.seedream_key = os.environ.get("SEEDANCE_API_KEYS", "").strip()
        job = ROOT / "studio/jobs" / f"{slug}.json"
        carousel_revision = request_kind in {"revise", "resume", "continue"} and (
            (ROOT / "studio/carousels" / slug).is_dir()
            or (job.is_file() and json.loads(job.read_text()).get("pipeline") == "carousel")
        )
        self.carousel_job = request_kind in CAROUSEL_KINDS or carousel_revision
        self.carousel_edit = self.carousel_job and request_kind == "revise"
        self.cover_only = self.carousel_edit and cover_only
        self.cover_result = None
        self.directory = path.parent
        self.roles = role_definitions()
        self.matrix = role_matrix(self.roles)
        self.models = {name: prior_models[name] for name, config in self.matrix.items()
                       if config["provider"] != "codex" and prior_models.get(name) in allowed_models(config)}
        self.opus_retry = None
        self.env = {k: v for k, v in os.environ.items() if k not in CREDENTIALS and k != "RM_STUDIO_ROLE_SOCKET"}
        super().__init__(str(path), RoleHandler)

    def run_artist(self, role, route, brief):
        definition = self.roles[role]
        if route.get("words"):
            try:
                return route["model"], run_opus(self.directory, self.slug, definition, route["model"], brief, self.env)
            except RoleFailure as exc:
                raise RoleFailure(f"{exc} Claude is unavailable for the words: write them yourself from the {role} role file "
                                  "and note 'words: Flash (Claude limited)' in notes.md.", None, exc.provider) from exc
        if self.opus_retry is None or self.opus_retry <= datetime.now(timezone.utc):
            try:
                return route["model"], run_opus(self.directory, self.slug, definition, route["model"], brief, self.env)
            except RoleFailure as exc:
                if exc.provider != "claude" or not exc.retry_at or not route.get("rate_limit_fallback"):
                    raise
                self.opus_retry = datetime.fromisoformat(exc.retry_at)
                print(f"{role}: Claude Opus limited. Trying {route['rate_limit_fallback']}.", flush=True)
        fallback = route["rate_limit_fallback"]
        try:
            return fallback, run_astra(self.directory, self.slug, definition, fallback, brief, self.env)
        except RoleFailure as exc:
            if exc.provider == "codex" and exc.retry_at:
                resume_at = min(self.opus_retry, datetime.fromisoformat(exc.retry_at))
                raise RoleFailure(str(exc), resume_at.isoformat(), "both") from exc
            raise RoleFailure(f"{exc} The build can continue when Claude Opus resets.",
                              self.opus_retry.isoformat(), "claude") from exc
        except (OSError, subprocess.SubprocessError) as exc:
            raise RoleFailure("Codex Astra could not finish. The build can continue when Claude Opus resets.",
                              self.opus_retry.isoformat(), "claude") from exc

    def run_coordinator_call(self, brief):
        """engine/editorial_coordinator.py's call from inside a build: the planner has no keys, the server does. Sol runs on the
        planner's current access token in a home of its own (no refresh token: it cannot rotate the login), bare: an empty folder,
        read-only, no web, no tools; Claude Sonnet runs bare through claude_run.sh with account failover."""
        try:
            job = json.loads(brief)
            provider, text = job["provider"], job["prompt"]
            if provider not in ("sol", "claude-sonnet") or not isinstance(text, str) or not text.strip():
                raise ValueError
        except (ValueError, TypeError, KeyError):
            return {"error": "Pass a coordinator call: JSON with provider (sol or claude-sonnet) and the prompt."}
        from step_result import codex_usage, usage_rows
        if provider == "claude-sonnet":
            detail = {}
            try:
                import call_limits
                result = run_claude(self.directory, "editorial-coordinator", "sonnet", text,
                                    {**self.env, "CLAUDE_RUN_BARE": "1", **call_limits.call_env("plan")},
                                    tools=[], budget=900, detail=detail)
                return {"model": "sonnet", "result": result, "usage": usage_rows(detail)}
            except RoleFailure as exc:
                return {"error": str(exc), "retry_at": exc.retry_at, "provider": exc.provider, "usage": usage_rows(detail)}
        model = json.loads((ROOT / "studio/model-routing.json").read_text())["coordinator"]
        with tempfile.TemporaryDirectory(dir=self.directory, prefix="coord-") as work:
            bare, result = Path(work) / "bare", Path(work) / "reply.txt"
            bare.mkdir()
            # 8C (evening-2026-12-19: the first production call failed, the bench's never did): the bench ran Codex alone; here the
            # planner's own Codex turn is live on the same CODEX_HOME (its session files, state database and token refresh). The
            # call gets its own home with the planner's current access token and NO refresh token, so it can never rotate the login.
            home = Path(work) / "codex-home"
            auth = codex_login(self.env)
            if not auth:
                return {"error": f"Sol coordinator call has no Codex login to use (CODEX_HOME {'set' if self.env.get('CODEX_HOME') else 'unset'})."}
            auth["tokens"]["refresh_token"] = ""
            home.mkdir(mode=0o700)
            (home / "auth.json").write_text(json.dumps(auth))
            (home / "auth.json").chmod(0o600)
            (home / "config.toml").write_text('cli_auth_credentials_store = "file"\n')
            env = {**self.env, "CODEX_HOME": str(home)}
            env.pop("GH_TOKEN", None)
            import codex_lean            # Archit's plan of 2026-12-24, step 5: a JSON-only call without Codex's own prompt and tools
            lean = codex_lean.args() if job.get("lean") else []
            try:
                for extra in ([lean, []] if lean else [[]]):
                    held = approved("sol")
                    proc = subprocess.run([
                        "codex", "-a", "never", "exec", "--model", model, "-c", 'model_reasoning_effort="low"',
                        "--sandbox", "read-only", "--skip-git-repo-check", "-C", str(bare), "-c", 'web_search="disabled"',
                        "-c", "agents.enabled=false", *extra, "--json", "--output-last-message", str(result), "-",
                    ], input=text, cwd=ROOT, env=env, text=True, capture_output=True, timeout=1500)
                    spend_guard.settle(held, tokens=cli_codex_turn(proc.stdout, model).get("tokens"))
                    if not extra or not proc.returncode or CODEX_LIMIT.search(proc.stdout + proc.stderr):
                        break                   # a lean call that failed for another reason is made once more as before
                    record_codex_turn(self.directory, proc.stdout, model, "editorial-coordinator")
            except RoleFailure as exc:
                return {"error": str(exc)}
            except (OSError, subprocess.SubprocessError) as exc:
                return {"error": f"Sol coordinator call could not run ({type(exc).__name__})."}
            record_codex_turn(self.directory, proc.stdout, model, "editorial-coordinator")
            usage = codex_usage(cli_codex_turn(proc.stdout, model))
            if proc.returncode and CODEX_LIMIT.search(proc.stdout + proc.stderr):
                return {"error": "Sol reached its limit.", "retry_at": codex_retry_at(usage_snapshot("codex")), "provider": "codex",
                        "usage": usage}
            if proc.returncode or not result.is_file() or not result.stat().st_size:
                import editorial_coordinator      # 8C: the reason travels to coordinator.jsonl (no credential: redact)
                tail = editorial_coordinator.redact((proc.stderr or "")[-300:] or _last_codex_error(proc.stdout))
                return {"error": f"Sol coordinator call failed (exit {proc.returncode}): {tail}", "usage": usage}
            return {"model": model, "result": result.read_text(), "usage": usage}

    def run_creative_director(self):
        """Phase 8 trial (creative_director.trial_slugs): the poster-artist's work as one structured Opus call. PR 4 (plan of
        2026-12-21, "prohibit silent fallback"): when it cannot finish with a valid answer the step FAILS with its reason; the
        poster-artist agent (31–51 turns, 9–16 % of a session on 21 Dec) is never started in its place. A usage limit returns
        retry_at, so the build parks and continues after the reset like any other limit."""
        import call_limits
        import creative_director
        try:
            reply, issues, calls, _ = creative_director.direct(self.slug, local_env=self.env)
        except RoleFailure as exc:
            return {"error": call_limits.refused(self.slug, "creative", "claude-opus", "poster-artist agent", exc),
                    "retry_at": exc.retry_at, "provider": exc.provider}
        except RuntimeError as exc:
            if str(exc) == "limit":
                return {"error": call_limits.refused(self.slug, "creative", "claude-opus", "poster-artist agent",
                                                     "Claude Opus is at its limit"),
                        "retry_at": opus_retry_at({k: os.environ[k] for k in CLAUDE_SECRETS if k in os.environ}),
                        "provider": "claude"}
            return {"error": creative_block(self.slug, call_limits.refused(self.slug, "creative", "claude-opus",
                                                                      "poster-artist agent", exc))}
        except (OSError, ValueError, KeyError) as exc:
            return {"error": creative_block(self.slug, call_limits.refused(self.slug, "creative", "claude-opus",
                                                                      "poster-artist agent", f"{type(exc).__name__}: {exc}"))}
        if issues or not reply:
            why = f"{len(issues)} open problem(s) after {calls} call(s): " + "; ".join(issues[:4])
            return {"error": creative_block(self.slug, call_limits.refused(self.slug, "creative", "claude-opus",
                                                                      "poster-artist agent", why))}
        self.models["poster-artist"] = "opus"                      # the name verify_roles accepts (E-138)
        return {"model": "opus", "result": creative_director.HANDOFF.format(slug=self.slug, calls=f", {calls} call(s)")}

    def run_creative_call(self, brief):
        """engine/creative_director.py's Opus call from inside a build: the Read tool only, on this post's own contact sheets"""
        try:
            job = json.loads(brief)
            text, sheets = job["prompt"], [str(x) for x in job.get("sheets") or []]
            if not isinstance(text, str) or not text.strip():
                raise ValueError
        except (ValueError, TypeError, KeyError):
            return {"error": "Pass a creative call: JSON with prompt and sheets."}
        own = (ROOT / "studio/carousels" / self.slug).resolve()
        if any(Path(x).resolve().parent != own or not Path(x).is_file() for x in sheets):
            return {"error": f"Sheets must be this post's own files in studio/carousels/{self.slug}/."}
        import creative_director
        from step_result import usage_rows
        detail = {}
        try:
            result = creative_director.run_vision(text, sheets, self.env, detail, "opus", inline=job.get("inline") is True,
                                                  lean=creative_director.lean_opus(self.slug))
            return {"model": "opus", "result": result, "usage": usage_rows(detail)}
        except RoleFailure as exc:
            return {"error": str(exc), "retry_at": exc.retry_at, "provider": exc.provider, "usage": usage_rows(detail)}

    def run_review(self, brief):
        """PR 4: the review (fresh read + freshness + desk final, engine/cold_read.py) as ONE structured Sonnet call: the Read
        tool only, scoped to this post's folder, a hard turn cap, no fail-retry, no agent role file. Before PR 4 the cold-reader
        ran as a words role with every tool (Write, Bash, web)."""
        import call_limits
        from step_result import usage_rows
        base = "studio/flowviz" if self.slug.startswith("flow-") else "studio/carousels"    # the flow reel's desk look, flow_build.py
        own = ROOT / base / self.slug
        if not own.is_dir():
            return {"error": f"No post folder for {self.slug}."}
        if brief.lstrip().startswith('{"messages"'):
            return self.run_inline_review(own, brief)
        text = brief.replace("studio/carousels/", f"{ROOT}/studio/carousels/")
        detail = {}
        try:
            result = run_claude(own, "editorial-review", "sonnet", text,
                                {**self.env, "CLAUDE_RUN_VISION": str(own), **call_limits.call_env("review", vision=True)},
                                tools=["Read"], budget=900, detail=detail)
        except RoleFailure as exc:
            return {"error": str(exc), "retry_at": exc.retry_at, "provider": exc.provider, "usage": usage_rows(detail)}
        except (OSError, ValueError, KeyError, subprocess.SubprocessError) as exc:
            return {"error": f"Claude Sonnet review could not finish ({type(exc).__name__})."}
        self.models["cold-reader"] = "sonnet"
        return {"model": "sonnet", "result": result[-40_000:], "turns": detail.get("num_turns"), "usage": usage_rows(detail)}

    def run_inline_review(self, own, brief):
        """2026-12-23 (switch 11_inline_review): the same review with the pictures inside the message and no tools at all
        (engine/claude_stream.py). Message 2, with the facts, leaves only after message 1's blind reading has come back."""
        import call_limits
        from step_result import usage_rows
        try:
            messages = json.loads(brief)["messages"]
            if not 1 <= len(messages) <= 2 or sum(len(m.get("images") or []) for m in messages) > 24:
                raise ValueError
            for m in messages:
                if not m["text"].strip():
                    raise ValueError
                for im in m.get("images") or []:
                    p = (ROOT / im["path"]).resolve()
                    if not p.is_relative_to(own.resolve()) or not p.is_file():
                        return {"error": f"Review pictures must be this post's own files in {own.relative_to(ROOT)}/."}
                    im["path"] = str(p)
        except (ValueError, TypeError, KeyError, AttributeError):
            return {"error": "Pass an inline review: JSON with one or two messages, each with text and images."}
        detail = {}
        with tempfile.TemporaryDirectory(dir=self.directory, prefix="review-") as work:
            stream = Path(work) / "messages.json"
            stream.write_text(json.dumps(messages, ensure_ascii=False))
            try:
                run_claude(self.directory, "editorial-review", "sonnet", "(the messages are in CLAUDE_RUN_STREAM)",
                           {**self.env, "CLAUDE_RUN_STREAM": str(stream), **call_limits.call_env("review"),
                            "CLAUDE_RUN_MAX_TURNS": "1"}, tools=[], budget=900, detail=detail)
            except RoleFailure as exc:
                return {"error": str(exc), "retry_at": exc.retry_at, "provider": exc.provider, "usage": usage_rows(detail)}
            except (OSError, ValueError, KeyError, subprocess.SubprocessError) as exc:
                return {"error": f"Claude Sonnet review could not finish ({type(exc).__name__})."}
        self.models["cold-reader"] = "sonnet"
        return {"model": "sonnet", "results": detail.get("results") or [], "usage": usage_rows(detail)}

    def run_worker(self, brief):
        try:
            job = json.loads(brief)
            stage, text = str(job["stage"])[:60], job["prompt"]
            if not isinstance(text, str) or not text.strip() or len(text) > WORKER_BRIEF:
                raise ValueError
        except (ValueError, TypeError, KeyError):
            return {"error": f"Pass a worker job: JSON with stage and a prompt of up to {WORKER_BRIEF:,} characters."}
        model = worker_route().get("model", "haiku")
        detail = {}
        try:
            result = run_claude(self.directory, f"worker:{stage}", model, text, self.env, tools=WORKER_TOOLS,
                                budget=WORKER_BUDGET_S, detail=detail, own_tmp=True)
        except RoleFailure as exc:
            return {"error": str(exc), "retry_at": exc.retry_at, "provider": exc.provider}
        except (OSError, ValueError, KeyError, subprocess.SubprocessError) as exc:
            return {"error": f"Claude {model} worker {stage} could not finish ({type(exc).__name__})."}
        return {"model": model, "result": result[-20_000:], **detail}

    def run_deepseek(self, role, model, brief):
        before = usage_snapshot("deepseek")
        tokens = None

        def observe(usage):
            nonlocal tokens
            if usage:
                tokens = (tokens or 0) + token_count(usage, "prompt_tokens", "completion_tokens")

        try:
            return run_builder(ROOT, self.slug, self.roles[role], model, brief, self.env, observe=observe)
        finally:
            after = usage_snapshot("deepseek")
            row = {**deepseek_measurement(before, after, tokens), "role": role}
            with (self.directory / "deepseek-measurements.jsonl").open("a") as stream:
                stream.write(json.dumps(row) + "\n")

    def run_role(self, role, brief):
        if role == "seedance-video":            # the cover loop's motion (editor 2026-12-08, E-090): engine/seedance.py
            try:
                return seedance.generate(ROOT, self.directory, self.seedream_key, self.slug, json.loads(brief))
            except seedance.ImageError as exc:
                return {"error": str(exc)}
            except (OSError, ValueError, TypeError, KeyError, AttributeError) as exc:
                return {"error": f"Seedance could not complete the video request. Check the plate and API availability ({where(exc)})."}
        if role == "seedream-image":
            try:
                request = json.loads(brief)
                target = request.get("target")
                if self.cover_only and target != "cover":
                    return {"error": "This request is scoped to slide 1. Use the cover target."}
                kind = self.request_kind
                if not self.carousel_job and (ROOT / "studio/posters" / self.slug / "poster.json").is_file():
                    kind = "poster"
                denial = self.directory / "seedream-denied"
                if denial.exists():
                    return {"error": denial.read_text()}
                return seedream.generate(ROOT, self.directory, self.seedream_key, self.slug, request, post_kind=kind)
            except seedream.AccessDenied as exc:
                denial.write_text(str(exc))
                return {"error": str(exc)}
            except seedream.ImageError as exc:
                return {"error": str(exc)}
            except (OSError, ValueError, TypeError, KeyError, AttributeError) as exc:
                # name what broke (premarket-2026-12-23-v9, 2026-12-22: the request left, 23 s later this generic line was all
                # the log held; no key or prompt is in these messages)
                why = re.sub(r"(?i)(bearer|key|token)\S*\s*\S+", "[hidden]", f"{type(exc).__name__}: {exc}")[:200]
                return {"error": "Seedream could not complete the image request. Check the references and API availability. "
                                 f"({why} · {where(exc)})"}
        if role == "worker":                  # one build stage on Claude Haiku (editor 2026-12-17), sent by engine/flash_agent.py
            return self.run_worker(brief)
        if role == "coordinator-call":        # one bare editorial-coordinator call (B4: the planner holds no keys)
            return self.run_coordinator_call(brief)
        if role == "creative-call":           # Phase 8A: Opus as one structured creative call (engine/creative_director.py)
            return self.run_creative_call(brief)
        config = self.matrix.get(role)
        if not config or config["provider"] == "codex":
            return {"error": "Use the registered Codex agent for that role."}
        if role == "cold-reader" and isinstance(brief, str) and brief.startswith('{"messages"'):
            return self.run_review(brief)     # carries the desk pack inside, so it may pass 15,000 characters
        if not isinstance(brief, str) or not brief.strip() or len(brief) > 15_000:
            return {"error": "Pass a stage brief of up to 15,000 characters."}
        if role == "storyteller" and self.carousel_job and not self.carousel_edit and coordinator_planned(self.slug):
            # Phase 7 (GPT review 2026-12-19): a coordinator plan already holds every line — no second words call
            import editorial_coordinator
            editorial_coordinator.bypassed(self.slug, "storyteller")
            return {"model": "editorial-coordinator", "result": (
                "No storyteller call: the editorial coordinator already wrote every headline, dek, follow line and the structure "
                "(carousel.json plannedBy editorial-coordinator). Fix only a line preflight or the desk-editor names, yourself.")}
        if role == "cold-reader":       # the fresh reader (E-105): only the slide images, no house rules, no words-role brief
            return self.run_review(brief)
        elif config.get("words"):       # Claude writes the words (editor 2026-12-09); one call per batch of lines
            brief += ("\n\nYou are the words role: write or rewrite only reader-facing words (headlines, slide lines, cover line, "
                      "follow lines, closing, caption, picks' wording) and save them where the brief says. Read studio/VOICE.md "
                      "and studio/SCRIPT-RULEBOOK.md. Do not render, audit, build layouts or touch images.")
        elif self.carousel_job and config["provider"] == "claude":
            if role == "poster-artist" and not self.carousel_edit and not self.cover_only and not self.cover_result \
                    and not (ROOT / "studio/carousels" / self.slug / "cover-strategy.md").is_file():   # a resume keeps its plan
                import creative_director
                if creative_director.trial(self.slug):
                    got = self.run_creative_director()
                    if not got.get("error"):
                        self.cover_result = got
                    return got                   # PR 4: an error stays an error — no poster-artist agent behind it
            if self.carousel_edit and not self.cover_only:
                return {"error": "Sol handles carousel revisions using the saved cover and palette."}
            if role != "poster-artist":
                return {"error": "Use the palette from the carousel cover handoff."}
            handoff = ROOT / "studio/carousels" / self.slug / "cover-strategy.md"
            if self.cover_result:
                return self.cover_result
            if handoff.is_file() and not self.cover_only:
                model = self.models.setdefault(role, config["model"])
                return {"model": model, "result": f"Reuse {handoff.relative_to(ROOT)} and the saved cover."}
            if self.cover_only:
                brief += ("\nDirect the slide 1 edit using the approved palette. Return an image brief and reference paths. "
                          "Read COVER-PLAYBOOK §7c. Sol calls Seedream and renders the cover. Keep other slides out of scope.")
            else:
                import cover_trial
                brief = f"{brief}\n\n{CAROUSEL_COVER}" + cover_trial.brief(self.slug)
        if role == "poster-artist":
            brief += ("\nAs visual strategist, write or return the image brief and references, layout direction and palette. "
                      "Sol alone calls Seedream and renders the production artwork. Do not draw, generate or edit image files.\n\n"
                      + (Path(__file__).resolve().parent / "prompts/art-direction.md").read_text())
        model = config["model"]
        try:
            if config["provider"] == "claude":
                model, result = self.run_artist(role, config, brief)
            else:
                result = self.run_deepseek(role, model, brief)
        except RoleFailure as exc:
            return {"error": str(exc), "retry_at": exc.retry_at, "provider": exc.provider}
        except urllib.error.HTTPError as exc:
            return {"error": f"DeepSeek Flash {role} failed with HTTP {exc.code}."}
        except (OSError, ValueError, KeyError, subprocess.SubprocessError) as exc:
            return {"error": f"{model} {role} could not finish ({type(exc).__name__})."}
        self.models[role] = model
        reply = {"model": model, "result": result[-20_000:]}
        if self.carousel_job and role == "poster-artist":
            self.cover_result = reply
        return reply


class RoleHandler(socketserver.StreamRequestHandler):
    def handle(self):
        self.request.settimeout(10)
        try:
            request = json.loads(self.rfile.readline(MAX_REQUEST))
            role, brief = request["role"], request["brief"]
            if not isinstance(role, str):
                raise ValueError("Invalid role.")
        except (ValueError, TypeError, KeyError, OSError):
            return
        if role == "ping":
            self.wfile.write(b'{"ready": true}\n')
            return
        try:
            response = self.server.run_role(role, brief)
        except Exception as exc:  # noqa: BLE001 — the build always gets an answer: an empty line read as "JSONDecodeError" (E-509)
            print(f"{role}: {type(exc).__name__}: {str(exc)[:300]}", file=sys.stderr)
            response = {"error": f"{role} could not finish ({type(exc).__name__}: {str(exc)[:200]})",
                        **{k: v for k in ("retry_at", "provider") if (v := getattr(exc, k, None))}}
        if (role in self.server.matrix and self.server.matrix[role]["provider"] != "codex"
                and not (self.server.carousel_job and ((self.server.carousel_edit and not self.server.cover_only) or role == "colorist"))):
            marker = self.server.directory / "studio-roles-result.json"
            previous = json.loads(marker.read_text()) if marker.exists() else {"failures": {}}
            failures = previous["failures"]
            if response.get("error") and not self.server.matrix[role].get("words"):   # a words miss is written by Flash, not a failed build
                failures[role] = {key: value for key, value in response.items() if key in ("error", "retry_at", "provider")}
            else:
                failures.pop(role, None)
            failure = next((value for value in failures.values() if value.get("retry_at")),
                           next(iter(failures.values()), {}))
            pending = marker.with_suffix(".tmp")
            pending.write_text(json.dumps({"models": self.server.models, "failures": failures, **failure}))
            pending.replace(marker)
        # when the provider named its reset time, a waiting controller stage uses it (engine/provider_ready.py wait_until)
        reset = self.server.directory / "provider-reset"
        if response.get("retry_at"):
            reset.write_text(str(response["retry_at"]) + "\n")
        else:
            reset.unlink(missing_ok=True)
        self.wfile.write(json.dumps(response, ensure_ascii=False).encode() + b"\n")


def call_role_server(role, brief):
    path = os.environ.get("RM_STUDIO_ROLE_SOCKET")
    if not path:
        sys.exit("No role server is configured for this run.")
    request = json.dumps({"role": role, "brief": brief}, ensure_ascii=False).encode()
    if len(request) + 1 > MAX_REQUEST:
        sys.exit("The stage brief is too large.")
    with socket.socket(socket.AF_UNIX) as client:
        client.settimeout(3600)
        client.connect(path)
        client.sendall(request + b"\n")
        with client.makefile("rb") as stream:
            response = json.loads(stream.readline())
    if role in ("seedream-image", "seedance-video") and response.get("path") and not response.get("reused") and os.environ.get("SLUG"):
        import run_save
        run_save.push(os.environ["SLUG"])       # paid for and on this machine only until now
    return response


def main():
    parser = argparse.ArgumentParser()
    commands = parser.add_subparsers(dest="command", required=True)
    serve = commands.add_parser("serve")
    serve.add_argument("path", type=Path)
    serve.add_argument("slug")
    serve.add_argument("request", type=Path)
    commands.add_parser("ping")
    run = commands.add_parser("run")
    run.add_argument("role")
    run.add_argument("--brief", required=True)
    args = parser.parse_args()
    if args.command == "run":
        reply = call_role_server(args.role, args.brief)
        if reply.get("error"):
            sys.exit(reply["error"])
        print(f"{args.role} used {reply['model']}")
        print(reply["result"])
    elif args.command == "ping":
        if not call_role_server("ping", "").get("ready"):
            sys.exit("Role server did not respond.")
    else:
        request = json.loads(args.request.read_text())
        with RoleServer(args.path, args.slug, request.get("role_models_used", {}), request.get("kind"), request.get("cover_only", False)) as server:
            server.serve_forever()


if __name__ == "__main__":
    # the modules this server calls import studio_role too: one copy, or a RoleFailure raised in theirs is not the one caught here (E-509)
    sys.modules["studio_role"] = sys.modules["__main__"]
    main()
