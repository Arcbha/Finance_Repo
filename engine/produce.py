"""Opt-in controller for the pre-art handoff. CLI only inspects saved work, never buys art."""
import argparse
import hashlib
import json
import os
import re
import tempfile
from dataclasses import asdict, dataclass, field
from pathlib import Path

import autofix
import morning
import paid_calls
import provider_ready
import slide_build

ROOT = Path(__file__).resolve().parents[1]


@dataclass
class StepResult:
    step: str
    status: str
    problems: list = field(default_factory=list)
    calls: list = field(default_factory=list)
    retry_at: str = ""             # status "waiting": the provider was out; this stage alone runs again then


def digest(files):
    return {str(p): hashlib.sha256(p.read_bytes()).hexdigest() if p.is_file() else None for p in files}


def atomic(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)          # a brand-new post has no folder yet when adopt() writes its first state
    with tempfile.NamedTemporaryFile(mode="w", dir=path.parent, delete=False) as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")
    os.replace(f.name, path)


def may_retry(old, free):
    """the same failure on the same inputs is not repeated inside one run or by its automatic retry; a new build request is an ask
    to try again, and a code-only stage costs nothing, so any later run tries it again (its engine may have been fixed)"""
    if old.get("req") and paid_calls.request_id() and old["req"] != paid_calls.request_id():
        return True
    return bool(free and old.get("attempt") and paid_calls.attempt() and old["attempt"] != paid_calls.attempt())


def placed(hashes):
    """a stage's digests by their place in the repository: the same files on another machine (a chat, GitHub, a rehearsal) are the same
    files. By full path a stale stage never matched there and ran again, and with it everything after it"""
    return {re.sub(r"^.*?/(?=(?:studio|news)/)", "", k): v for k, v in (hashes or {}).items()}


def checkpoint(d, name, inputs, outputs, action, free=False):
    """Persist intent before dispatch. An interrupted call requires reconciliation, never a blind retry."""
    state = d / f".produce-{name}.json"
    before = digest(inputs)
    if None in before.values():
        return StepResult(name, "blocked", ["Missing input: " + k for k, v in before.items() if v is None])
    old = json.loads(state.read_text()) if state.exists() else {}
    if old.get("status") == "running":
        # a run that died mid-stage (runner cancelled, usage limit) is retried once it is clearly dead: another GitHub run, or > 3 h
        # by the time written in the row (Archit 2026-12-22: nothing perennially on hold). Never by the file's mtime: a checkout
        # makes every file new, so a saved "running" row blocked every later run. What the dead run had already bought is
        # answered from its receipts (engine/paid_calls.py, seedream.py, seedance.py).
        if not paid_calls.dead(old):
            return StepResult(name, "blocked", ["Reconcile interrupted dispatch before retry"])
        old = {}
    waits = old.get("waits", 0) if old.get("req") == paid_calls.request_id() else 0
    if old.get("status") == "waiting" or old.get("status") in ("failed", "blocked") and may_retry(old, free):
        old = {}             # the provider never did this stage's work: it runs again, and only it. Answers that did come are saved
    if "inputs" in old and placed(old["inputs"]) == placed(before) and placed(old.get("outputs")) == placed(digest(outputs)) and old.get("status") != "parked":
        if old["status"] == "done":
            return StepResult(name, "skipped")
        return StepResult(name, "blocked", old["problems"])
    atomic(state, dict(status="running", inputs=before, **paid_calls.stamp()))
    result = action()
    if result.status == "waiting":
        waits += 1
        if not provider_ready.waits_left(waits, " ".join(result.problems)):
            result.status = "failed"
            result.problems.append(f"the provider was still out after {waits - 1} waits")
        else:
            result.retry_at = provider_ready.wait_until(waits)
    after = digest(outputs)
    if result.status == "done" and (not after or None in after.values() or result.problems):
        result.status = "failed"
        result.problems.append("Incomplete step outputs")
    row = {k: v for k, v in asdict(result).items() if k != "retry_at" or v}
    atomic(state, dict(**row, inputs=digest(inputs), outputs=after, **paid_calls.stamp(), **({"waits": waits} if result.retry_at else {})))
    return result


def inspect_post(slug):
    if not re.fullmatch(r"[a-z0-9-]+", slug):
        raise ValueError("invalid slug")
    d = ROOT / "studio/carousels" / slug
    spec = json.loads((d / "carousel.json").read_text())
    slides = spec["slides"]
    missing = [f"slide {i}: missing {s['block']} body" for i, s in enumerate(slides, 1)
               if 1 < i < len(slides) and s.get("block") in slide_build.BLOCKS and slide_build.missing_body(s)]
    gates = list(autofix.failing(d))
    if not (d / "audit.txt").is_file() or not (d / "audit.txt").read_text().startswith("PASS"):
        if not gates:
            gates.append("No passing audit")
    return [StepResult("body", "blocked" if missing else "done", missing),
            StepResult("recorded-audit", "blocked" if gates else "done", gates)]


def structured_slides(slug, ask):
    """Explicit provider injection for isolated trials. No automatic fallback to a shell worker."""
    d = slide_build.folder(slug)
    cj = d / "carousel.json"
    source = d / "facts.json"
    if not source.is_file():
        return StepResult("slides", "blocked", ["Verified fact pack required"])
    spec = slide_build.load(slug)
    if not slide_build.prepared(spec):
        return StepResult("slides", "blocked", ["Coordinator plan required"])
    pack = slide_build.facts(slug)
    for n, s in enumerate(spec["slides"][1:-1], 2):
        if not slide_build.cites(s) or any(pack.get(k, {}).get("status") != "OK" for k in slide_build.cites(s)):
            return StepResult("slides", "blocked", [f"slide {n}: unverified citation"])
    def build():
        calls = []
        def tracked(prompt):
            row = dict(post=slug, step="slides", provider="deepseek", role="body", purpose="testing", rc=1)
            calls.append(row)
            answer, usage = ask(prompt)
            row.update(rc=0, tokens=usage)
            return answer, usage
        try:
            code = slide_build.plan(slug, ask_fn=tracked)
        except (ValueError, RuntimeError, OSError) as exc:
            return StepResult("slides", "failed", [type(exc).__name__], calls)
        final = slide_build.load(slug)
        bad = slide_build.check_all(final, range(2, len(final["slides"])), pack, slide_build.layouts())
        issues = [f"slide {n}: {msg}" for n, lines in bad.items() for msg in lines]
        if code and not issues:
            issues.append("Slide generation incomplete")
        return StepResult("slides", "failed" if issues else "done", issues, calls)
    inputs = [source, d / "notes.md", cj]
    if (d / "cover-strategy.md").is_file():
        inputs.append(d / "cover-strategy.md")
    return checkpoint(d, "slides", inputs, [cj], build)


# ---------------------------------------------------------------- the controller (P1, 2026-12-21)
# scheduler → readiness → selection → facts → Sol plan → Opus creative → slide copy → Python layout + visual preflight → art +
# render → audit → Sonnet review → readiness. Every stage: only the inputs it needs (listed), a validated result (its exit code +
# outputs that exist and changed), a checkpoint (checkpoint() above: a finished stage with unchanged inputs is reused, an
# interrupted one is reconciled, never blindly retried), recorded consumption (a steps.jsonl row per stage; the model modules
# record their own calls, so controller rows carry none and nothing is counted twice). Paid art runs only after the cover AND the
# ordinary slide layouts pass their placeholder checks. Opt-in: `produce.py run <slug>`; the build uses it only when
# studio/model-routing.json controller.enabled or controller.trial_slugs names the post.


@dataclass
class Stage:
    name: str
    model: str                     # who is called: "none" for code-only stages
    inputs: tuple                  # paths relative to the post folder ({date} = the post's date)
    outputs: tuple
    cmd: tuple                     # argv, {slug} {date} {session} filled in
    paid: bool = False             # buys art: needs the layout preflight first


STAGES = (
    Stage("readiness", "none", (), ("../../readiness/{slug}.json",), ("python3", "engine/readiness.py", "--slug", "{slug}",
                                                                      "--kind", "{kind}", "--write")),
    Stage("market", "none", (), ("market-gate.json",), ("python3", "engine/market_gate.py", "gate", "{kind}", "{slug}")),
    Stage("selection", "none", (), ("../../../news/morning/{date}/{pre}candidates.json",),
          ("python3", "engine/morning.py", "gather", "--date", "{date}", "--session", "{session}")),
    Stage("facts", "deepseek", ("../../../news/morning/{date}/{pre}candidates.json",), ("facts.json", "notes.md"),
          # the one-call fact pack with the article rule → notes.md (engine/trial_facts.py), then the pre-market GIFT Nifty row
          ("sh", "-c", "python3 engine/trial_facts.py {slug} /dev/null --fresh && case {slug} in premarket-*) "
                       "python3 engine/gift_nifty.py notes {slug} || true;; esac")),
    Stage("plan", "sol", ("facts.json",), ("carousel.json", "notes.md"),
          ("python3", "engine/editorial_coordinator.py", "run", "{slug}")),
    # the words are written and checked BEFORE the Opus cover call (ChatGPT audit, 2026-12-22 night: >105K Opus tokens on two
    # runs that then failed at copy). Neither slide_build step reads the cover or colours.
    Stage("slides", "deepseek", ("facts.json", "carousel.json"), ("carousel.json",),
          ("python3", "engine/slide_build.py", "plan", "{slug}")),
    Stage("copy", "none", ("carousel.json",), ("carousel.json",), ("python3", "engine/slide_build.py", "check", "{slug}")),
    Stage("creative", "claude-opus", ("carousel.json", "notes.md"), ("../../posters/{slug}-cover/cover-spec.json", "color.json"),
          ("python3", "engine/creative_director.py", "run", "{slug}")),
    Stage("layout", "none", ("carousel.json", "../../posters/{slug}-cover/cover-spec.json", "color.json"), ("carousel.json",),
          ("python3", "engine/cover_build.py", "preflight", "{slug}")),
    Stage("options", "seedream", ("carousel.json", "../../posters/{slug}-cover/cover-spec.json"),
          ("../../posters/{slug}-cover/concepts/concepts.json",), ("python3", "engine/cover_build.py", "options", "{slug}"), paid=True),
    # the cover pick (2026-12-22 night): a live post waits for the editor's tap (parked, COVER-PLAYBOOK §11) — the controller
    # used to finish the studio's pick on its own; a test build takes the studio's pick
    Stage("pick", "none", ("../../posters/{slug}-cover/concepts/concepts.json",), (".cover-pick",),
          ("python3", "engine/produce_end.py", "pick", "{slug}")),
    # notes.md is an output too: finish writes the cover's sentence into its HOOK line, and undeclared that read as "the creative
    # call's input changed", so every run after the art stage bought the Opus cover call again (offline rehearsal, 2026-12-23)
    Stage("art", "seedream", ("carousel.json", ".cover-pick"), ("carousel.json", "notes.md"),
          ("sh", "-c", "python3 engine/cover_build.py finish {slug} \"$(cat studio/carousels/{slug}/.cover-pick)\""
                       " && python3 engine/leaders.py record {slug}"
                       " && python3 engine/slide_build.py art {slug} && python3 engine/compose.py {slug}"), paid=True),
    # render passes when only the end stage's gates are open; the loop, the one Sonnet review (reader + freshness + desk + the
    # loop's motion review) and a last audit are stages of their own (tests 9-10: the planner's Flash workers spent ~80 calls on
    # them and could not see the pictures). The loop writes carousel.json (the clip on slide 1): unlisted, any later run saw a
    # changed input and rendered, animated and reviewed the finished post again (E-124)
    Stage("render", "none", ("carousel.json",), ("audit.txt",), ("python3", "engine/produce_end.py", "draft", "{slug}")),
    Stage("loop", "seedance", ("carousel.json",), ("../../posters/{slug}-cover/loop.mp4", "audit.txt", "carousel.json"),
          ("python3", "engine/produce_end.py", "loop", "{slug}"), paid=True),
    Stage("review", "claude-sonnet", ("audit.txt",), ("desk.md", "cold-read.json"), ("python3", "engine/cold_read.py", "run", "{slug}")),
    Stage("certify", "none", ("cold-read.json",), ("audit.txt",), ("python3", "engine/produce_end.py", "certify", "{slug}")),
    Stage("done", "none", ("audit.txt", "desk.md"), ("../../jobs/{slug}.json",),
          ("python3", "engine/jobs.py", "done", "{slug}", "--note", "controller")),
)

ALWAYS = ("readiness", "market")
# the whole render with stand-in pictures before a real one is bought (engine/dry_run.py, E-171). A check: it changes no file a later
# stage reads, so running it on a half-finished post never makes the bought stages run again
DRY = Stage("dry", "none", ("carousel.json", "../../posters/{slug}-cover/cover-spec.json", "color.json"), (".dry-run.json",),
            ("python3", "engine/dry_run.py", "{slug}", "--gate"))


def fill(text, slug):
    kind = slug.split("-")[0]
    date = morning.slug_day(slug)
    session = "post" if kind == "postmarket" else "pre"
    return text.format(slug=slug, kind=kind, date=date, session=session, pre="post-" if session == "post" else "")


def controller_on(slug):
    try:
        c = json.loads((ROOT / "studio/model-routing.json").read_text()).get("controller") or {}
    except (OSError, ValueError):
        return False
    import edition_flow
    return bool(c.get("enabled")) or slug in (c.get("trial_slugs") or []) or edition_flow.on(slug)


def stages_for(slug):
    """the stages of this post's edition: STAGES for pre-market; engine/edition_flow.py swaps what the others need"""
    import early_checks
    import edition_flow
    got = edition_flow.stages(slug, STAGES)
    if not early_checks.on(slug):
        return got
    at = [s.name for s in got].index("layout") + 1
    return (*got[:at], DRY, *got[at:])


def words_first(slug):
    """a named post off the controller whose facts, plan and slide words still come from the controller's stages before the planner
    starts: economics.budget.phase_slugs "2_slide_build" names it (2026-12-23, the fallback for premarket-2026-12-23)"""
    import post_budget
    named = ((post_budget.edition_budget.ECON or {}).get("budget") or {}).get("phase_slugs") or {}
    return slug in (named.get("2_slide_build") or []) and not controller_on(slug)


# files a later step also rewrites without naming them as its output: the GIFT Nifty row and the cover's HOOK go into notes.md, the
# type fitting of `options` and `art` into cover-spec.json. Their digest says nothing about the stage that read them, and a real
# change (new facts, a new creative call) re-runs everything after it anyway. Rehearsal of premarket-2026-12-23: the morning's GIFT
# reading had moved by the time the editor tapped a cover, so the tap bought the Opus cover call again (E-124).
SHARED = ("notes.md", "cover-spec.json")


def same_inputs(slug, st, ins, outs, old, d):
    """reuse only on the inputs it was made from (2026-12-22 audit: a stage was reused when its files existed, whatever had
    changed upstream in another run). Checked for inputs no later stage rewrites (facts.json, the candidates); a shared file such
    as carousel.json is every later stage's output, so its digest says nothing about this stage."""
    later, seen = set(), False
    for x in stages_for(slug):
        if seen:
            later |= {str((d / fill(o, slug)).resolve()) for o in x.outputs}
        seen = seen or x.name == st.name
    pure = [p for p in ins if p not in outs and str(p) not in later and p.name not in SHARED]
    was = placed(old.get("inputs"))
    if not pure or not was:
        return True
    now = placed(digest(pure))
    return all(was.get(k) == v for k, v in now.items() if k in was)


def stage_env(st, base=None):
    """a code stage gets no way to reach a model: no role server, no DeepSeek relay (Archit's audit, 2026-12-23: 25 DeepSeek
    calls ran checks that are Python). readiness and market keep them, they report which providers are up."""
    env = dict(os.environ if base is None else base)
    if st.model == "none" and st.name not in ALWAYS:
        env.pop("RM_STUDIO_ROLE_SOCKET", None)
        env["RM_FLASH_RELAY"] = "http://127.0.0.1:9"       # nothing listens there; unset, flash_agent takes its default port
    return env


def run_stage(slug, st, runner=None, d=None, reuse=False, fresh=False, on_dispatch=None):
    """one stage through checkpoint(): reuse, block on missing inputs, validate outputs, one ledger row"""
    import subprocess
    import time
    d = d or ROOT / "studio/carousels" / slug
    d.mkdir(parents=True, exist_ok=True)
    ins = [(d / fill(x, slug)).resolve() for x in st.inputs]
    outs = [(d / fill(x, slug)).resolve() for x in st.outputs]
    argv = [fill(x, slug) for x in st.cmd]
    runner = runner or (lambda a: subprocess.run(a, cwd=ROOT, capture_output=True, text=True,
                                                   env={**stage_env(st), "RM_PAID_FRESH": "1" if fresh else "0"}))

    def action():
        if on_dispatch:
            on_dispatch()
        t = time.time()
        r = runner(argv)
        tail = ((r.stdout or "") + (r.stderr or "")).strip().splitlines()[-3:]
        status = "done" if r.returncode == 0 else ("parked" if r.returncode == 75 else "failed")
        if status == "failed" and st.model != "none" and provider_ready.outage("\n".join(tail)):
            status = "waiting"
        res = StepResult(st.name, status, [] if status == "done" else tail or [f"exit {r.returncode}"])
        res.calls = [{"model": st.model, "seconds": round(time.time() - t, 1), "rc": r.returncode}]
        return res
    state = d / f".produce-{st.name}.json"
    old = json.loads(state.read_text()) if reuse and state.is_file() else {}
    if old.get("status") == "done" and not old.get("stale") and all(p.exists() for p in outs) and same_inputs(slug, st, ins, outs, old, d):
        return StepResult(st.name, "skipped")        # finished before and nothing upstream re-ran in this run
    res = checkpoint(d, st.name, ins, outs, action, free=st.model == "none")
    if res.status != "skipped" and st.name not in ALWAYS:
        import run_save
        run_save.push(slug)
    try:
        import step_result as sr
        sr.record(slug, sr.StepResult(f"controller:{st.name}", res.status, problems=res.problems[:5],
                                      outputs=[str(p.relative_to(ROOT)) for p in outs if p.exists()],
                                      error="; ".join(res.problems[:2])))
    except Exception:  # noqa: BLE001 — the row never stops the stage
        pass
    return res


ADOPTABLE = ("selection", "facts", "plan", "creative")


def adopt(slug, d=None):
    """work already on disk from an earlier (planner) run: the leading stages whose outputs all exist are marked done with
    today's digests, so the controller continues after them instead of re-buying facts, the plan or the creative call
    (2026-12-22, test 3 of premarket-2026-12-22: the facts, Sol plan and Opus cover were saved; the slides were not)."""
    d = d or ROOT / "studio/carousels" / slug
    got = []
    for st in stages_for(slug):
        if st.name in ALWAYS:
            continue
        state = d / f".produce-{st.name}.json"
        if st.name not in ADOPTABLE:
            # words from code, cover from the planner (premarket-2026-12-23): the finished slides stood before the cover call, so the
            # Opus answer and both covers on disk were bought again
            old = saved(state)
            if old.get("status") == "done" and not old.get("stale"):
                continue
            break
        outs = [(d / fill(x, slug)).resolve() for x in st.outputs]
        ins = [(d / fill(x, slug)).resolve() for x in st.inputs]
        if state.is_file():
            got.append(st.name)
            continue
        if not all(p.exists() for p in outs + ins):
            break
        atomic(state, dict(step=st.name, status="done", problems=[], calls=[], adopted=True, inputs=digest(ins), outputs=digest(outs)))
        got.append(st.name)
    return got


def saved(path):
    try:
        return json.loads(path.read_text())
    except (OSError, ValueError):
        return {}


def state_of(d, name):
    return saved(d / f".produce-{name}.json")


def redone(d, name):
    old = state_of(d, name)
    return bool(paid_calls.request_id()) and old.get("status") == "done" and old.get("req") == paid_calls.request_id()


def outdate(d, names, why):
    """a stage is about to run again: what later stages finished before it is no longer reused on trust, also not by the next run if
    this one dies here (2026-12-23: only this run's memory held that, so the next one reused slides made from the old plan). A stage
    whose own inputs come out the same is still skipped by checkpoint()."""
    for name in names:
        old = state_of(d, name)
        if old.get("status") == "done" and not old.get("stale"):
            atomic(d / f".produce-{name}.json", {**old, "stale": why})


def new_pick(d):
    """the editor chose another cover after the post had one: only the pick is reopened; facts, plan, creative call, slide words
    and both options stay as they are (it used to be skipped as done, and the old cover stayed)"""
    import os
    want = (os.environ.get("RM_COVER_PICK") or "").strip().lower()
    have = d / ".cover-pick"
    if want and have.is_file() and have.read_text().strip() != want:
        (d / ".produce-pick.json").unlink(missing_ok=True)
        # the old cover's loop belongs to the old picture: slide 1 would render it under the new cover, and an option with no action
        # of its own would inherit the old one's
        post = saved(d / "carousel.json")
        s1 = (post.get("slides") or [{}])[0]
        cover = ROOT / "studio/posters" / str(s1.get("poster") or f"{d.name}-cover")
        import still_cover
        waived = "editorOverrides" in post
        still_cover.clear(post)
        if s1.pop("clip", None) or waived:
            atomic(d / "carousel.json", post)
        for name in ("loop.mp4", "loop.json", "loop-strip.jpg"):
            (cover / name).unlink(missing_ok=True)
        art = saved(cover / "poster.json")
        if art.pop("motion", None):
            atomic(cover / "poster.json", art)


def ensure_job(slug):
    """the post's job record: a planner used to start it, so a brand-new post on the controller had none, and `jobs.py block`
    (the cover pick) and `jobs.py done` both refused (E-124). The editor's pick reopens a job blocked on it."""
    import subprocess
    import sys
    try:
        job = json.loads((ROOT / "studio/jobs" / f"{slug}.json").read_text())
    except (OSError, ValueError):
        job = {}
    picked = bool(os.environ.get("RM_COVER_PICK")) and str(job.get("blocked", "")).startswith("COVER OPTIONS")
    if job and not picked:
        return True
    r = subprocess.run([sys.executable, str(ROOT / "engine/jobs.py"), "start", slug, f"/{slug.split('-')[0]} {morning.slug_day(slug)}",
                        "--pipeline", "carousel"], cwd=ROOT, capture_output=True, text=True)
    if r.returncode:
        print(f"job record: {(r.stderr or r.stdout).strip()[-200:]}")
    return r.returncode == 0


def repair_round(slug, st, d):
    """a failed render, loop or review gets one limited repair round (engine/repair_round.py) → (its row, run the stage again)"""
    import repair_round as rr
    try:
        got = rr.after_failure(slug, st.name, d)
    except Exception as exc:  # noqa: BLE001 — the stage has failed already; a broken repair only adds its own line
        return StepResult("repair", "failed", [f"the repair round stopped: {type(exc).__name__} {str(exc)[:160]}"]), False
    if got is None:                                # a crash, an outage or a refused call: nothing on the slides to repair
        return None, False
    if got["retry"]:
        (d / f".produce-{st.name}.json").unlink(missing_ok=True)
        return StepResult("repair", "done", []), True
    left = rr.lines(got)
    state = state_of(d, st.name)
    if state.get("inputs"):                        # what is left stays the verdict on the repaired files: this request's automatic
        atomic(d / f".produce-{st.name}.json",     # retry never buys the same review again; a new build request may
               {**state, "problems": left, "inputs": digest([Path(p) for p in state["inputs"]]),
                "outputs": digest([Path(p) for p in state.get("outputs") or {}])})
    return StepResult("repair", "failed", left), False


def reader_only(slug, st, d, r):
    """Archit 2026-12-23 (decision card, "Yes, finish as needs-repair"): after the review's one repair round, a post whose only open
    findings are the fresh reader's goes on, as needs-repair with them listed (engine/reader_accept.py). Anything else — figures,
    desk, freshness, the clip — keeps the review failed."""
    import reader_accept
    try:
        lines = reader_accept.accept(slug, d)
    except Exception as exc:  # noqa: BLE001 — the review has failed already; this only fails to lift it
        print(f"reader rule: not applied ({type(exc).__name__}: {str(exc)[:160]})")
        return r
    if not lines:
        return r
    state = state_of(d, st.name)
    outs = [(d / fill(x, slug)).resolve() for x in st.outputs]
    atomic(d / f".produce-{st.name}.json", {**state, "step": st.name, "status": "done", "problems": [], "needs_repair": lines,
                                            "outputs": digest(outs)})
    return StepResult(st.name, "done", ["needs-repair (fresh reader only): " + x for x in lines])


def reviewed_after_repair(slug, st, d):
    """the saved second review of these very exports, made after a repair round, leaves only what reader_only() accepts → the stage is done
    without a call. A new request would buy a whole new review, with other findings and another round, for a post that had its answer
    (run 15 of premarket-2026-12-23, E-184)"""
    import repair_round as rr
    row = (rr.read(rr.state_file(d)).get("stages") or {}).get("review") or {}
    if not (row.get("status") == "done" and row.get("retry") and rr.read(d / "cold-read.json").get("recheck")):
        return None
    r = reader_only(slug, st, d, StepResult(st.name, "failed"))
    return r if r.status == "done" else None


def still_only(slug, st, d, r):
    """decision card 2026-12-23 ("Yes, finish as needs-repair"): both cover clips refused and nothing else open → the post goes on
    with its still cover, as needs-repair with the missing animation named (engine/still_cover.py)"""
    import still_cover
    try:
        line = still_cover.finish(slug, d)
    except Exception as exc:  # noqa: BLE001 — the loop has failed already; this only fails to lift it
        print(f"still cover rule: not applied ({type(exc).__name__}: {str(exc)[:160]})")
        return r
    if not line:
        return r
    ins, outs = ([(d / fill(x, slug)).resolve() for x in xs] for xs in (st.inputs, st.outputs))
    atomic(d / f".produce-{st.name}.json", {**state_of(d, st.name), "step": st.name, "status": "done", "problems": [],
                                            "needs_repair": [line], "inputs": digest(ins), "outputs": digest(outs)})
    return StepResult(st.name, "done", ["needs-repair: " + line])


def unrepaired(slug, st, d, r):
    """a stage this request saw fail in a run that died before, in or just after its repair round → failed, so the round runs now, or
    after the round the reader rule. It stopped the post for good: "blocked" on a verdict nobody had acted on (E-145)"""
    import repair_round as rr
    state = state_of(d, st.name)
    if rr.waiting(d, st.name, state):
        return StepResult(st.name, "failed", r.problems)
    row = rr.current(d).get("stages", {}).get(st.name) or {}
    if st.name == "review" and row.get("status") == "done" and state.get("status") == "failed" and state.get("req") == paid_calls.request_id():
        return reader_only(slug, st, d, r)
    return r


def reworded(d):
    """a slide's words were corrected in carousel.json after its picture was taken: the render stage sets it again, whatever the request names (E-575)"""
    try:
        import compose
        return compose.reworded(d)
    except (Exception, SystemExit):  # noqa: BLE001 — a help, never a stop: without it the stage is reused as before
        return []


def run(slug, runner=None, d=None, stop_after=None, redo=(), keep=(), repair=None):
    """the stages in order; stops at the first stage that does not finish (blocked, failed or parked). Paid art only after the
    layout stage passed in this run or an earlier one. repair: the round after a failed render, loop or review (repair_round;
    a fake runner brings its own or none)."""
    repair = repair or (repair_round if runner is None else None)
    if repair is repair_round:
        import repair_round as rr
        rr.resume(d or ROOT / "studio/carousels" / slug)
    out = []
    layout_ok, upstream_ran, ran = False, False, set()
    d = Path(d or ROOT / "studio/carousels" / slug)
    # a redo is done once per build request: when that run dies and is taken up again, the stages it redid stay done
    redo = tuple(x for x in redo if not redone(d, x))
    new_pick(d)
    stages = stages_for(slug)
    for i, st in enumerate(stages):
        if st.paid and not layout_ok:
            out.append(StepResult(st.name, "blocked", ["cover and slide layouts have not passed their placeholder checks"]))
            break
        # a stage's output is shared with later stages (carousel.json): reuse what finished unless something before it re-ran now
        always = st.name in ALWAYS
        if always:                                    # checks of the moment: run every time, never mark later work stale
            (d / f".produce-{st.name}.json").unlink(missing_ok=True)
        # redo: stages to run again although they finished (a test replay); keep: finished stages kept although one before re-ran
        # (2026-12-22: re-plan premarket-2026-12-22 with the new house checks, keep its Opus cover call)
        if st.name in redo:
            (d / f".produce-{st.name}.json").unlink(missing_ok=True)
            if st.name == "loop":                     # a clip asked for by name: the two refused ones no longer stand in its way
                import repair_round as rounds
                import still_cover
                still_cover.forget(rounds.poster_dir(d, rounds.read(d / "carousel.json")))
        later = () if always or st.name == DRY.name else [x.name for x in stages[i + 1:] if x.name not in keep]
        carried = rr.carry_on(slug, d) if st.name == "review" and repair is repair_round and not upstream_ran and st.name not in redo else []
        if st.name == "review" and repair is repair_round and not upstream_ran and not carried:
            try:
                took = rr.loop_again(slug, d)
            except Exception as exc:  # noqa: BLE001 — the review's own gate then says what is open
                took = f"no new take of the refused loop: {type(exc).__name__} {str(exc)[:120]}"
            if took:
                print(took)
        kept = reviewed_after_repair(slug, st, d) if st.name == "review" and repair is repair_round and not upstream_ran and \
            st.name not in redo and state_of(d, st.name).get("status") == "failed" else None
        # a cover loop made again changes no slide's words: the finished lines the last look wrote go on before the next look is paid for,
        # so one look judges both (midday-2026-12-20-v2, E-319)
        if kept is None and st.name == "review" and repair is repair_round and ran <= {"loop"} and st.name not in redo and \
                (state_of(d, st.name).get("status") == "failed" or state_of(d, st.name).get("needs_repair")) and (left := rr.take_up(d)):
            kept = StepResult(st.name, "failed", left)
        if carried:                                       # the last request's leftovers go straight to the round (E-201)
            kept = StepResult(st.name, "failed", carried)
        r = kept or run_stage(slug, st, runner, d, reuse=(not upstream_ran or st.name in keep) and not always and st.name not in redo
                              and not (st.name == "render" and reworded(d)),
                              fresh=st.name in redo, on_dispatch=lambda: outdate(d, later, st.name))
        out.append(r)
        if r.status == "blocked" and repair is repair_round and st.name in ("render", "loop", "review") and not upstream_ran:
            r = unrepaired(slug, st, d, r)
            if r.status == "done":
                out.append(r)
        if r.status == "failed" and st.name == "render" and repair is repair_round:       # words corrected after the review refused the loop: the old
            try:                                                                         # refusal failed this render, before any stage could make a new loop (E-733)
                took = rr.loop_again(slug, d)
            except Exception as exc:  # noqa: BLE001 — the repair round below then says what is open
                took = f"no new take of the refused loop: {type(exc).__name__} {str(exc)[:120]}"
            if took:
                print(took)
            if took.startswith(("a new take", "a still cover")):
                r = run_stage(slug, st, runner, d)
                out.append(r)
        if r.status == "failed" and repair and st.name in ("render", "loop", "review"):
            row, again = repair(slug, st, d)
            out += [row] if row else []
            if again:
                r = run_stage(slug, st, runner, d)
                out.append(r)
            while again and r.status == "failed" and st.name == "review" and repair is repair_round and rr.second_due(d):      # its own finished words (E-192)
                more, again = repair(slug, st, d)
                if again:
                    out.append(more)
                    r = run_stage(slug, st, runner, d)
                    out.append(r)
            if r.status == "failed" and st.name == "review" and row is not None:
                r = reader_only(slug, st, d, r)
                out += [r] if r.status == "done" else []
        if r.status in ("failed", "blocked") and st.name == "loop" and repair is repair_round:
            r = still_only(slug, st, d, r)
            out += [r] if r.status == "done" else []
        if repair is repair_round and r.status == "done":
            rr.settled(d, st.name)
        if r.status == "done" and not always and st.name != DRY.name:
            upstream_ran = True
            ran.add(st.name)
        if st.name == "layout":
            layout_ok = r.status in ("done", "skipped")
        if r.status not in ("done", "skipped") or st.name == stop_after:
            break
    if repair is repair_round and out and out[-1].status in ("failed", "blocked"):
        try:
            show_stopped(slug, d, out[-1])
        except Exception as exc:  # noqa: BLE001 — the card in RM Inbox never changes the run's result
            print(f"RM Inbox state not written ({type(exc).__name__}: {str(exc)[:120]})")
    return out


PENDING = {"Sameness review": "visual freshness", "Cover motion reviewed": "cover motion", "Cover moves": "cover animation"}


def show_stopped(slug, d, last):
    """a finished set of slides that did not pass is "needs repair" in RM Inbox, with what was refused and what only waits for its
    review told apart. It showed a bare FAIL, and once every engine gate passes it would have shown PASS beside a failed desk (R14)"""
    a = d / "audit.txt"
    rows = [ln for ln in a.read_text(errors="ignore").splitlines() if ln[:2] in ("✗ ", "◌ ")] if a.is_file() else []
    if not a.is_file() or last.step not in ("render", "loop", "review", "repair", "certify", "done"):
        return
    names = [(ln[0], ln[2:].split(" · ")[0]) for ln in rows]
    import jobs
    jobs.publish_state(slug, "needs-repair", [f"Pending review: {PENDING.get(n, n)}" for m, n in names if m == "◌"]
                       + [f"Refused: {n}" for m, n in names if m == "✗"] + [x.strip() for x in last.problems])


if __name__ == "__main__":
    import sys
    if len(sys.argv) > 2 and sys.argv[1] == "run":
        import run_save
        run_save.restore(sys.argv[2])                  # a run that never reached "Save to main" (engine/run_save.py)
        ensure_job(sys.argv[2])
        kept = adopt(sys.argv[2])
        if kept:
            print("adopted from disk: " + ", ".join(kept))
        pos = [a for a in sys.argv[3:] if not a.startswith("--")]
        opt = dict(a[2:].split("=", 1) for a in sys.argv[3:] if a.startswith("--") and "=" in a)
        rows = run(sys.argv[2], stop_after=pos[0] if pos else None,
                   redo=tuple(x for x in opt.get("redo", "").split(",") if x), keep=tuple(x for x in opt.get("keep", "").split(",") if x))
        if rows and rows[-1].status == "waiting":       # read by engine/planner_studio_run.sh, which parks the request until then
            (Path(os.environ.get("RUNNER_TEMP", "/tmp")) / "controller-waiting").write_text(rows[-1].retry_at + "\n")
        for r in rows:
            if r.step == "repair" and r.problems:      # what is left, one owner a line: the report the next run or the planner reads
                print("\n".join([f"{r.step:10} {r.status:8} left:"] + ["  " + x[:300] for x in r.problems]))
                continue
            print(f"{r.step:10} {r.status:8} {'; '.join(r.problems)[:200]}")
        raise SystemExit(0 if rows and rows[-1].status in ("done", "skipped") else 75 if rows and rows[-1].status in ("parked", "waiting") else 1)
    if len(sys.argv) > 1 and sys.argv[1] == "stages":
        for st in STAGES:
            print(f"{st.name:10} {st.model:14} {' '.join(st.cmd)[:90]}")
        raise SystemExit(0)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("slugs", nargs="+")
    args = parser.parse_args()
    report = {slug: [asdict(r) for r in inspect_post(slug)] for slug in args.slugs}
    print(json.dumps(report, indent=2))
    raise SystemExit(1 if any(r["problems"] for rows in report.values() for r in rows) else 0)
