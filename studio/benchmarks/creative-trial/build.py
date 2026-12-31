#!/usr/bin/env python3
"""One complete, unpublished production build with the creative switches on for that post only (Archit, 29 December 2026). The story is in trial.json.

    build.py check              here, before a start: would this request be refused, held back or doubled? Four of the 18 overnight starts were lost to that
    build.py setup              on the build machine only: declares the post in every usual switch and in the creative ones, and
                                writes its one build request. Nothing of this is ever committed.
    build.py park <record> <n> <hash>
                                here, from the last build's record: what a continuation needs goes to parked/ (the post, its paid answers, its
                                receipts, so that every earlier token and cent still counts). n and hash are the last "SPENDING BOOK" line of that
                                build's public log: a record whose book is another copy is not taken (E-671)
    build.py resume             setup, then parked/ is put back; the finished stages are skipped by their own fingerprints
    build.py loop               engine/studio_run.sh, and again each time the provider parks the request, at the time the engine names
    build.py collect <dir>      copies everything the build changed, finished or not, and its receipts; no login file ever

The story is the editor's-link kind of request the test builds of 27 December used; no angle, tone, object or reference is given.
"""
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(ROOT / "engine"), str(HERE)]
TRIAL = json.loads((HERE / "trial.json").read_text())      # {"slug", "stamp", "link", "about"}: one story at a time
SLUG = TRIAL["slug"]
KIND = SLUG.split("-")[0]
REQUEST = f"build-{TRIAL['stamp']}-{SLUG}"           # a new stamp is an ask to try again, as production's Retry is
# Archit, 1 January 2027 00:26 IST: one test carousel, unpublished, aiming at $0.20 and 110,000 tokens, stopped at $0.40; 170,000 tokens a post stays the ceiling
# of the brief. engine/spend_guard.py approves every paid request against these before it leaves. The two trials before it have their own account ($0.3364)
LIMITS = {"usd": 0.40, "night_usd": 0.40, "night_before": 0, "tokens": 170_000, "stop": "2027-01-01T18:00:00+05:30", "clips": False}
LINK = TRIAL["link"]
SWITCHES = ("30_creative_approaches", "31_inner_settings", "32_cover_placement", "33_attribution", "34_spare_words", "35_fact_ties", "36_story_surprise", "37_open_direction", "38_deal_words", "39_cover_assessment")
ROUTING = ROOT / "studio/model-routing.json"
QUEUE = ROOT / "studio/schedule/build"
SECRET = re.compile(rb"sk-ant-|\"?(?:access|refresh|id)_token\"?\s*[:=]\s*\"|github_pat_|ghs_[A-Za-z0-9]{20}")


def unfit(at=None):
    """→ [why this start would come to nothing]. Free, reads only (E-645)"""
    from zoneinfo import ZoneInfo

    import build_now
    at, out, added = at or datetime.now(ZoneInfo("Asia/Kolkata")), [], datetime.fromisoformat(TRIAL["added"])
    m = re.fullmatch(r"(premarket|postmarket|midday|evening)-(\d{4}-\d\d-\d\d)-v\d+", SLUG)
    if not m:
        return [f"{SLUG}: an edition, its day and a version are needed, as in evening-2026-12-29-v2"]
    if TRIAL["stamp"] != added.strftime("%Y%m%d-%H%M%S"):
        out.append(f"the stamp {TRIAL['stamp']} and the time it was added {TRIAL['added']} are not one moment")
    if not -5 <= (at - added).total_seconds() / 60 <= 60:
        out.append(f"added {TRIAL['added']}: more than an hour old or still to come, now {at:%H:%M}")
    box = HERE / "parked"
    mine = [f for f in box.glob(f"studio/schedule/build/*{SLUG}.json")]
    if (ROOT / "studio/carousels" / SLUG).exists() and not mine:
        out.append(f"{SLUG} is already a post here: a trial takes a new version number")
    for f in mine:
        r = json.loads(f.read_text())
        if f.stem == REQUEST:
            out.append(f"{REQUEST} ran before: a new start needs a new stamp")
        elif r.get("finished") and datetime.fromisoformat(r["finished"]) >= added:
            out.append(f"{f.stem} finished after this was added: it would be taken for the same request")
    if mine and not (box / "studio/carousels" / SLUG / "carousel.json").is_file():
        out.append("a continuation without its parked post: nothing bought before would be found")
    if at >= datetime.fromisoformat(LIMITS["stop"]):
        out.append(f"paid work ended at {LIMITS['stop']}")
    if near := build_now.slot_near(at):
        out.append(f"held back for {near}: start after it")
    return out


def slot_free(at=None):
    """ends the program when a scheduled post is due: on the build machine before anything is written, and again before every run. `check` is asked by whoever
    starts a trial, so a workflow started directly never met it (Codex, revision 9)"""
    from zoneinfo import ZoneInfo

    import build_now
    if near := build_now.slot_near(at or datetime.now(ZoneInfo("Asia/Kolkata"))):
        sys.exit(f"NOT STARTED: held back for {near}, nothing was asked of a provider. Start after it")


def fresh():
    """a post nobody has started: nothing parked, no post, no receipt of it anywhere"""
    runs = [k for name in books(ROOT) for k in json.loads((ROOT / name).read_text())["runs"] if SLUG in k]
    return not runs and not (HERE / "parked").exists() and not (ROOT / "studio/carousels" / SLUG).exists()


def setup(head=None):
    slot_free()
    import build_now
    import spend_guard
    import validation_gate
    text = validation_gate.add(SLUG, ROUTING.read_text())
    for name in SWITCHES:
        assert f'"{name}": [' not in text
    ours = "".join(f'"{name}": ["{SLUG}"], ' for name in SWITCHES)
    text = text.replace('"phase_slugs": {', '"phase_slugs": {' + ours, 1)
    routing = json.loads(text)
    budget = routing["primary"]["economics"]["budget"]
    assert all(budget["phase_slugs"][n] == [SLUG] and budget["phases"][n].startswith("off") for n in SWITCHES)
    ROUTING.write_text(text)
    for p in build_now.waiting(hold=False):          # another request waiting in this copy of the queue is not this trial's
        p.unlink()
        print("set aside here:", p.stem)
    (QUEUE / f"{REQUEST}.json").write_text(json.dumps({
        "slug": SLUG, "kind": KIND, "note": f"Editor's story link: {LINK}", "by": "chat", "controller_test": True, "status": "pending",
        "why": "TEST BUILD: one complete unpublished build with the creative switches on for this post only.",
        "added": TRIAL["added"]}, indent=2) + "\n")
    assert [p.stem for p in build_now.waiting()] == [REQUEST], build_now.waiting()
    import memory
    print("earlier trials laid out for the comparison:", memory.restore(SLUG))
    (ROOT / spend_guard.FILE).write_text(json.dumps({"slug": SLUG, **LIMITS}, indent=1) + "\n")
    if head:
        spend_guard.carry_on(head)
    elif fresh():
        spend_guard.start()
    else:
        sys.exit("NOT SET UP: this post was started before, so its spending book must come along (build.py park, then resume)")
    print("ready:", REQUEST)


def books(root):
    """every receipt book there: a new month has a book of its own, and a post that starts on the last night of one can go on in the next"""
    return ["studio/carousel-usage.json", *sorted(f"studio/model-usage/{f.name}" for f in (Path(root) / "studio/model-usage").glob("20??-??.json"))]


def park(record, n, last):
    import spend_guard
    record, box, head = Path(record) / "repo", HERE / "parked", {"n": int(n), "h": last}
    try:
        got = spend_guard.head_of(spend_guard.read((record / f"studio/jobs/{SLUG}.spend.jsonl").read_text(), SLUG))
    except (OSError, spend_guard.Stop) as exc:
        sys.exit(f"NOT PARKED: this record's spending book can't be used ({exc})")
    if got != head:
        sys.exit(f"NOT PARKED: this record's spending book ends at {got['n']} {got['h']}, the build's log at {n} {last}")
    shutil.rmtree(box, ignore_errors=True)
    for name in ("studio/carousels", "news/inbox", "studio/editor-assets", "studio/posters"):
        for d in sorted((record / name).glob(SLUG + "*")):
            shutil.copytree(d, box / name / d.name, ignore=shutil.ignore_patterns("artwork-shortlist.jpg", "taste-sheet.jpg", "__pycache__", "frames"))
    for f in [*record.glob(f"studio/jobs/{SLUG}*"), *record.glob(f"studio/readiness/{SLUG}*"), *record.glob(f"studio/schedule/build/*{SLUG}.json")]:
        to = box / f.relative_to(record)                             # the run that just ended too: without its request the post's total left it out (E-660)
        to.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(f, to)
    ours = {hashlib.sha256(f.read_bytes()).hexdigest(): f.relative_to(ROOT).as_posix() for f in (ROOT / "bookmarks").rglob("*.*g")}
    back = {}
    for f in [x for x in box.rglob("*") if x.is_file()]:             # a saved artwork is named, never copied: the build puts it back from the shelf
        if at := ours.get(hashlib.sha256(f.read_bytes()).hexdigest()):
            back[f.relative_to(box).as_posix()] = at
            f.unlink()
        elif f.name == "recent.jpg":
            f.unlink()
    (box / "shelf.json").write_text(json.dumps(back, indent=1) + "\n")
    print("from the shelf:", back)
    rows = {name: {k: r for k, r in json.loads((record / name).read_text())["runs"].items() if SLUG in k} for name in books(record)}
    (box / "receipts.json").write_text(json.dumps(rows, indent=1, ensure_ascii=False) + "\n")
    (box / "ledger.json").write_text(json.dumps(head) + "\n")
    print({k: list(v) for k, v in rows.items()})


def resume():
    slot_free()
    box = HERE / "parked"
    if not (box / "ledger.json").is_file():
        sys.exit("NOT RESUMED: the parked post says nothing about its spending book")
    for f in box.rglob("*"):
        if f.is_file() and f.name not in ("receipts.json", "shelf.json", "ledger.json"):
            to = ROOT / f.relative_to(box)
            to.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(f, to)
    for to, at in json.loads((box / "shelf.json").read_text()).items():
        (ROOT / to).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / at, ROOT / to)
    art = ROOT / "studio/carousels" / SLUG / ".produce-art.json"          # the pages code owns are set again with today's code; every bought picture is found on disk
    if art.is_file() and TRIAL.get("draw_again"):
        art.write_text(json.dumps({**json.loads(art.read_text()), "status": "waiting"}) + "\n")
    for step in TRIAL.get("again", []):                                    # a free step whose rule changed is done again; nothing bought before is bought twice
        f = ROOT / "studio/carousels" / SLUG / f".produce-{step}.json"
        if f.is_file():
            f.write_text(json.dumps({**json.loads(f.read_text()), "status": "waiting"}) + "\n")
    for name, rows in json.loads((box / "receipts.json").read_text()).items():
        whole = json.loads((ROOT / name).read_text()) if (ROOT / name).is_file() else {"runs": {}}
        whole["runs"].update(rows)
        (ROOT / name).write_text(json.dumps(whole, indent=1, ensure_ascii=False) + "\n")
    setup(json.loads((box / "ledger.json").read_text()))
    import said_on
    print("days put right in facts made before that rule:", said_on.settle(SLUG))
    print("so far:", spent())


def spent():
    """every run of this post, failed ones too"""
    import token_ledger
    life = token_ledger.post(SLUG)["lifetime"]
    return {"tokens": life["tokens"], "usd": round(life["usd"], 4), "attempts": life["attempts"]}


def run_files():
    """what one run leaves outside the repository: its spend, its receipts, its log"""
    temp = Path(os.environ["RUNNER_TEMP"])
    return [f for f in [*temp.glob("*.json"), *temp.glob("*.jsonl"), *temp.glob("run-cost-note"), *(temp / "planner").glob("*"), *(temp / "planner/claude").glob("*"),
                        *(Path("/tmp") / n for n in ("claude.txt", "claude_cost.json", "flash-stages.jsonl", "coordinator_used_planner"))]
            if f.is_file() and "auth" not in f.name]


def signed_in():
    """the workflow's login step passed on this machine, and a Claude login and the two paid keys are there. Nothing is asked of a provider"""
    said = Path(os.environ["RUNNER_TEMP"]) / "login.txt"
    return bool(said.is_file() and re.search(r"renewed login: (ok|ends-soon)", said.read_text())
                and any(os.environ.get(k) for k in ("CLAUDE_TOKEN_A", "CLAUDE_TOKEN_B", "OAUTH_SECRET", "KEY_SECRET"))
                and all(os.environ.get(k) for k in ("CODEX_AUTH_JSON", "DEEPSEEK_API_KEY", "SEEDANCE_API_KEYS")))


def no_more():
    """why no further run may start, or "": the finished receipts go into the book first, so a new machine starts from what the post really cost"""
    import spend_guard
    os.environ["RM_SPEND_GUARD"] = "1"               # from here a lost limits file is a refusal, in every process this one starts
    try:
        now = spent()
        spend_guard.receipts(now["usd"], now["tokens"])
        return spend_guard.stopped()
    except spend_guard.Stop as exc:
        return str(exc)


def loop(hours=1.9, runs=6):
    """the runs, and as the last words the end of the spending book: build.py park asks for it, from the public log and not from the record"""
    import spend_guard
    try:
        runs_of(hours, runs)
    finally:
        try:
            with spend_guard.held(None, spend_guard.limits()) as (rows, _):
                print("SPENDING BOOK", *spend_guard.head_of(rows).values(), json.dumps(spend_guard.used(rows)), flush=True)
        except (spend_guard.Stop, TypeError, AttributeError) as exc:
            print("SPENDING BOOK not usable, so this post can't go on:", exc, flush=True)


def runs_of(hours, runs):
    """production starts a new run on a fresh machine for each continuation; here the same machine waits, with its run files cleared"""
    slot_free()
    if not signed_in():
        sys.exit("NOT STARTED: a login or a key is missing or did not pass its check")
    end = min(time.time() + float(hours) * 3600, datetime.fromisoformat(LIMITS["stop"]).timestamp())
    keys = ("CODEX_AUTH_JSON", "OAUTH_SECRET", "KEY_SECRET", "CLAUDE_TOKEN_A", "CLAUDE_TOKEN_B", "DEEPSEEK_API_KEY", "SEEDANCE_API_KEYS")
    plain = {k: v for k, v in os.environ.items() if k not in keys}
    request = QUEUE / f"{REQUEST}.json"
    for n in range(1, int(runs) + 1):
        while True:
            r = json.loads(request.read_text())
            wait = (datetime.fromisoformat(r["retry_at"]) - datetime.now(timezone.utc)).total_seconds() if r["status"] == "limited" else 0
            if time.time() + max(wait, 0) > end:
                print("the machine's time is over before the retry time", r.get("retry_at"))
                return
            if wait > 0:
                print("waiting until", r["retry_at"], flush=True)
                time.sleep(wait + 2)
            if "nothing pending" not in subprocess.run([sys.executable, "engine/build_now.py", "prepare"], cwd=ROOT, env=plain, capture_output=True, text=True).stdout:
                break
            print("held back by the queue's own rule", flush=True)
            time.sleep(120)
        slot_free()                                  # a wait for a login's allowance can end inside a slot
        if why := no_more():
            print("NO FURTHER RUN:", why, flush=True)
            return
        r = json.loads(request.read_text())
        env = {**os.environ, "REQ": REQUEST, "SLUG": SLUG, "KIND": KIND, "ITEM": "", "NOTE": r["note"], "GITHUB_RUN_ATTEMPT": str(n)}
        rc = subprocess.run(["bash", "engine/studio_run.sh"], cwd=ROOT, env=env).returncode
        subprocess.run([sys.executable, "engine/build_now.py", "finish", REQUEST, "failure" if rc else "success"], cwd=ROOT, env={**plain, "CLAUDE_LOG": "/tmp/claude.txt"})
        box = Path(os.environ["RUNNER_TEMP"]) / f"round-{n}"
        box.mkdir()
        for f in run_files():
            shutil.copy2(f, box / f"{f.parent.name}-{f.name}")
            f.unlink()
        r = json.loads(request.read_text())
        print(f"run {n}: exit {rc}, {r['status']}", flush=True)
        now = spent()
        print("whole post:", now, flush=True)
        try:
            import memory
            got = memory.compare(SLUG)
            memory.wj(ROOT / "studio/carousels" / SLUG / "compared.json", got)
            print("compared:", json.dumps(got, ensure_ascii=False), flush=True)
        except Exception as e:  # noqa: BLE001: a report, never a stop, but never silent either
            print("NOT ASSESSED against other posts:", type(e).__name__, str(e)[:200], flush=True)
        if r["status"] != "limited":
            return


def collect(out):
    out = Path(out)
    git = ["git", "-C", str(ROOT), "ls-files", "-z", "-m", "-o"]
    names = subprocess.run(git, capture_output=True, check=True).stdout.decode().split("\0")          # ignored files too: a post's renders may be
    # engine/jobs.py commits here at every stage, so what the build made is mostly in commits of this machine
    names += subprocess.run(["git", "-C", str(ROOT), "diff", "-z", "--name-only", os.environ["GITHUB_SHA"], "HEAD"], capture_output=True, check=True).stdout.decode().split("\0")
    import memory
    keep = [n for n in dict.fromkeys(names) if n and n.split("/")[0] in ("studio", "news") and (ROOT / n).is_file() and (SLUG in n or not memory.restored(n))]
    todo = [(ROOT / n, out / "repo" / n) for n in keep]
    for d in sorted(Path(os.environ["RUNNER_TEMP"]).glob("round-*")):
        todo += [(f, out / d.name / f.name) for f in d.iterdir() if f.is_file()]
    n = 0
    for src, dst in todo:
        if src.stat().st_size < 5_000_000 and SECRET.search(src.read_bytes()):
            print("left out, may hold a login:", src.name)
            continue
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)
        n += 1
    print(n, "files kept")


def check():
    why = unfit()
    print("\n".join(f"NOT YET: {x}" for x in why) or f"{REQUEST} can start")
    sys.exit(bool(why))


if __name__ == "__main__":
    {"check": check, "setup": setup, "park": park, "resume": resume, "loop": loop, "collect": collect}[sys.argv[1]](*sys.argv[2:])
