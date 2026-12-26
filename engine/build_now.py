#!/usr/bin/env python3
"""engine/build_now.py — RM Inbox "Build now" (editor, 2026-11-26: a story link / screenshots + an optional note + an optional
cover-art reference from the phone, and the post builds itself on GitHub right away).

RM Inbox → Add → News → "Send & build now" commits news/inbox/<slug>/ (meta.json with "kind", "notes"), optionally
studio/editor-assets/<slug>/cover-inspiration.<ext>, and studio/schedule/build/<stem>.json =
{"slug", "kind": "carousel|poster|reel", "note", "added", "status": "pending"}.
.github/workflows/build-now.yml runs the studio headless (Sol coordinates, Opus for poster-artist and colorist, DeepSeek builder — studio/model-routing.json) with engine/prompts/build-now.md (the full /carousel, /poster or
/reel visual pipeline, agents included) and pushes the result to main, where RM Inbox → Studio shows it.

    python3 engine/build_now.py request <slug> [--kind carousel] [--note "…"] [--cover-trial]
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
import subprocess
import importlib
from datetime import date, datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent.parent
Q = ROOT / "studio/schedule/build"
IST = ZoneInfo("Asia/Kolkata")
KINDS = ("carousel", "poster", "reel", "premarket", "postmarket", "menu", "midday", "evening", "flowviz", "revise", "rate", "resume", "study", "continue")   # menu/midday/evening: studio/schedule/DEEPDIVE.md   # study: /study on new references (queued by the hourly scheduler)


# the old preferred Claude account per kind — recorded on the request only; accounts.py order now ignores it and starts on
# the account with the most weekly usage left (editor 2026-11-29, studio/schedule/DEEPDIVE.md §6)
PREFER = {"premarket": "main", "postmarket": "main", "menu": "main", "midday": "B", "evening": "B", "flowviz": "main"}   # main = Account Google (audit 2026-11-27: "A" named no account)


def now():
    return datetime.now(IST).isoformat(timespec="seconds")


def wj(p, d):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(d, indent=2, ensure_ascii=False) + "\n")


def request(slug, kind="carousel", note="", item="", by="chat", prefer="", reference_actions=(), cover_only=False, cover_trial=False):
    if cover_trial:
        from cover_trial import KINDS as trial_kinds
        if kind not in trial_kinds:
            sys.exit("--cover-trial is for a new carousel edition only")
    if kind not in KINDS:
        sys.exit(f"kind must be one of {KINDS}")
    if kind in ("carousel", "poster", "reel") and not item and not (ROOT / "news/inbox" / slug).is_dir():
        sys.exit(f"no story at news/inbox/{slug}")
    if cover_only and (kind != "revise" or not (ROOT / "studio/carousels" / slug / "carousel.json").is_file()):
        sys.exit("--cover-only requires a revision of an existing carousel")
    stem = f"build-{datetime.now(IST):%Y%m%d-%H%M%S}-{slug}"[:90]
    wj(Q / f"{stem}.json", {"slug": slug, "kind": kind, "note": note, **({"item": item} if item else {}), **({"prefer": prefer} if prefer else {}),
                           **({"cover_only": True} if cover_only else {}),
                           **({"trial": "4_cover_build"} if cover_trial else {}),
                           **({"reference_actions": list(reference_actions)} if reference_actions else {}), "added": now(), "status": "pending", "by": by})
    print(f"✓ {stem} — push to main and the build-now Action runs it")


AUTOMATIC = ("auto-resume", "stall-retry", "auto-pick")   # requests the studio queued for itself, not the editor
MAX_FAILED_RUNS = 2       # E-115: a post whose runs failed this often gets no more automatic retries


def failed_runs(slug):
    try:
        import post_budget
        return sum(1 for _, run in post_budget._runs() if run.get("slug") == slug and run.get("status") == "failed")
    except Exception:          # the ledger is advisory: never let it stop a build
        return 0


def dead_reason(r, attempts_left=True):
    """E-115 (editor 2026-12-19: "failed runs getting dead and not working"): why a request must not run again, or "".
    An editor's request always runs; the studio's own retries stop once the post's job is dead (stale, jobs.py reap), the post
    failed MAX_FAILED_RUNS times, or a died runner already had its attempts."""
    if not attempts_left:
        return "the runner died on every attempt"
    if r.get("by") not in AUTOMATIC:
        return ""
    job = ROOT / "studio/jobs" / f"{r.get('slug')}.json"
    try:
        if job.is_file() and json.loads(job.read_text()).get("status") == "dead":
            return "its job is dead (stale post)"
    except ValueError:
        pass
    if r.get("by") == "auto-pick":        # choosing the cover the studio already made finishes the post: cheap, never buried for
        return ""                         # earlier failures (midday-2026-12-19 shipped this way after its first run failed)
    n = failed_runs(r.get("slug"))
    if n >= MAX_FAILED_RUNS:
        return f"the post already failed {n} runs"
    try:                                  # the $0.20 stays advisory for the editor's own requests; the studio's retries stop at 2×
        import post_budget
        spent, ceiling = post_budget.past(r.get("slug")), float(post_budget.config()["ceiling"])
    except Exception:
        return ""
    return f"the post already spent ${spent:.2f} of DeepSeek (2× the ${ceiling:.2f} advisory)" if spent >= 2 * ceiling else ""


def bury(p, r, why):
    r.update(status="dead", dead_why=why, ended=now())
    wj(p, r)
    if r.get("started"):        # a runner that died: what its build used is unknown, and the card says so
        save_card(p.stem, r)
        wj(p, r)
    print(f"DEAD {p.stem}: {why} — not retried (the editor can queue it again)", file=sys.stderr)


VOLATILE = {"added", "status", "by"}
CHANGES_THE_ASK = ("note", "item", "cover_only", "reference_actions", "prefer", "trial", "controller_redo", "controller_keep")


def same_ask(p, r, others):
    """the earlier request that already asks for exactly this (the page's button pressed twice), or None. Asked again AFTER the
    first one finished is a new ask; a first one that failed leaves this one to run."""
    for q, e in others:
        if q == p or q.name >= p.name or e.get("status") in ("failed", "dead", "thin"):    # a set-aside story leaves a new ask to run
            continue
        if any(e.get(k) != v for k, v in r.items() if k not in VOLATILE) or any(e.get(k) and not r.get(k) for k in CHANGES_THE_ASK):
            continue
        try:
            if e.get("status") == "done" and datetime.fromisoformat(e["finished"]) < datetime.fromisoformat(r["added"]):
                continue
        except (KeyError, ValueError, TypeError):
            continue
        return q, e
    return None


KEEP_FREE, GRACE = 20, 10          # minutes: 9 in 10 development builds of 24-26 Dec 2026 took under 13, the longest 21


def slot_near(t):
    """the scheduled post due within KEEP_FREE minutes, or up to GRACE late and not queued yet. A build can't be stopped halfway without
    losing work, so none is started just before one (E-511)"""
    import schedule
    for _, iid, r in schedule.due(t + timedelta(minutes=KEEP_FREE)):
        at = r.get("run_at") or f"{r['date']}T{r['at']}:00"
        at = datetime.fromisoformat(at)
        at = at if at.tzinfo else at.replace(tzinfo=ZoneInfo(r.get("tz", "Asia/Kolkata")))
        if at >= t - timedelta(minutes=GRACE):
            return iid
    return None


def waiting(hold=True):
    """requests to run, oldest first; the scheduler's and the app's go before those a chat queued, so a day's post never waits
    behind development builds (E-510); just before a scheduled post a chat's are held back (hold=False lists them too). Within each: pending and limited ones whose retry time has passed, oldest first, then "running" ones whose
    runner died (started > 3 h ago — the job's own limit is 150 min, so nothing can still be working on them).
    A request that must not run again (dead_reason) is marked dead instead."""
    out = []
    t = datetime.now(IST)
    every = []
    rank = lambda r: (r.get("by") == "chat", r.get("by") != "scheduler")    # the day's scheduled posts, then the app's, then a chat's
    for p in sorted(Q.glob("*.json")):
        try:
            every.append((p, json.loads(p.read_text())))
        except ValueError:
            continue
    for p, r in every:
        st = r.get("status", "pending")
        twin = same_ask(p, r, every) if st in ("pending", "queued") else None
        if twin:                             # the same build sent twice runs once: it waits while the first is open
            if twin[1].get("status") == "done":
                bury(p, r, f"the same request as {twin[0].stem}, which finished")
            continue
        if st in ("pending", "queued", "limited", "retry", "running"):
            died = st == "running" and r.get("started") and (t - datetime.fromisoformat(r["started"])).total_seconds() > 3 * 3600
            why = dead_reason(r, attempts_left=not died or r.get("attempts", 1) < 3)
            if why and (st != "running" or died):
                bury(p, r, why)
                continue
        if st in ("pending", "queued"):   # "queued" was written by hand once (2026-12-07) and the run said "nothing pending"
            out.append((rank(r), 0, p))
        elif st == "running" and r.get("started") and (t - datetime.fromisoformat(r["started"])).total_seconds() > 3 * 3600 \
                and r.get("attempts", 1) < 3:
            out.append((rank(r), 1, p))
        elif st in ("limited", "retry") and datetime.fromisoformat(r.get("retry_at") or now()) <= t:
            out.append((rank(r), 0, p))     # E-425: a parked build that is due queues by age beside the pending ones
    near = slot_near(t) if hold and out else None
    if near:
        held = [x for x in out if x[0][0]]
        out = [x for x in out if not x[0][0]]
        if held:
            print(f"{len(held)} development build(s) held: {near} is due", file=sys.stderr)
    return [p for *_, p in sorted(out, key=lambda x: (x[0], x[1], x[2].name))]


def retrywait():
    """seconds until the next parked build's retry time, else None: cover-timer.yml sleeps on it, because GitHub fires few of its
    crons (29 of 247 on 26 December) and a parked build could wait hours past its time (E-425)"""
    t, left = datetime.now(IST), []
    for p in Q.glob("*.json"):
        try:
            r = json.loads(p.read_text())
            at = datetime.fromisoformat(r["retry_at"]) if r.get("status") in ("limited", "retry") else None
        except (ValueError, KeyError, TypeError):
            continue
        if at and at > t:
            left.append(int((at - t).total_seconds()) + 1)
    return min(left, default=None)


FIGURE = re.compile(r"(?i)(?:₹|rs\.?|\$|usd|inr)\s?\d|\d[\d,.]*\s?(?:%|per ?cent|crore|cr\b|lakh|billion|million|bn\b|trillion|bps|basis points)")


def browser_ready():
    """prepare runs before the Tools step, so on GitHub there is no browser yet and a page built in JavaScript (Mint) could not be
    read: the thin check passed every such page (E-424). Installed here only when an unread test story needs judging."""
    if not os.environ.get("GITHUB_ACTIONS"):
        return
    try:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            p.chromium.launch().close()
        return
    except Exception:  # noqa: BLE001 — not there yet: install it
        pass
    pins = [x.strip() for x in (ROOT / "requirements-studio.txt").read_text().splitlines() if x.startswith("playwright")]
    for cmd in ([sys.executable, "-m", "pip", "install", "-q", *(pins or ["playwright"]), "beautifulsoup4"],
                [sys.executable, "-m", "playwright", "install", "--with-deps", "chromium"]):
        try:
            subprocess.run(cmd, check=True, timeout=240, stdout=subprocess.DEVNULL)
        except Exception as e:  # noqa: BLE001 — never stop a build for this check
            print(f"thin-story check has no browser: {type(e).__name__}", file=sys.stderr)
            return
    importlib.invalidate_caches()


def thin_story(r):
    """a test build sent with a story link whose page gives too little to build on: the reason, else "". Read free before the run
    starts, so it never becomes an attempt (midday-2026-12-25-v6: the Mint page gave 65 words and no figure; the build spent its
    attempt to stop at facts, E-421). Only fresh controller tests whose story was never read; a page that can't be fetched runs as
    before, and live posts are never held here."""
    if not r.get("controller_test") or r.get("attempts") or r.get("status", "pending") not in ("pending", "queued"):
        return ""
    slug = r.get("slug", "")
    if (ROOT / "news/inbox" / slug / "article.md").is_file() or (ROOT / "studio/carousels" / slug / "facts.json").is_file():
        return ""
    try:
        sys.path.insert(0, str(ROOT / "engine"))
        import article
        url = article.link_of(r.get("note") or "")
        if not url:
            return ""
        browser_ready()
        d, _ = article.read(url)
    except Exception:  # noqa: BLE001 — a page we can't read is the build's to judge, as before
        return ""
    text = " ".join(d.get("paragraphs") or [])
    if d.get("words", 0) < article.MIN_WORDS:
        return f"its page gives {d.get('words', 0)} words of story (fewer than {article.MIN_WORDS})"
    if not FIGURE.search(text):
        return f"its page ({d.get('words', 0)} words) holds no money or percentage figure"
    return article.too_thin("\n".join(d.get("paragraphs") or []))


STUDIO_PROVIDER = "studio"   # the only provider (editor 2026-12-04): Sol coordinates, Opus does poster-artist + colorist, DeepSeek builds


def request_provider(request):
    return STUDIO_PROVIDER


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
    if entry.get("audit") != "CHOOSE" or (entry.get("coverOptions") or {}).get("editor_pick"):
        return False
    if len(options) == 2:
        if {(option.get("id"), option.get("kind")) for option in options} != {
            ("a", "same-art"), ("c", "wild")
        }:
            return False
        stills_per_option = 1
    elif len(options) == 3:
        stills_per_option = 3  # Previously rendered three-cover checkpoints.
    else:
        return False
    for option in options:
        paths = [option.get("src"), *option.get("slides", [])]
        if len(paths) != stills_per_option or not all(path and (ROOT / path).is_file() for path in paths):
            return False
    return True


def prepare():
    pend = waiting()
    while pend:                 # a thin test story is set aside before it costs an attempt, and the next one runs (E-421)
        r = json.loads(pend[0].read_text())
        why = thin_story(r)
        if not why:
            break
        r.update(status="thin", thin_why=why, ended=now())
        wj(pend[0], r)
        print(f"THIN {pend[0].stem}: {why} — set aside before any model call; choose another story", file=sys.stderr)
        pend = pend[1:]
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
    if resumed:
        note += " (resume the last unfinished studio stage from the saved files; retain the assigned studio agent models)"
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


def signed_off(slug, since):
    """this run finished the post without a new cover file: only the last checks were left (premarket-2026-12-24 was done and its
    request said "failed: ended before completing the build stage", E-226)"""
    try:
        job = json.loads((ROOT / "studio/jobs" / f"{slug}.json").read_text())
        return job.get("status") == "done" and datetime.fromisoformat(job["updated"].replace("Z", "+00:00")).timestamp() >= since
    except (OSError, ValueError, KeyError, AttributeError):
        return False


def output_of(kind, slug, since=None, ok=False):
    """(found, verdict line, preview path) for what the pipeline should have made"""
    if kind in ("resume", "continue"):
        path = ROOT / "studio/jobs" / f"{slug}.json"
        if path.is_file():
            job = json.loads(path.read_text())
            if job.get("status") == "blocked":
                return False, "Blocked", ""
            if job.get("pipeline") == "carousel":
                return output_of("carousel", slug, since, ok)
            if slug.startswith("flow-"):
                return output_of("flowviz", slug, since, ok)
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
            if f and out and (not since or out.stat().st_mtime >= since or k == "carousel" and signed_off(slug, since)):
                return True, v, pv
        return False, "", ""
    if kind in ("carousel", "premarket", "postmarket", "midday", "evening"):
        d = ROOT / "studio/carousels" / slug
        a = d / "audit.txt"
        verdict = a.read_text().splitlines()[0] if a.exists() else ""
        # slide 1 is out/01.mp4 when the cover loops (deep dives, SHAPES §5): reading only 01.png called every finished deep dive
        # "no render", so claude_run.sh failed it over and finish() queued a retry — midday-2026-12-01 ran 3× (audit 2026-12-01)
        return first_slide(d) is not None, verdict, f"studio/carousels/{slug}/contact.jpg"
    if kind == "flowviz":                                # the 11:00 daily flow chart reel (engine/FLOWVIZ.md)
        d = ROOT / "studio/flowviz" / slug
        mp4 = d / "out" / f"{slug}.mp4"
        a = d / "audit.txt"
        verdict = a.read_text().splitlines()[0] if a.exists() else ""
        return mp4.is_file() and mp4.stat().st_size > 0 and verdict.startswith("PASS"), verdict, f"studio/previews/{slug}.mp4"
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


def sync_schedule(r):
    """The worker can stop before schedule.py finish. Reconcile only its own run."""
    if r["status"] not in ("failed", "done"):
        return
    folder = ROOT / "studio/schedule/runs"
    iid = r.get("item")
    if iid and Path(iid).name == iid:
        paths = [folder / (iid + ".json")]
    elif r.get("kind") in ("resume", "continue") or (r.get("kind") == "revise" and str(r.get("note", "")).startswith("Cover option ")):
        match = re.search(r"\d{4}-\d{2}-\d{2}", r["slug"])
        paths = folder.glob(match.group() + "-*.json") if match else []
    else:
        return
    for path in paths:
        if not path.is_file():
            continue
        run = json.loads(path.read_text())
        if run.get("slug") != r["slug"] or run.get("status") not in ("failed", "started", "choose"):
            continue
        if r.get("verdict") == "CHOOSE":
            run.update(status="choose", stage="cover-options")
            run.pop("error", None)
            run.pop("finished", None)
            wj(path, run)
            continue
        run.pop("stage", None)
        run.update(status=r["status"], finished=r["finished"])
        if r["status"] == "failed":
            run["error"] = r.get("error", "No verified output")[:500]
        else:
            run.pop("error", None)
        wj(path, run)


def save_card(rid, r):
    """the short scorecard into the request, for every carousel build whatever its end (Archit 2026-12-23; engine/run_report.py --card).
    No model is asked and it never fails a post."""
    if not (ROOT / "studio/carousels" / str(r.get("slug") or "-")).is_dir():
        return
    try:
        import run_report
        got = run_report.card(rid, ROOT)
        r["card"] = got
        text = "\n".join(run_report.card_lines(got))
        print(text)
        if os.environ.get("GITHUB_STEP_SUMMARY"):
            with open(os.environ["GITHUB_STEP_SUMMARY"], "a") as fh:
                fh.write(text + "\n\n")
    except Exception as exc:  # noqa: BLE001
        r["card"] = {"error": f"{type(exc).__name__}: {str(exc)[:160]}"}
        print(f"· card not made: {type(exc).__name__}: {exc}")


SETUP_TRIES = 3


def finish(rid, outcome):
    p = Q / f"{rid}.json"
    r = json.loads(p.read_text())
    since = datetime.fromisoformat(r["started"]).timestamp() if r.get("started") else None
    found, verdict, preview = output_of(r.get("kind", "carousel"), r["slug"], since, outcome == "success")
    if r.get("cover_only"):
        out = ROOT / "studio/carousels" / r["slug"] / "out/01.png"
        found = out.is_file() and since is not None and out.stat().st_mtime >= since
        verdict = "PASS · cover still updated" if found else ""
        preview = f"studio/previews/carousels/{r['slug']}/01.jpg" if found else ""
    said = ""
    log = os.environ.get("CLAUDE_LOG")
    if log and Path(log).exists():
        said = " ".join(Path(log).read_text(errors="ignore").split())[-520:]
    state_path = Path(os.environ.get("RUNNER_TEMP", "/tmp")) / "studio-roles-result.json"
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
    if r["status"] == "running" and outcome == "skipped" and r.get("setup_failed", 0) < SETUP_TRIES:
        # the tools never came up (a hung apt mirror), so the studio step was skipped: nothing ran, nothing was bought. The first retry is
        # due at once, so the workflow's last step starts it on a fresh machine; later ones wait for the half-hourly check (E-257)
        retry_at = datetime.now(IST) + timedelta(minutes=5 if r.get("setup_failed") else 0)
        r.update(status="limited", setup_failed=r.get("setup_failed", 0) + 1, retry_at=retry_at.isoformat(timespec="seconds"),
                 error=f"The build machine's set-up failed before the studio started. Nothing was bought. Retry after {retry_at:%H:%M} IST.")
    elif r["status"] == "running":
        reset = Path("/tmp/codex_studio_reset")
        if reset.is_file():
            try:
                retry_at = datetime.fromisoformat(reset.read_text().strip()).astimezone(IST)
            except ValueError:
                retry_at = datetime.now(IST) + timedelta(hours=1)
            both = Path("/tmp/coordinator_limits").is_file()      # the Claude Sonnet fallback ran and every account was limited too
            who = ("Claude Sonnet and Sol reached" if Path("/tmp/planner_parked").is_file() else
                   "Sol and every Claude account reached" if both else "Codex reached")
            error = f"{who} a usage limit. Work is saved. Retry after {retry_at:%H:%M} IST."
            market = Path("/tmp/market_wait")
            if market.is_file():          # P0-B: the session's closes are not published yet; no model was called
                error = f"Market data: {market.read_text().strip()}. No model called. Retry after {retry_at:%H:%M} IST."
            outage = Path("/tmp/provider_outage")
            if outage.is_file():          # 2026-12-23: a paid controller stage the provider never answered (engine/produce.py)
                error = (f"A provider was out: {' '.join(outage.read_text().split())[:200]}. Work is saved, only this stage runs again. "
                         f"Retry after {retry_at:%H:%M} IST.")
            if Path("/tmp/codex_auth_failed").is_file():
                # a dead Codex login is not a usage limit (2026-12-18: three posts parked as "Codex reached a usage limit")
                error = ("Codex login expired: run `codex login` on a computer and paste ~/.codex/auth.json into the "
                         "CODEX_AUTH_JSON secret." + (" Every Claude account is at its limit too." if both else "") +
                         f" Work is saved. Retry after {retry_at:%H:%M} IST.")
            r.update(status="limited", retry_at=retry_at.isoformat(timespec="seconds"), error=error)
        elif cover_checkpoint(r["slug"]) and outcome == "success":
            r.update(status="done", verdict="CHOOSE", summary="Choose a cover in Studio to continue.")
        elif verdict == "Blocked":
            job = json.loads((ROOT / "studio/jobs" / f"{r['slug']}.json").read_text())
            r.update(status="failed", error=str(job.get("blocked") or "Job blocked")[:500])
        elif found and outcome == "success":
            r.update(status="done", verdict=verdict or "rendered", preview=preview)
        else:
            r.update(status="failed", error=said or f"The studio run ended ({outcome}) before completing the build stage.")
    planned = Path("/tmp/coordinator_used_planner")
    if planned.is_file():   # planner + Flash workers (engine/planner_studio_run.sh, editor 2026-12-09)
        r["coordinator_used"] = "planner+flash"
        r["coordinator_note"] = " ".join(planned.read_text().split())[:200]
    used = Path("/tmp/coordinator_used")
    if used.is_file():      # Sol hit its limit and Claude Sonnet finished the work (engine/claude_studio_run.sh)
        r["coordinator_used"] = "claude-sonnet"
        r["coordinator_note"] = " ".join(used.read_text().split())[:200]
    r["finished"] = now()
    try:
        _record_cost(r, since)
    except Exception as e:      # noqa: BLE001 — the cost marker never fails a post
        print(f"· cost not recorded: {type(e).__name__}: {e}")
    try:
        from carousel_usage import record
        record(rid, r, Path(os.environ.get("RUNNER_TEMP", "/tmp")), _cost_file())
    except Exception as exc:  # noqa: BLE001 — a report never fails a post: PIL was missing and test 47 stayed "running" for hours (E-257)
        print(f"· analytics not recorded: {type(exc).__name__}: {exc}")
    note = Path(os.environ.get("RUNNER_TEMP", "/tmp")) / "run-cost-note"      # spend beside the error, never inside it
    if note.is_file() and note.read_text().strip():
        r["cost_note"] = [x.strip() for x in note.read_text().splitlines() if x.strip()][:6]
    wj(p, r)                    # the card reads this build's end off its own request file
    save_card(rid, r)
    try:                        # Archit 2026-12-21: the mandatory post-build scorecard (measured / estimated / unavailable apart)
        import step_result
        if step_result.ledger(r["slug"]):
            r["scorecard"] = step_result.scorecard(r["slug"], rid)          # this run only; post_total below is the whole post
            lines = step_result.scorecard_lines(r["slug"], rid)
            print("\n".join(lines))
            summary = os.environ.get("GITHUB_STEP_SUMMARY")
            if summary:
                with open(summary, "a") as fh:
                    fh.write("```\n" + "\n".join(lines) + "\n```\n")
    except Exception as exc:  # noqa: BLE001 — the scorecard never fails a post
        print(f"· scorecard not recorded: {type(exc).__name__}: {exc}")
    try:                        # Archit 2026-12-22: the whole post, every attempt and revision under one id (report only)
        import post_cost
        got = post_cost.cost(r["slug"])
        if got["runs"]:
            r["post_total"] = post_cost.summary(got)
            text = "\n".join(post_cost.lines(got))
            print(text)
            if os.environ.get("GITHUB_STEP_SUMMARY"):
                with open(os.environ["GITHUB_STEP_SUMMARY"], "a") as fh:
                    fh.write("```\n" + text + "\n```\n")
    except Exception as exc:  # noqa: BLE001 — a report never fails a post
        print(f"· post total not recorded: {type(exc).__name__}: {exc}")
    try:                        # Archit 2026-12-24: model tokens per finished post, attempt by attempt, for RM Inbox (engine/token_ledger.py)
        import token_ledger
        token_ledger.save(ROOT)
        got = token_ledger.post(r["slug"], ROOT)
        if got["attempts"]:
            r["tokens"] = {k: got[k] for k in ("lifetime", "since_fresh")}
            text = "\n".join(token_ledger.lines(got))
            print(text)
            if os.environ.get("GITHUB_STEP_SUMMARY"):
                with open(os.environ["GITHUB_STEP_SUMMARY"], "a") as fh:
                    fh.write("\n" + text + "\n")
    except Exception as exc:  # noqa: BLE001 — a report never fails a post
        print(f"· token ledger not saved: {type(exc).__name__}: {exc}")
    try:                        # Archit 2026-12-25: the same receipts by day, for RM Inbox's Learning & Improvement (engine/learning_board.py)
        import learning_board
        learning_board.save(ROOT)
    except Exception as exc:  # noqa: BLE001 — a report never fails a post
        print(f"· learning board not saved: {type(exc).__name__}: {exc}")
    try:                        # Archit 2026-12-26: the five-post milestone's scorecard for Studio Analytics (tools/report/milestone.py)
        sys.path.insert(0, str(ROOT / "tools/report"))
        import milestone
        if "pytest" not in sys.modules:     # a test's finish() never rewrites the real scorecard
            milestone.save()
    except Exception as exc:  # noqa: BLE001 — a report never fails a post
        print(f"· milestone not saved: {type(exc).__name__}: {exc}")
    wj(p, r)
    sync_schedule(r)
    print(f"{r['status']}: {r.get('verdict') or r.get('error', '')}")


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
        from carousel_usage import build_phase, usage_action
        runs.append({"id": rid, "attempt": r.get("attempts", 1), "phase": build_phase(r),
                     "action": usage_action(r), "reference_actions": r.get("reference_actions", []), "slug": r["slug"], "kind": r.get("kind"), "status": r.get("status"), "started": r.get("started"),
                     "account": acct, "stage": j.get("stage", "starting"), "agent": j.get("agent", ""), "progress": j.get("progress", ""),
                     "next": j.get("next", ""), "heartbeat": j.get("heartbeat") or j.get("updated", ""),
                     "trail": [h["stage"] for h in j.get("history", [])][-8:], "error": r.get("error", "")})
    if runs:
        try:
            from carousel_usage import live_measurements
            temp = Path(os.environ.get("RUNNER_TEMP", "/tmp"))
            home = Path(os.environ["CODEX_HOME"]) if os.environ.get("CODEX_HOME") else None
            coordinator = json.loads((ROOT / "studio/model-routing.json").read_text())["coordinator"]
            runs[0]["measurements"] = live_measurements(temp, _cost_file(), home, coordinator)
        except Exception as exc:      # noqa: BLE001 — the live bar never fails on analytics
            runs[0]["measurements"] = []
            print(f"· live analytics skipped: {type(exc).__name__}")
    out = {"updated": now(), "runs": runs, "queue": [p.stem for p in waiting(hold=False)]}
    (ROOT / "studio/live.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n")
    print(json.dumps(out)[:300])


if __name__ == "__main__":
    a = sys.argv[1:]
    if a and a[0] == "more":
        print("yes" if waiting() else "no"); sys.exit(0)
    if a and a[0] == "retrywait":
        print(retrywait() or "NONE"); sys.exit(0)
    if a and a[0] == "check" and len(a) > 1:
        check(a[1])
    if a and a[0] == "checkpoint" and len(a) > 1:       # exit 0 when the post stopped at its cover-options checkpoint (a finished stage)
        sys.exit(0 if cover_checkpoint(a[1]) else 1)
    if a and a[0] == "live":
        live(a[1] if len(a) > 1 else ""); sys.exit(0)
    if not a or a[0] not in ("request", "prepare", "finish"):
        sys.exit(__doc__)
    if a[0] == "request":
        kind = a[a.index("--kind") + 1] if "--kind" in a else "carousel"
        note = a[a.index("--note") + 1] if "--note" in a else ""
        request(a[1], kind, note, cover_only="--cover-only" in a, cover_trial="--cover-trial" in a)
    elif a[0] == "prepare":
        prepare()
    else:
        finish(a[1], a[2] if len(a) > 2 else "?")
