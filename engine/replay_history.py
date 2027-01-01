#!/usr/bin/env python3
"""engine/replay_history.py — every carousel build that failed, played again on today's engine, free (Archit 2026-12-25: "historical
failure recovery benchmark"). It is the `history` part of engine/carousel_replay.py.

    python3 engine/carousel_replay.py --only history [--story <text>] [--jobs 3] [--fast]    replay and write the scorecard
    python3 engine/replay_history.py collect                                                add the builds that failed since
    python3 engine/replay_history.py merge <report.json> …                                  the reports of --shard 1/4 … 4/4 → the scorecard
    python3 engine/replay_history.py due                                                    why the scorecard is behind main, or nothing
    python3 engine/replay_history.py one <build id> [--fast] [--keep <dir>]                  one build, with what stopped it

A build is kept as the commit GitHub saved it in, never as a copy: its articles, facts, market readings and model answers are in the
repository's own history. studio/benchmarks/failed-builds.json names the commit, the stage it stopped at and its first words.

Two figures, never added together:
  original    the stage the build stopped at, on the saved files with the saved model answers
                cleared   it passes now
                earlier   a free check now stops the same words before that stage, so nothing more is bought for them
                open      it still stops on the same finding
                other     it stops there on another finding (a newer rule, or an answer only a model can give)
                review    it reaches the review: only a new paid review can tell
                outage    a provider was out that day and the stage passes with a stand-in. The engine did not fix that, so it is not `cleared`
                unsaved   the model's answer it stopped on was never saved, or only in part
                untested  no fair replay for another reason: the old planner, an article that was not saved, or a finding about the real clip
  completed   the whole post then reaches `done` with stand-in pictures, clip and a passing review. It proves what code refuses, not
              how good the real pictures or a real review would be
--fast stops after the original stage: no picture stage, for a run after every change.
"""
import argparse
import fcntl
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from difflib import SequenceMatcher
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))
INDEX = ROOT / "studio/benchmarks/failed-builds.json"
SCORE = ROOT / "studio/benchmarks/history.json"
BUILDS = ROOT / "studio/schedule/build"
SINCE = "20261222"                                      # the first day a build ran on the controller
KINDS = ("premarket", "midday", "evening", "postmarket")
NAMES = ("facts", "plan", "slides", "copy", "creative", "layout", "dry", "options", "pick", "art", "render", "loop", "review", "certify", "done")
WRITING = NAMES[:4]
ANSWERS = {"facts": "facts", "facts-reserve": "facts", "plan": "plan", "slides": "words", "creative": "creative"}
OUTAGE = re.compile(r"HTTP 403|HTTP 429|provider was out|could not complete the image request|Seedream's answer ar", re.I)
UNSAVED = re.compile(r"so nothing can stand in for it")                     # what a replay lacks, not what a post got wrong
FREE_STOP = re.compile(r"nothing is asked, choose another story")
UNREAD = re.compile(r"fewer than two sources fetched")
RESULTS = ("cleared", "earlier", "open", "other", "review", "outage", "unsaved", "untested")
LIMIT_S = 20 * 60


def git(*a, **k):
    return subprocess.run(["git", *a], cwd=ROOT, capture_output=True, **{"text": True, **k})


def read(p):
    try:
        return json.loads(Path(p).read_text())
    except (OSError, ValueError):
        return {}


# ---- the list of failed builds ---------------------------------------------------------------------------------------------------

def stage_of(record):
    """the stage a build record names as the one that stopped it, "" when it names none"""
    named = ((record.get("card") or {}).get("build") or {}).get("stopped")
    said = re.findall(r"CONTROLLER STOPPED: (\w+) failed", str(record.get("error") or "")) or \
        [w for w in re.findall(r"\b(\w+) (?:failed|waiting)\b", str(record.get("error") or "")) if w in NAMES]
    last = said[-1] if said and said[-1] in NAMES else ""
    # a card keeps the stop its repair round got past; what the record says last is where the build ended (E-328)
    return last if last and (named not in NAMES or NAMES.index(last) > NAMES.index(named)) else named if named in NAMES else ""


def cause(record, stage):
    """the first words of what stopped it, for the scorecard and to know the same finding again"""
    text = " ".join(str(record.get("error") or "").split())
    at = [m.end() for m in re.finditer(rf"\b{stage} (?:failed|waiting)\b", text)] if stage else []
    return text[at[-1] if at else 0:].strip(" ·;")[:400]


def stage_in(commit, slug, build):
    """…and the one the post's own receipts call failed, where the record's text was cut before it"""
    top, bad = f"studio/carousels/{slug}/", []
    for name in NAMES if commit else ():
        r = git("show", f"{commit}:{top}.produce-{name}.json")
        d = json.loads(r.stdout) if r.returncode == 0 else {}
        if d.get("status") == "failed" and d.get("req", build) == build:
            bad.append((str(d.get("at") or ""), NAMES.index(name)))
    return NAMES[max(bad)[1]] if bad else ""


def saved_in(path):
    """the commit in which a build record first says that the build failed"""
    for h in reversed(git("log", "--format=%H", "--", str(path)).stdout.split()):
        r = git("show", f"{h}:{path}")
        try:
            row = json.loads(r.stdout)
        except ValueError:
            continue
        if row.get("finished") and row.get("status") in ("failed", "dead"):
            return h
    return ""


def collect():
    """add the builds that failed since the last look; a row that is there stays as it is"""
    rows = {r["id"]: r for r in read(INDEX).get("builds") or []}
    for f in sorted(BUILDS.glob("build-2*.json")):
        d = read(f)
        if f.stem in rows or f.stem.split("-")[1] < SINCE or d.get("status") not in ("failed", "dead") or str(d.get("slug")).split("-")[0] not in KINDS:
            continue
        commit = saved_in(f.relative_to(ROOT))
        stage = stage_of(d) or stage_in(commit, d["slug"], f.stem)
        held = commit and git("cat-file", "-e", f"{commit}:studio/carousels/{d['slug']}/.paid-calls.json").returncode == 0
        rows[f.stem] = {"id": f.stem, "slug": d["slug"], "at": d.get("finished"), "stage": stage, "commit": commit, "cause": cause(d, stage),
                        "outage": bool(OUTAGE.search(str(d.get("error") or ""))), "testable": bool(held and stage)}
    INDEX.write_text(json.dumps({"about": "engine/replay_history.py collect", "builds": sorted(rows.values(), key=lambda r: r["id"])},
                                ensure_ascii=False, indent=1) + "\n")
    return list(rows.values())


# ---- one build again -------------------------------------------------------------------------------------------------------------

def fetch(rows):
    """the commits a shallow checkout has not got; the only step that needs the network"""
    want = [c for c in dict.fromkeys([PICTURES_AT, *(r["commit"] for r in rows if r["testable"])]) if git("cat-file", "-e", c + "^{tree}").returncode]
    for n in range(0, len(want), 20):
        git("fetch", "-q", "--depth=1", "origin", *want[n:n + 20])
    gone = [c for c in want if git("cat-file", "-e", c + "^{tree}").returncode]
    if gone:
        raise SystemExit(f"{len(gone)} saved build(s) could not be fetched, the first is {gone[0]}")


def state(row):
    """the post's own files as that build left them → a tar file"""
    day = re.search(r"\d{4}-\d{2}-\d{2}", row["slug"])[0]
    want = [f"studio/carousels/{row['slug']}", f"studio/posters/{row['slug']}-cover", f"news/morning/{day}", f"news/inbox/{row['slug']}"]
    have = [p for p in want if git("ls-tree", row["commit"], p).stdout.strip()]
    r = git("archive", "--format=tar", row["commit"], *have, text=False)
    if r.returncode:
        raise SystemExit(f"{row['id']}: its saved files cannot be read: {r.stderr.decode()[-200:]}")
    return r.stdout


def lay(row, sb):
    for rel in (f"studio/carousels/{row['slug']}", f"studio/posters/{row['slug']}-cover"):
        shutil.rmtree(sb / rel, ignore_errors=True)
    with tarfile.open(fileobj=io.BytesIO(state(row))) as t:
        t.extractall(sb, filter="data")
    d = sb / "studio/carousels" / row["slug"]
    for old in ("cold-read.json", ".post-state.json", ".repair-round.json", ".dry-run.json"):       # looks of that day's engine
        (d / old).unlink(missing_ok=True)
    return d


NEAR = 15            # no check looks further back: the likeness of pictures takes 5 posts, the last line and the headlines 15


def of_its_day(row, sb):
    """the posts a build is compared with are the ones there were when it ran. Three posts finished on 26 December, and nine replays of
    older builds stopped on "seen in the last posts" for them: the card said 7 posts finishing, then 5, with no fault in the engine (E-446).
    And they are as they were: a post redrawn since looked like four older builds for one card, "worse" with no fault either (E-594)"""
    car, known, then = "studio/carousels/", {row["slug"]}, {}
    for name in ("palettes", "sameness"):
        r = git("show", f"{row['commit']}:{car}{name}.json")
        d = json.loads(r.stdout) if r.returncode == 0 else {}
        then[name] = (d.get("posts") or {}) if name == "sameness" else d
        known |= set(then[name])
    if len(known) == 1:                     # nothing to go by: today's list stays
        return []
    gone = set()
    for name in ("palettes", "sameness", "motifs"):
        p = sb / f"{car}{name}.json"
        d = read(p)
        posts = d.get("posts") if name == "sameness" else d
        if isinstance(posts, list):
            kept = [x for x in posts if x.get("slug") in known]
            gone |= {x.get("slug") for x in posts} - known
        else:
            old = {k: v for k, v in then.get(name, {}).items() if k in (posts or {}) and k != row["slug"]}
            kept = {**old, **{k: v for k, v in (posts or {}).items() if k in known and k not in old}}
            gone |= set(posts or {}) - known
        if posts:
            p.write_text(json.dumps({**d, "posts": kept} if name == "sameness" else kept, ensure_ascii=False, indent=1) + "\n")
    neighbours(row, sb, [k for k in then["palettes"] if k != row["slug"]][-NEAR:])
    return sorted(gone)


def neighbours(row, sb, slugs):
    """the finished slides and words of the posts before it, as that build's commit has them: the checks compare the pictures themselves"""
    for slug in slugs:
        home = f"studio/carousels/{slug}"
        have = [p for p in (f"{home}/out", f"{home}/carousel.json") if git("ls-tree", row["commit"], p).stdout.strip()]
        r = git("archive", "--format=tar", row["commit"], *have, text=False) if have else None
        if not r or r.returncode:
            continue                        # that commit does not hold it: today's stays
        if f"{home}/out" in have:
            shutil.rmtree(sb / home / "out", ignore_errors=True)
        with tarfile.open(fileobj=io.BytesIO(r.stdout)) as t:
            t.extractall(sb, filter="data")


# the cover plan lent to a build that never bought one: a finished post's, as it stood on 24 December (studio/benchmarks/lent-cover)
LENT = "midday-2026-12-21-v2"


def lend_cover(sb, slug):
    """the lent plan never moves. The newest post's plan was lent before: Baanganga Gold's cover was edited on 26 December, and two old
    builds that had finished on it stopped, with no change in the engine (E-461)"""
    if slug != LENT:                        # its own build brings its own plan
        for name, home in (("cover-spec.json", f"posters/{LENT}-cover"), ("color.json", f"carousels/{LENT}"), ("cover-strategy.md", f"carousels/{LENT}")):
            (sb / "studio" / home).mkdir(parents=True, exist_ok=True)
            shutil.copy(ROOT / "studio/benchmarks/lent-cover" / name, sb / "studio" / home / name)
    return LENT


# the pictures lent to every build, from finished posts as they stood on 1 January 2027
PICTURES_AT = "53e4d3889fec8bd6f8aaa5ffa04e7678dfbc51ba"
PICTURES_OF = ("evening-2026-12-25-v2", "evening-2026-12-26-v2", "evening-2026-12-26-v3", "evening-2026-12-27-v7",
               "midday-2026-12-25-v4", "midday-2026-12-26-v2", "midday-2026-12-26-v6", "midday-2026-12-26-v7")
COVERS_OF = ("evening-2026-12-27-v7", "midday-2026-12-26-v2", "midday-2026-12-26-v6")       # plain ones: painted leaves were read as lettering
LEADER = "studio/carousels/premarket-2026-12-17/assets/leaders/ramdev-x4.png"


def lend_pictures(into):
    """which picture a slide was lent hung on how many posts main held: two cards of 1 January, one hour and five new posts apart on the same
    engine, disagreed on six builds, and four were called worse (E-722). A dry run inside the replay finds the folder by the same variable"""
    have = git("ls-tree", "-r", "--name-only", PICTURES_AT, *(f"studio/posters/{s}-cover/assets/seedream" for s in COVERS_OF),
               *(f"studio/carousels/{s}/assets/seedream" for s in PICTURES_OF), LEADER).stdout.split()
    want = [f for f in have if f == LEADER or f.endswith(".png") and "-x2" not in f and ("/carousels/" in f or "/option-" in f)]
    r = git("archive", "--format=tar", PICTURES_AT, *want, text=False) if want else None
    if not r or r.returncode:
        raise SystemExit("the lent pictures could not be read: nothing was replayed")
    with tarfile.open(fileobj=io.BytesIO(r.stdout)) as t:
        t.extractall(into, filter="data")
    os.environ["RM_LENT_PICTURES"] = str(into)


def said(row):
    """a paid answer as its receipt keeps it: `reply` when the engine took it, `refused_reply` when it did not (kept since E-223)"""
    return row.get("reply") or row.get("refused_reply")


def written(d, build):
    """the slides a build printed as it gave up ("slide 3 as written: {…}"), from before refused answers were kept. The accepted ones are
    in carousel.json already. {} when a line was cut short: half an answer is not the answer"""
    out, cut = {}, set()
    for x in (d / "steps.jsonl").read_text().splitlines() if (d / "steps.jsonl").is_file() else ():
        row = json.loads(x)
        if row.get("run") != build:
            continue
        for text in [str(row.get("error") or ""), *map(str, row.get("problems") or [])]:      # the same line, cut at different lengths
            for m in re.finditer(r"slide (\d+) as written: (?=\{)", text):
                try:                                  # the print leaves the picture's prompt out
                    out[m[1]] = {"art": "the slide's subject in soft daylight", **json.JSONDecoder().raw_decode(text[m.end():])[0]}
                except ValueError:
                    cut.add(m[1])
    return {} if cut - set(out) else out


def answers(d, row, into):
    """the model answers THIS build got, in their order, taken or refused, as engine/edition_case.py's files. Never another run's: Lupin's
    fourth run passed on its third run's words (E-325)"""
    calls = read(d / ".paid-calls.json")
    rows = sorted((v for v in calls.get("calls", calls).values() if v.get("req") == row["id"] and said(v)), key=lambda v: str(v.get("at") or ""))
    into.mkdir(parents=True)
    out = {}
    for v in rows:
        kind, got = ANSWERS.get(v["step"]), said(v)
        if kind:
            out.setdefault(kind, []).append(got["content"][0]["text"] if kind == "facts" else
                                            json.dumps({"slides": got[0]}, ensure_ascii=False) if kind == "words" else got)
    if "words" not in out and (last := written(d, row["id"])):
        out["words"] = [json.dumps({"slides": last}, ensure_ascii=False)]
    for kind, texts in out.items():
        for n, t in enumerate(texts, 1) if kind != "creative" else ():
            (into / f"{kind}{'' if n == 1 else f'-{n}'}.json").write_text(t)
    review = [v["reply"] for v in rows if v["step"] == "review" and v.get("reply")]
    return out, review[-1] if review else None


def pages(d):
    """the articles as that build read them (engine/edition_case.py's web.json)"""
    out = {}
    for r in read(d / "sources.json") or []:
        f = d / "sources" / f"{r['id']}.md"
        if r.get("ok") and f.is_file():
            out[r["url"]] = {k: r.get(k) for k in ("headline", "published", "domain", "words")} | {"paragraphs": f.read_text().partition("\n\n")[2].strip().split("\n\n")}
    return {"read": out, "fetch": {}}


def same(now, then):
    """does a line say what the build record said: a run of 24 characters or more in both"""
    a, b = (re.sub(r"[^a-z0-9%₹$. ]+", " ", x.lower()) for x in (now, then))
    a, b = " ".join(a.split()), " ".join(b.split())
    m = SequenceMatcher(None, a, b, autojunk=False).find_longest_match(0, len(a), 0, len(b))
    return m.size >= 24


def unlooked(d):
    """the review just told leaves the post: the second look asked for the same pages, and paid_calls handed the first answer back, so no
    build with a saved review could show whether the rest of its post would finish"""
    f = d / ".paid-calls.json"
    data = read(f)
    calls = data.get("calls", data)
    for k in [k for k, v in calls.items() if isinstance(v, dict) and v.get("step") == "review"]:
        del calls[k]
    if f.is_file():
        f.write_text(json.dumps(data))
    for old in ("cold-read.json", ".post-state.json", ".repair-round.json"):
        (d / old).unlink(missing_ok=True)


def judge(row, failed, lines, looked=True):
    """→ the original blocker's result from the first stage that failed ("" = none did). looked: the build's own review was read again; a
    stand-in's PASS never says that a review finding is gone"""
    if not failed or NAMES.index(failed) > NAMES.index(row["stage"]):
        own = lambda x: re.split(r" — fix | — shorten |; nothing was rendered", re.sub(r"^.*?(?=slide \d)", "", x))[0]  # noqa: E731  (the finding without the words around it)
        if any(same(own(x), own(row["cause"])) for x in lines if re.search(r"✗.*slide \d", x)):
            return "open"                                # let through once, stopped by the very same finding a stage later (E-463)
        return "outage" if row["outage"] else "cleared" if looked or row["stage"] != "review" else "review"
    if any(UNSAVED.search(x) for x in lines):
        return "unsaved"
    if any(UNREAD.search(x) for x in lines) and not UNREAD.search(row["cause"]) or failed == "loop":
        return "untested"                             # the stand-in stopped it, not the engine (E-325)
    if any(FREE_STOP.search(x) for x in lines):
        return "earlier"                              # the story is too thin and now says so before a model is asked: no fault left to mend (E-448)
    if failed == "review":
        return "review"
    if NAMES.index(failed) < NAMES.index(row["stage"]):
        return "earlier"
    return "open" if any(same(x, row["cause"]) for x in lines if " as written: " not in x) else "other"      # a slide printed in both is no finding


@contextmanager
def alone():
    """one replay at a time makes or drops its scratch copy: git's list of copies has one lock (E-325: 4 of 84 replays broke on it)"""
    with open(Path(tempfile.gettempdir()) / "rm-history.lock", "w") as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        yield


def begin(stage):
    """a review or a sign-off failed on words: today's free checks read them first, then the finished pages"""
    return ("copy", "dry", "render", "loop", "review", "certify", "done") if stage in ("loop", "review", "certify", "done") else NAMES[NAMES.index(stage):]


def mend(sb, d, slug, env):
    """what a build's repair round settles by code after a failed render, before any model is asked → what it did. Without it two finished
    covers stopped on a "Swipe →" no ink could make readable, which a real build leaves off (E-466)"""
    if not (d / "audit.txt").is_file():
        return []
    r = subprocess.run([sys.executable, "engine/autofix.py", slug, "--no-audit"], cwd=sb, env=env, capture_output=True, text=True)
    return [x for x in r.stdout.splitlines() if x.startswith(("slide ", "recomposed "))] if r.returncode == 0 else []


def one(row, fast=False, keep=None):
    if not row["testable"]:
        return {"id": row["id"], "original": "untested", "completed": False, "stopped_at": "", "lines": []}
    import edition_case as ec
    import rehearse as rh
    os.environ.update(REQ="history", GITHUB_RUN_ID="1", GITHUB_RUN_ATTEMPT="1")
    work, studio, relay, first = Path(tempfile.mkdtemp(prefix="history-")), None, None, None
    lend_pictures(work / "lent")
    with alone():
        slug, sb = row["slug"], rh.scratch(row["slug"], keep)
    try:
        d = lay(row, sb)
        of_its_day(row, sb)
        rh.on_controller(sb, slug)
        rows = [r for r in read(INDEX)["builds"] if r["slug"].split("-")[0] == slug.split("-")[0]]
        ec.switches(sb, slug, max(rows, key=lambda r: r["id"])["slug"])      # the switches a new post of this kind runs with
        got, review = answers(d, row, work / "answers")
        ec.write(work / "web.json", pages(d))
        ec.offline_web(sb)
        ec.own_faces(sb)
        sys.path.insert(0, str(sb / "engine"))
        relay, plans, opus = ec.Relay(work / "answers"), list(got.get("plan") or ["{}"]), list(got.get("creative") or [])
        studio = rh.Studio(sb, slug, rh.creative_answer(sb, slug, borrow=lend_cover(sb, slug)), rh.review_answer(slug, True, phrases=rh.seen_before(sb, slug)))
        good, others = studio.review, studio.reply
        if review and row["stage"] == "review":
            studio.review = (review["results"], review.get("result") or "") if isinstance(review, dict) and review.get("results") else good

        def reply(role, brief):
            queue = {"coordinator-call": plans, "creative-call": opus}.get(role)
            if not queue:
                return others(role, brief)
            studio.calls.append((role, len(brief)))
            return {"model": "stand-in", "result": ec.take(queue)}
        studio.reply = reply
        import produce
        env = {**rh.clean_env(studio.sock), "RM_CASE": str(work), "RM_FLASH_RELAY": relay.url}
        (sb / f"studio/jobs/{slug}.json").unlink(missing_ok=True)
        subprocess.run([sys.executable, "engine/jobs.py", "start", slug, "rehearsal", "--pipeline", "carousel"], cwd=sb, env=env, capture_output=True)
        todo = begin(row["stage"])
        done, original, mended = [], "", []
        stages = [s for s in produce.stages_for(slug) if s.name in todo]
        while stages:
            st = stages.pop(0)
            need = ANSWERS.get(st.name)               # past the stop, a cover plan may be a stand-in: only "whole post finished" rests on it
            if need and need not in got and (need != "creative" or st.name == row["stage"]):
                first = first or (st.name, [f"the {st.name} answer of that build was not saved, so nothing can stand in for it"])
                break
            cmd = [produce.fill(x, slug) for x in st.cmd]
            cmd[0] = sys.executable if cmd[0] == "python3" else cmd[0]
            step_env = {**produce.stage_env(st, env), "PATH": f"{Path(sys.executable).parent}:{env.get('PATH', '')}"}
            r = subprocess.run(cmd, cwd=sb, env=step_env, capture_output=True, text=True)
            ok = r.returncode == 0
            if not ok and st.name == "review":        # produce.run: only the reader's own stumbles left → done as needs-repair
                ok = subprocess.run([sys.executable, "-c", rh.READER, slug], cwd=sb, env=step_env, capture_output=True).returncode == 0
            if ok:
                done.append(st.name)
                if fast and st.name == row["stage"]:
                    break
                continue
            if st.name == "render" and not mended and (mended := mend(sb, d, slug, step_env)):
                stages.insert(0, st)
                continue
            lines = rh.lines_of(sb, slug, st.name, r.stdout + r.stderr)[-8:]
            reviewed = st.name == "review" and studio.review is not good
            first = first or (st.name, lines)
            if not reviewed or fast:
                break
            unlooked(d)
            studio.review = good                      # the saved review is told; whether the rest of the post would finish is the second figure
            stages.insert(0, st)
        original = judge(row, *(first or ("", [])), looked=bool(review))
        return {"id": row["id"], "original": original, "completed": "done" in done, "stopped_at": first[0] if first else "", "passed": done,
                "lines": [re.sub(r"/\S*/(?=studio/|engine/)", "", " ".join(x.split()))[:260] for x in (first[1] if first else [])]}
    finally:
        if studio:
            studio.close()
        if relay:
            relay.close()
        shutil.rmtree(work, ignore_errors=True)
        if not keep:
            with alone():
                rh.git("worktree", "remove", "--force", str(sb))
            shutil.rmtree(sb.parent, ignore_errors=True)


# ---- all of them, and the scorecard ----------------------------------------------------------------------------------------------

def child(row, fast, env):
    t0 = time.time()
    if not row["testable"]:
        return one(row)
    for wait in (5, 20, 0):             # git was busy elsewhere for a moment: the card of 26 Dec 04:50 IST counted a build as broken for it (E-443)
        try:
            r = subprocess.run([sys.executable, "-W", "ignore", __file__, "one", row["id"], *(["--fast"] if fast else [])], cwd=ROOT, env=env,
                               capture_output=True, text=True, timeout=LIMIT_S)
            got = next((json.loads(x[7:]) for x in r.stdout.splitlines() if x.startswith("RESULT ")), None)
            why = (r.stderr.strip().splitlines() or ["no output"])[-1][:240]
        except subprocess.TimeoutExpired:
            got, why = None, f"no result in {LIMIT_S // 60} minutes"
        if got or not wait or "git process" not in why:
            break
        time.sleep(wait)
    got = got or {"id": row["id"], "original": "untested", "completed": False, "stopped_at": "", "lines": ["the replay itself broke: " + why], "broken": True}
    return {**got, "seconds": round(time.time() - t0)}


FIRST = "build-20261225-19"         # the 104 builds that had failed by the evening of 25 December, before the list began to grow with new posts


def first_list(builds):
    """the same old builds on every card. The headline rose from 21 of 104 to 43 of 156 in a day, mostly because newer builds joined (E-527)"""
    old = [r for r in builds if r["id"] < FIRST]
    newest = {r["slug"]: r for r in old}
    return {"builds": len(old), "cleared": sum(r["original"] == "cleared" for r in old), "completed_builds": sum(bool(r.get("completed")) for r in old),
            "posts": len(newest), "completed_posts": sum(bool(r.get("completed")) for r in newest.values())}


def score(rows, results, fast, before):
    """the scorecard: builds by result, posts finished, and what got better or worse since the last one"""
    before = before if before.get("tools") == list(TOOLS) else {}    # a card made without a build's tools is nothing to compare with (E-327)
    was = {r["id"]: r for r in before.get("builds") or []}
    by = {r["id"]: r for r in rows}
    out = []
    for g in results:
        row = by[g["id"]]
        old = was.get(g["id"]) or {}
        if fast:                                      # a fast run says nothing about the whole post: the last full run's word stands
            g = {**g, "completed": bool(old.get("completed"))}
        out.append({"slug": row["slug"], "at": row["at"], "stage": row["stage"], "outage": row["outage"], "cause": row["cause"][:200], **g})
    ids = {g["id"] for g in out}
    out = sorted([r for r in was.values() if r["id"] not in ids] + out, key=lambda r: r["id"])
    fair = [r for r in out if r["original"] not in ("unsaved", "untested")]
    newest = {r["slug"]: r for r in out}
    worse = [r["id"] for r in out if not r.get("broken") and (           # a replay that broke says nothing about the engine (E-602)
             was.get(r["id"], {}).get("original") in ("cleared", "earlier") and r["original"] in ("open", "other")
             or not fast and was.get(r["id"], {}).get("completed") and not r["completed"])]
    return {"about": "Every carousel build since 22 December 2026 whose record in studio/schedule/build says failed or dead (a provider was out), replayed free on the engine of this commit", "engine": git("rev-parse", "--short=9", "HEAD").stdout.strip(),
            "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "full": not fast, "tools": list(TOOLS),
            "original": {k: sum(r["original"] == k for r in out) for k in RESULTS}, "first_list": first_list(out), "builds_failed": len(out), "builds_fair": len(fair),
            "completed_builds": sum(r["completed"] for r in out),
            "completed_posts": sorted(s for s, r in newest.items() if r["completed"]), "posts": len(newest),
            "broken": [r["id"] for r in out if r.get("broken")], "worse": worse, "better": [r["id"] for r in out if was.get(r["id"], {}).get("original") in ("open", "other") and r["original"] in ("cleared", "earlier")],
            "still_stops": Counter(r["stopped_at"] for r in fair if r["original"] in ("open", "other")), "builds": out}


def headline(card):
    o, f = card["original"], card.get("first_list") or first_list(card.get("builds") or [])
    return (f"{card['builds_failed']} failed builds of {card['posts']} posts · original stop: {o['cleared']} cleared, {o['earlier']} now stopped earlier and free, "
            f"{o['open']} open, {o['other']} on another finding, {o['review']} need a paid review, {o['outage']} provider outages, {o['unsaved']} whose answer was not saved, {o['untested']} no fair replay · "
            f"whole post finished offline: {card['completed_builds']} builds, {len(card['completed_posts'])} of {card['posts']} posts · "
            f"the first {f['builds']} alone: {f['cleared']} cleared, {f['completed_builds']} builds and {f['completed_posts']} of {f['posts']} posts finished")


TOOLS = ("ffmpeg", "tesseract", "pdftotext")


def tools():
    """the programs a build has and a replay needs: without them its own checks refuse a good post, and that is no result"""
    lost = [t for t in TOOLS if not shutil.which(t)]
    if lost:
        raise SystemExit("✗ the replay needs " + ", ".join(lost) + ", as a build has: nothing was replayed")


def run(env, story="", jobs=3, fast=False, shard=""):
    """→ the scorecard; env: carousel_replay.fenced()'s, so a replay cannot reach a provider"""
    tools()
    rows = read(INDEX).get("builds") or []
    want = [r for r in rows if story in r["id"]]
    if shard:                                         # "2/4": every fourth build from the second, for four machines at once
        n, of = map(int, shard.split("/"))
        want = want[n - 1::of]
    fetch(want)
    with ThreadPoolExecutor(jobs) as pool:
        results = []
        for g in pool.map(lambda r: child(r, fast, env), want):
            results.append(g)
            print(f"{'✓' if g['original'] in ('cleared', 'earlier') else '·'} history · {g['id']} · original: {g['original']} · whole post: "
                  f"{'not run' if fast else 'done' if g['completed'] else 'stops at ' + (g['stopped_at'] or '?')}", flush=True)
    return keep(rows, results, fast) if not shard else score(rows, results, fast, {}) | {"results": results}


def keep(rows, results, fast):
    card = score(rows, results, fast, read(SCORE))
    SCORE.parent.mkdir(parents=True, exist_ok=True)
    SCORE.write_text(json.dumps(card, ensure_ascii=False, indent=1) + "\n")
    return card


ENGINE = ("engine/*.py", "engine/*.json", "engine/runtime", "studio/glossary.json", "studio/model-routing.json")     # what the workflow's push watches


def due():
    """→ why the scorecard is behind main, or "". GitHub starts no workflow for a merge a bot made, and most builds' fixes land that way: on
    25 December the evening's engine changes went in that way and none was replayed (E-365)"""
    card, rows = read(SCORE), read(INDEX).get("builds") or []
    r = git("diff", "--name-only", str(card.get("engine")), "HEAD", "--", *ENGINE) if card.get("engine") else None
    if r is None or r.returncode:
        return "no scorecard to compare with"
    changed = [f for f in r.stdout.split() if not Path(f).name.startswith("test_")]
    new = len(rows) - card.get("builds_failed", 0)
    return " · ".join(filter(None, [f"{len(changed)} engine file(s) changed since {card['engine']}" if changed else "", f"{new} new failed build(s)" if new > 0 else ""]))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=("collect", "one", "merge", "due"))
    ap.add_argument("id", nargs="*")
    ap.add_argument("--fast", action="store_true")
    ap.add_argument("--keep")
    a = ap.parse_args()
    if a.cmd == "collect":
        rows = collect()
        print(f"{len(rows)} failed builds of {len({r['slug'] for r in rows})} posts, {sum(r['testable'] for r in rows)} can be replayed → {INDEX.relative_to(ROOT)}")
        return
    if a.cmd == "due":
        print(due())
        return
    if a.cmd == "merge":                              # the shards' --json reports → one scorecard; exit 1 when something got worse
        parts = [read(f)["history"] for f in a.id]
        card = keep(read(INDEX)["builds"], [g for p in parts for g in p["results"]], not all(p["full"] for p in parts))
        print(headline(card) + "".join(f"\nworse than last time: {x}" for x in card["worse"]) + "".join(f"\nthe replay itself broke: {x}" for x in card["broken"]))
        sys.exit(1 if card["worse"] or card["broken"] else 0)
    row = next(r for r in read(INDEX)["builds"] if r["id"] == a.id[0])
    print("RESULT " + json.dumps(one(row, a.fast, a.keep), ensure_ascii=False))


if __name__ == "__main__":
    main()
