#!/usr/bin/env python3
"""engine/build_now.py — RM Inbox "Build now" (editor, 2026-11-26: a story link / screenshots + an optional note + an optional
cover-art reference from the phone, and the post builds itself on GitHub right away).

RM Inbox → Add → News → "Send & build now" commits news/inbox/<slug>/ (meta.json with "kind", "notes"), optionally
studio/editor-assets/<slug>/cover-inspiration.<ext>, and studio/schedule/build/<stem>.json =
{"slug", "kind": "carousel|poster|reel", "note", "added", "status": "pending"}.
.github/workflows/build-now.yml runs Claude Code headless (the editor's Claude plan OAuth token) with engine/prompts/build-now.md (the full /carousel, /poster or
/reel visual pipeline, agents included) and pushes the result to main, where RM Inbox → Studio shows it.

    python3 engine/build_now.py request <slug> [--kind carousel] [--note "…"]
    python3 engine/build_now.py prepare                  CI: newest pending request → GITHUB_OUTPUT (id, slug, kind, note)
    python3 engine/build_now.py finish <id> <outcome>    CI: check the output exists, read its audit, mark done / failed / limited
    python3 engine/build_now.py check <id>               CI: exit 0 if the request's output exists (claude_run.sh CLAUDE_RUN_CHECK)
    python3 engine/build_now.py more                     CI: "yes" if another request is waiting (the workflow re-dispatches itself)
    python3 engine/build_now.py live <id>                CI: studio/live.json for RM Inbox's live bar (pushed to the `live` branch)

Kinds (editor 2026-11-26, "carousels: everything from the app"): carousel · poster · reel (visual) · premarket · postmarket
(today's run now) · menu (a deep-dive menu, slug menu-<midday|evening>-<date>) · midday · evening (the deep dives,
studio/schedule/DEEPDIVE.md) · revise (apply the editor's fix note to an existing carousel/poster and re-render) · rate (/rate it
published or not) · resume (continue a job that stopped for the editor, with the editor's answer in "note") · continue (a chat
run that stopped — usage limit, closed chat — carried on here from its claude/ branch; queued by `jobs.py autoqueue`).
A request is taken oldest first. A run whose every Claude account hit its usage limit is marked "limited" with "retry_at";
the workflow's half-hourly schedule picks it up again once that time has passed (engine/accounts.py).
A failed run (editor 2026-11-30: "If a post creation gets failed, it should trigger other account") is retried once on another
account: inside the run by claude_run.sh, or — when the run had no time left or never got to retry — by `finish`, which puts
the request back as "retry" with "avoid" = the account that failed (AVOID → accounts.py order puts it last). One retry per request.
Session cost (editor 2026-11-30): `finish` stores /tmp/claude_cost.json (engine/claude_cost.py) as "cost" on the request, the
job (studio/jobs/<slug>.json) and the post's entry in studio/previews/index.json, and appends studio/usage-runs.jsonl.
"""
import json, os, re, sys
from datetime import date, datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent.parent
Q = ROOT / "studio/schedule/build"
IST = ZoneInfo("Asia/Kolkata")
KINDS = ("carousel", "poster", "reel", "premarket", "postmarket", "menu", "midday", "evening", "revise", "rate", "resume", "study", "continue")   # menu/midday/evening: studio/schedule/DEEPDIVE.md   # study: /study on new references (queued by the hourly scheduler)


# the old preferred Claude account per kind — recorded on the request only; accounts.py order now ignores it and starts on
# the account with the most weekly usage left (editor 2026-11-29, studio/schedule/DEEPDIVE.md §6)
PREFER = {"premarket": "main", "postmarket": "main", "menu": "main", "midday": "B", "evening": "B"}   # main = Account Google (audit 2026-11-27: "A" named no account)


def now():
    return datetime.now(IST).isoformat(timespec="seconds")


def wj(p, d):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(d, indent=2, ensure_ascii=False) + "\n")


def request(slug, kind="carousel", note="", item="", by="chat", prefer=""):
    if kind not in KINDS:
        sys.exit(f"kind must be one of {KINDS}")
    if kind in ("carousel", "poster", "reel") and not item and not (ROOT / "news/inbox" / slug).is_dir():
        sys.exit(f"no story at news/inbox/{slug}")
    stem = f"build-{datetime.now(IST):%Y%m%d-%H%M%S}-{slug}"[:90]
    wj(Q / f"{stem}.json", {"slug": slug, "kind": kind, "note": note, **({"item": item} if item else {}), **({"prefer": prefer} if prefer else {}), "added": now(), "status": "pending", "by": by})
    print(f"✓ {stem} — push to main and the build-now Action runs it")


def waiting():
    """requests to run, oldest first: pending, then limited ones whose retry time has passed, then "running" ones whose
    runner died (started > 3 h ago — the job's own limit is 150 min, so nothing can still be working on them)"""
    out = []
    t = datetime.now(IST)
    for p in sorted(Q.glob("*.json")):
        try:
            r = json.loads(p.read_text())
        except ValueError:
            continue
        st = r.get("status", "pending")
        if st == "pending":
            out.append((0, p))
        elif st == "running" and r.get("started") and (t - datetime.fromisoformat(r["started"])).total_seconds() > 3 * 3600 \
                and r.get("attempts", 1) < 3:
            out.append((2, p))
        elif st in ("limited", "retry") and datetime.fromisoformat(r.get("retry_at") or now()) <= t:
            out.append((1, p))
    return [p for _, p in sorted(out, key=lambda x: (x[0], x[1].name))]


COMBINED_PROVIDER = "codex-deepseek"
CODEX_PROVIDER = "codex"
HYBRID_PROVIDER = "hybrid"
CODEX_PROVIDERS = (CODEX_PROVIDER, HYBRID_PROVIDER)
PROVIDERS = ("claude", *CODEX_PROVIDERS, COMBINED_PROVIDER)


def default_provider(day=None):
    routing = json.loads((ROOT / "studio/model-routing.json").read_text())
    groups = routing["groups"]
    selected = groups[routing["active_group"]]
    start = selected.get("starts_on_ist")
    if start and (day or datetime.now(IST).date()) < date.fromisoformat(start):
        selected = groups[selected["before_start_group"]]
    return selected["provider"]


def request_provider(request):
    kind, slug = request.get("kind"), request["slug"]
    provider = request.get("provider")
    if provider in ("claude", *CODEX_PROVIDERS) or (kind in ("postmarket", "revise", "resume", "continue") and provider == COMBINED_PROVIDER):
        return provider
    if request.get("status") in ("limited", "running", "retry"):
        return "claude"  # Previously started legacy jobs omitted their provider.
    if re.fullmatch(r"[a-z0-9][a-z0-9-]*", slug):
        job_path = ROOT / "studio/jobs" / f"{slug}.json"
        try:
            blocked = json.loads(job_path.read_text()).get("status") == "blocked"
        except (OSError, ValueError):
            blocked = False
        if kind in ("resume", "continue") or (kind == "revise" and blocked):
            for path in reversed(sorted(Q.glob(f"build-*-{slug}.json"))):
                try:
                    candidate = json.loads(path.read_text())
                except (OSError, ValueError):
                    continue
                if candidate.get("started"):
                    previous = candidate.get("provider", "claude")
                    if previous in PROVIDERS:
                        return previous
    return default_provider()


def cover_checkpoint(slug):
    job_path = ROOT / "studio/jobs" / f"{slug}.json"
    index_path = ROOT / "studio/previews/index.json"
    if not job_path.is_file() or not index_path.is_file():
        return False
    job = json.loads(job_path.read_text())
    if job.get("status") != "blocked" or not job.get("blocked", "").startswith("COVER OPTIONS"):
        return False
    entry = next((item for item in json.loads(index_path.read_text()).get("carousels", [])
                  if item.get("slug") == slug), {})
    options = (entry.get("coverOptions") or {}).get("options", [])
    if entry.get("audit") != "CHOOSE" or len(options) != 3:
        return False
    for option in options:
        paths = [option.get("src"), *option.get("slides", [])]
        if len(paths) != 3 or not all(path and (ROOT / path).is_file() for path in paths):
            return False
    return True


def prepare():
    pend = waiting()
    if not pend:
        print("nothing pending"); sys.exit(0)
    p = pend[0]
    r = json.loads(p.read_text())
    resumed = r.get("status") in ("limited", "running", "retry")
    provider = request_provider(r)
    r.update(status="running", started=now(), attempts=r.get("attempts", 0) + 1)
    r["provider"] = provider
    r.pop("error", None)
    wj(p, r)
    note = (r.get("note") or "")
    if r.get("verdict_rate"):
        note = f"{r['verdict_rate']} — {note}"
    if resumed and provider in CODEX_PROVIDERS:
        note += " (resume the last unfinished studio stage from the saved files; retain the assigned studio agent models)"
    elif resumed:
        note += (" (this request failed on another Claude account before: continue from studio/jobs and the files on disk, don't redo finished stages, never repeat a paid step)"
                 if r.get("fail_retries") else
                 " (this request stopped at a usage limit before: continue from studio/jobs and the files on disk, don't redo finished stages)")
    vals = {"id": p.stem, "slug": r["slug"], "kind": r.get("kind", "carousel"), "note": note.replace("\n", " ")[:600],
            "item": r.get("item", ""), "prefer": r.get("prefer") or PREFER.get(r.get("kind", ""), ""), "branch": r.get("branch", ""),
            "avoid": r.get("avoid", ""), "provider": provider}
    gh = os.environ.get("GITHUB_OUTPUT")
    if gh:
        with open(gh, "a") as f:
            for k, v in vals.items():
                f.write(f"{k}={v}\n")
    print(json.dumps(vals))


def first_slide(d):
    """a carousel's rendered slide 1: out/01.png, or out/01.mp4 when the cover is a loop / video slide"""
    return next((f for f in (d / "out/01.png", d / "out/01.mp4") if f.exists()), None)


def output_of(kind, slug, since=None, ok=False):
    """(found, verdict line, preview path) for what the pipeline should have made"""
    if kind in ("rate", "resume", "study", "continue"):
        return ok, "", ""
    if kind == "menu":                                   # slug menu-<edition>-<date> → news/deepdive/<date>/<edition>.json
        m = re.match(r"menu-(midday|evening)-(\d{4}-\d{2}-\d{2})$", slug)
        f = ROOT / "news/deepdive" / m.group(2) / f"{m.group(1)}.json" if m else None
        n = len(json.loads(f.read_text()).get("candidates", [])) if f and f.exists() else 0
        return n > 0, f"{n} candidates" if n else "", ""
    if kind == "revise":
        for k in ("carousel", "poster"):
            f, v, pv = output_of(k, slug)
            out = first_slide(ROOT / "studio/carousels" / slug) if k == "carousel" else ROOT / "studio/posters" / slug / "poster.jpg"
            if f and out and (not since or out.stat().st_mtime >= since):
                return True, v, pv
        return False, "", ""
    if kind in ("carousel", "premarket", "postmarket", "midday", "evening"):
        d = ROOT / "studio/carousels" / slug
        a = d / "audit.txt"
        verdict = a.read_text().splitlines()[0] if a.exists() else ""
        # slide 1 is out/01.mp4 when the cover loops (deep dives, SHAPES §5): reading only 01.png called every finished deep dive
        # "no render", so claude_run.sh failed it over and finish() queued a retry — midday-2026-12-01 ran 3× (audit 2026-12-01)
        return first_slide(d) is not None, verdict, f"studio/carousels/{slug}/contact.jpg"
    if kind == "poster":
        d = ROOT / "studio/posters" / slug
        a = d / "audit.txt"
        verdict = a.read_text().splitlines()[0] if a.exists() else ""
        return (d / "poster.jpg").exists(), verdict, f"studio/posters/{slug}/poster.jpg"
    d = ROOT / "studio/reels" / slug
    mp4 = sorted((d / "renders").glob("*.mp4")) if (d / "renders").exists() else []
    a = d / "audit/style.txt"
    verdict = a.read_text().splitlines()[0] if a.exists() else ""
    return bool(mp4), verdict, (str(mp4[0].relative_to(ROOT)) if mp4 else "")


def finish_codex(r, outcome, found, verdict, preview, said):
    provider = r["provider"]
    if provider == HYBRID_PROVIDER:
        state_path = Path(os.environ.get("RUNNER_TEMP", "/tmp")) / "studio-group-c-result.json"
        if state_path.is_file():
            state = json.loads(state_path.read_text())
            r["role_models_used"] = state["models"]
            if state.get("retry_at"):
                retry_at = datetime.fromisoformat(state["retry_at"]).astimezone(IST)
                pause = state.get("error") or "Claude Opus is paused."
                r.update(status="limited", retry_at=retry_at.isoformat(timespec="seconds"),
                         error=f"{pause.rstrip('.')} · Retry after {retry_at:%H:%M} IST.")
            elif state.get("error"):
                r.update(status="failed", error=state["error"])
    if r["status"] == "running":
        reset = Path("/tmp/codex_studio_reset")
        if provider in CODEX_PROVIDERS and reset.is_file():
            try:
                retry_at = datetime.fromisoformat(reset.read_text().strip()).astimezone(IST)
            except ValueError:
                retry_at = datetime.now(IST) + timedelta(hours=1)
            r.update(status="limited", retry_at=retry_at.isoformat(timespec="seconds"),
                     error=f"Codex reached a usage limit. Work is saved. Retry after {retry_at:%H:%M} IST.")
        elif cover_checkpoint(r["slug"]) and (provider != HYBRID_PROVIDER or outcome == "success"):
            r.update(status="done", verdict="CHOOSE", summary="Choose a cover in Studio to continue.")
        elif found and outcome == "success":
            r.update(status="done", verdict=verdict or "rendered", preview=preview)
        else:
            name = {CODEX_PROVIDER: "Codex", HYBRID_PROVIDER: "Group C", COMBINED_PROVIDER: "Codex + DeepSeek"}[provider]
            r.update(status="failed", error=said or f"{name} ended ({outcome}) before completing the build stage.")


def finish(rid, outcome):
    p = Q / f"{rid}.json"
    r = json.loads(p.read_text())
    status = Path("/tmp/claude_status").read_text().strip() if Path("/tmp/claude_status").exists() else ""
    acct = Path("/tmp/claude_account").read_text().strip() if Path("/tmp/claude_account").exists() else ""
    if acct:
        r["account"] = acct
    since = datetime.fromisoformat(r["started"]).timestamp() if r.get("started") else None
    provider = r.get("provider")
    codex_run = provider in (*CODEX_PROVIDERS, COMBINED_PROVIDER)
    found, verdict, preview = output_of(
        r.get("kind", "carousel"), r["slug"], since,
        outcome == "success" if codex_run else status == "ok",
    )
    said = ""
    log = os.environ.get("CLAUDE_LOG")
    if log and Path(log).exists():
        said = " ".join(Path(log).read_text(errors="ignore").split())[-400:]
    if codex_run:
        finish_codex(r, outcome, found, verdict, preview, said)
    elif status == "limited":
        import subprocess
        retry = subprocess.run([sys.executable, str(ROOT / "engine/accounts.py"), "retry_at"], capture_output=True, text=True).stdout.strip()
        at = datetime.fromisoformat(retry).astimezone(IST) if retry else datetime.now(IST)
        r.update(status="limited", retry_at=at.isoformat(timespec="seconds"),
                 error=f"Paused: every Claude account is at its usage limit. The work so far is saved; it continues by itself after {at:%H:%M} IST.")
    elif not status and os.environ.get("HAS_TOKEN") != "true":
        r.update(status="failed", error="GitHub gave the run no Claude token (Finance_Repo → Settings → Secrets and variables → Actions: CLAUDE_TOKEN_A / CLAUDE_TOKEN_B or CLAUDE_CODE_OAUTH_TOKEN).")
    elif found:
        r.update(status="done", verdict=verdict or "rendered", preview=preview)
        if said:
            r["summary"] = said[-300:]
    else:
        why = said or f"the run ended ({outcome}) without a render"
        r.update(status="failed", error=why[-400:])
        cost = _cost_file()
        retried = sum(1 for x in (cost or {}).get("attempts", []) if x.get("outcome") == "failed") >= 2   # claude_run.sh already used its retry
        if status != "limited" and not retried and not r.get("fail_retries"):
            r.update(status="retry", retry_at=now(), fail_retries=1, avoid=acct,
                     error=f"Failed on {acct or 'one account'} — trying once more on another Claude account: {why[-300:]}")
    r["finished"] = now()
    if r.get("kind") == "rate" and r.get("status") == "done":
        _record_rating(r, rid)
    try:
        _record_cost(r, since)
    except Exception as e:      # noqa: BLE001 — the cost marker never fails a post
        print(f"· cost not recorded: {type(e).__name__}: {e}")
    try:
        from carousel_usage import record
        record(rid, r, Path(os.environ.get("RUNNER_TEMP", "/tmp")), _cost_file())
    except (OSError, ValueError, TypeError, KeyError) as exc:
        print(f"· analytics not recorded: {type(exc).__name__}")
    wj(p, r)
    print(f"{r['status']}: {r.get('verdict') or r.get('error', '')}")


def _record_rating(r, rid):
    """studio/rated.json — the editor's one-tap verdicts the studio has recorded for learning (editor 2026-12-02: "so that I know
    this has been pushed correctly and recorded for learning"). RM Inbox colours each post's Loved / Fine / Wrong from it.
    {"posts": {"<slug>": {"verdict": "loved|fine|wrong", "note": "…", "at": <request added>, "recorded": <run finished>, "request": "<id>"}}}"""
    note = str(r.get("note") or "").strip()
    m = re.match(r"(loved|fine|wrong|not-published|published)\b", note.lower())
    if not m:
        return
    verdict = m.group(1)
    f = ROOT / "studio/rated.json"        # not studio/ratings.json: that list is the /rate learner log
    try:
        data = json.loads(f.read_text()) if f.exists() else {}
    except ValueError:
        data = {}
    data.setdefault("posts", {})[r["slug"]] = {"verdict": verdict, "note": note[:400], "at": r.get("added", ""),
                                               "recorded": r.get("finished") or now(), "request": rid}
    wj(f, data)


def _cost_file():
    try:
        return json.loads(Path(os.environ.get("CLAUDE_COST", "/tmp/claude_cost.json")).read_text())
    except (OSError, ValueError):
        return None


def _record_cost(r, since=None):
    """the run's Claude session cost → the request, the job, the post's preview entry and the ledger (editor 2026-11-30)"""
    sys.path.insert(0, str(ROOT / "engine"))
    import claude_cost
    s = claude_cost.summary(_cost_file())
    if not s:
        return
    slug, kind = r["slug"], r.get("kind", "carousel")
    claude_cost.record(kind, slug, {"status": r.get("status")})
    total, runs = claude_cost.total_for(slug)
    s = {**s, "kind": kind, **({"total_pct": total, "runs": runs} if runs > 1 else {})}
    r["cost"] = s
    jp = ROOT / "studio/jobs" / f"{slug}.json"
    if jp.exists():
        try:
            j = json.loads(jp.read_text()); j["cost"] = s; wj(jp, j)
        except ValueError:
            pass
    ip = ROOT / "studio/previews/index.json"
    if ip.exists():       # every run with a preview shows its cost, done or not (editor 2026-12-01: "under each post … token consumption in %")
        try:
            idx = json.loads(ip.read_text())
        except ValueError:
            return
        from previews import family
        ts = lambda e: datetime.fromisoformat((e.get("rendered") or "1970-01-01T00:00:00+00:00").replace("Z", "+00:00")).timestamp()
        rows = [e for k in ("carousels", "reels") for e in idx.get(k, [])]
        hit = next((e for e in rows if e.get("slug") == slug), None)
        if hit is None:          # saved under a variant (-v2 …): the newest one of this post rendered during the run
            fam = [e for e in rows if family(e.get("slug", "")) == family(slug) and (not since or ts(e) >= since - 60)]
            hit = max(fam, key=ts) if fam else None
        if hit is not None:
            prev = hit.get("cost") or {}
            if prev.get("finished") and prev.get("finished") != s.get("finished") and not s.get("runs"):
                # a later run on the same post (a fix, a retry): the post's line shows the newest run and the total
                s = {**s, "total_pct": round(float(prev.get("total_pct") or prev.get("session_pct") or 0) + float(s.get("session_pct") or 0), 1),
                     "runs": int(prev.get("runs") or 1) + 1}
            hit["cost"] = s
            ip.write_text(json.dumps(idx, indent=1, ensure_ascii=False) + "\n")


def check(rid):
    """exit 0 when the request's output exists and is newer than its start (claude_run.sh asks after an exit-0 attempt)"""
    r = json.loads((Q / f"{rid}.json").read_text())
    since = datetime.fromisoformat(r["started"]).timestamp() if r.get("started") else None
    found, verdict, _ = output_of(r.get("kind", "carousel"), r["slug"], since, True)
    print(("found " + (verdict or "")) if found else f"no output for {r.get('kind')} {r['slug']}")
    sys.exit(0 if found else 1)


def live(rid):
    """studio/live.json — what is building right now, for RM Inbox's live bar (the workflow pushes it to the `live` branch)"""
    r = json.loads((Q / f"{rid}.json").read_text()) if rid and (Q / f"{rid}.json").exists() else None
    runs = []
    if r:
        j = {}
        jp = ROOT / "studio/jobs" / f"{r['slug']}.json"
        if jp.exists():
            j = json.loads(jp.read_text())
        acct = Path("/tmp/claude_account").read_text().strip() if Path("/tmp/claude_account").exists() else ""
        runs.append({"id": rid, "slug": r["slug"], "kind": r.get("kind"), "status": r.get("status"), "started": r.get("started"),
                     "account": acct, "stage": j.get("stage", "starting"), "agent": j.get("agent", ""), "progress": j.get("progress", ""),
                     "next": j.get("next", ""), "heartbeat": j.get("heartbeat") or j.get("updated", ""),
                     "trail": [h["stage"] for h in j.get("history", [])][-8:], "error": r.get("error", "")})
    out = {"updated": now(), "runs": runs, "queue": [p.stem for p in waiting()]}
    (ROOT / "studio/live.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n")
    print(json.dumps(out)[:300])


if __name__ == "__main__":
    a = sys.argv[1:]
    if a and a[0] == "more":
        print("yes" if waiting() else "no"); sys.exit(0)
    if a and a[0] == "check" and len(a) > 1:
        check(a[1])
    if a and a[0] == "live":
        live(a[1] if len(a) > 1 else ""); sys.exit(0)
    if not a or a[0] not in ("request", "prepare", "finish"):
        sys.exit(__doc__)
    if a[0] == "request":
        kind = a[a.index("--kind") + 1] if "--kind" in a else "carousel"
        note = a[a.index("--note") + 1] if "--note" in a else ""
        request(a[1], kind, note)
    elif a[0] == "prepare":
        prepare()
    else:
        finish(a[1], a[2] if len(a) > 2 else "?")
