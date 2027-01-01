#!/usr/bin/env python3
"""engine/rehearse_crash.py — a build killed at every paid answer and every stage, resumed each time, and what the providers were
asked for counted (audit of 2026-12-23, P0 6: "resume without repeating completed model calls or purchasing existing images").

The real controller (produce.run, facts to done) builds a brand-new post in a scratch copy (engine/rehearse.py), first without a stop,
then with one stop after another. Stand-ins answer for DeepSeek, Sol, Opus, Sonnet, Seedream and Seedance from work already paid for;
nothing is bought. A stop is SIGKILL for the whole build. Before each resume the scratch copy becomes what the next GitHub run checks
out: the committed files alone, every file time new, no ignored file and no temporary one.

  in flight:<who>#n     the request reached the provider, the build died before the answer: one more request is the only way on
  arrived:<who>#n       the picture or clip is saved, the build never heard of it
  rendering:seedance#n  the clip's task id is saved, the clip is not ready
  answered:<step>#n     the model's reply is saved, nothing was made of it
  step:<stage>#n        between two commands of one stage
  finished:<stage>      the stage's files are written, its checkpoint does not say done yet

  python3 engine/rehearse_crash.py <slug>          slug: a post with saved facts, plan, slides and creative answers (.paid-calls.json)
      --review repair                              the first review finds a line, the cover's claim and the loop at fault
      --redo facts,plan                            the build request asks for these stages again (controller_redo)
      --lost                                       the machine goes too: nothing reaches main, the next run has only what was pushed
                                                   while the build ran (engine/run_save.py); one request a stop may be lost with it
      --whole                                      only the build without a stop: facts to done on the saved replies
      --only <text>                                only the stops whose name matches (a pattern: "repair|review")
      --json <file>                                every request, stop and extra purchase as data

Exit 0 = the resumed build finished and asked for nothing twice, the requests lost in flight apart. About 15 minutes.
"""
import argparse
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import threading
import time
from collections import Counter
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import rehearse
from rehearse import ROOT, git

REQ = "build-crash-rehearsal"
MODELS = {"creative-call": "opus", "coordinator-call": "sol", "cold-reader": "sonnet"}

HOOK = '''"""the stops of engine/rehearse_crash.py (scratch copy only)"""
import json, os, signal
def at(name):
    log = os.environ.get("CRASH_LOG")
    if not log:
        return
    if name not in open(log).read().splitlines():
        with open(log, "a") as f:
            f.write(name + "\\n")
    if name == os.environ.get("CRASH_AT"):
        os.killpg(os.getpgid(0), signal.SIGKILL)
'''
PAID = '''

_write_json = write_json


def write_json(path, data):
    _write_json(path, data)
    import crash_hook
    rows = list(data.items()) if Path(path).name == ".paid-calls.json" else []
    if rows and rows[-1][1].get("status") == "answered":
        step = rows[-1][1]["step"]
        crash_hook.at(f"answered:{step}#{sum(r.get('step') == step for _, r in rows)}")
'''
READ = '''

def read(url):
    """the articles the post was made from; a live page never reads the same twice (adverts, "updated 2 min ago")"""
    import os, time
    rows = json.loads(Path(os.environ["CRASH_ARTICLES"]).read_text())
    if url not in rows:
        raise ReadError("the stand-in has no such article")
    r = rows[url]
    return {**r, "paragraphs": r["paragraphs"] + [f"Updated at 9.{time.time_ns() % 1000:03d} am, 1,204 people reading."]}, "stand-in"
'''
GIFT = '''

def fetch(timeout=15):
    """the saved reading, a little higher or lower each time it is taken"""
    import os, time
    r = json.loads(os.environ["CRASH_GIFT"])
    now = num(r["value"]) + time.time_ns() % 9
    r.setdefault("previousClose", r.get("oldClose"))
    return {**parse({"giftnifty": {"LASTPRICE": now, "DAYCHANGE": now - num(r["previousClose"])}}),
            "at": r["at"], "source": r["source"]}, None
'''
DRIVER = '''
import json, os, subprocess, sys
sys.path.insert(0, "engine")
import crash_hook, produce
slug, redo = sys.argv[1], tuple(x for x in sys.argv[2].split(",") if x)
real, write = subprocess.run, produce.atomic
FREE = ("engine/readiness.py", "engine/market_gate.py", "engine/morning.py")        # live market data: not this rehearsal's subject

def run(cmd, *a, **k):
    if isinstance(cmd, list) and len(cmd) > 1 and cmd[1] in FREE:
        return subprocess.CompletedProcess(cmd, 0, "", "")
    if isinstance(cmd, list) and cmd[:2] == ["sh", "-c"] and " && " in cmd[2]:
        done = None
        for n, part in enumerate(cmd[2].split(" && "), 1):
            if done:
                crash_hook.at(f"step:{STAGE[0]}#{n - 1}")
            done = real(["sh", "-c", part], *a, **k)
            if done.returncode:
                break
        return done
    return real(cmd, *a, **k)

STAGE = [""]
def atomic(path, data):
    name = path.name.removeprefix(".produce-").removesuffix(".json")
    if path.name.startswith(".produce-") and data.get("status") == "running":
        STAGE[0] = name
    if path.name.startswith(".produce-") and data.get("status") == "done" and not data.get("stale") and name not in produce.ALWAYS + ("selection",):
        crash_hook.at(f"finished:{name}")
    write(path, data)

subprocess.run, produce.atomic = run, atomic
import run_save
run_save.restore(slug)
produce.ensure_job(slug)
rows = produce.run(slug, redo=redo)
print("ROWS " + json.dumps([[r.step, r.status, r.problems[:6]] for r in rows], ensure_ascii=False))
'''


class Providers(rehearse.Studio):
    """every paid answer of a build; the same question gets the same answer. `asked`: each request that reached a provider"""

    def __init__(self, sb, slug, answers, creative, review, log):
        sys.path.insert(0, str(sb / "engine"))
        import seedance
        make = seedance.generate
        super().__init__(sb, slug, creative, review)
        def generate(root, directory, key, slug, spec, **k):
            self.spec = spec
            return make(root, directory, key, slug, spec, **k)
        seedance.generate, seedance._call, seedance.download = generate, self.task, self.clip
        seedance.POLL_S = 0
        self.answers = {k: list(v) for k, v in answers.items()}
        self.log, self.findings, self.die, self.build, self.arrived = log, 0, "", None, {}
        self.seen, self.asked, self.tasks, self.lock = {}, [], {}, threading.RLock()
        self.server.handle_error = lambda *_: None                       # a killed build leaves its socket open
        outer = self

        class Relay(BaseHTTPRequestHandler):
            def do_POST(self):
                body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
                got = json.dumps(outer.deepseek(body), ensure_ascii=False).encode()
                self.send_response(200)
                self.send_header("Content-Length", str(len(got)))
                self.end_headers()
                self.wfile.write(got)

            def log_message(self, *_):
                pass
        self.http = ThreadingHTTPServer(("127.0.0.1", 0), Relay)
        self.http.handle_error = lambda *_: None
        threading.Thread(target=self.http.serve_forever, daemon=True).start()
        self.relay = f"http://127.0.0.1:{self.http.server_port}"

    def at(self, name):
        with self.lock:
            if name not in self.log.read_text().splitlines():
                with self.log.open("a") as f:
                    f.write(name + "\n")
        if name == self.die and self.build:
            os.killpg(self.build.pid, signal.SIGKILL)
            return True
        return False

    def reached(self, who, what):
        """a request is billed the moment it arrives"""
        with self.lock:
            self.asked.append((who, what))
            n = sum(a[0] == who for a in self.asked)
        if n == 1 or self.die.startswith(f"in flight:{who}"):           # once per provider: the way back is the same for each request
            return self.at(f"in flight:{who}#1") and n
        return False

    def once(self, who, question, answer):
        lost = self.reached(who, question[:400])
        with self.lock:
            if question not in self.seen:
                self.seen[question] = answer()
        return {"error": "lost"} if lost else self.seen[question]

    def next(self, step):
        rows = self.answers.get(step) or []
        if not rows:
            raise SystemExit(f"{self.slug} holds no saved {step} answer")
        return rows.pop(0) if len(rows) > 1 else rows[0]

    def deepseek(self, body):
        system, text = body["system"], body["messages"][0]["content"]
        said = lambda data: {"content": [{"type": "text", "text": json.dumps(data, ensure_ascii=False)}], "usage": {"input_tokens": 1, "output_tokens": 1}}  # noqa: E731
        if system.startswith("You build the fact table"):
            step = "facts-reserve" if "These stories are already covered" in text else "facts"
            return self.once(f"deepseek {step}", text, lambda: self.next(step))
        if system.startswith("You write the slides"):
            return self.once("deepseek slides", text, lambda: said({"slides": self.next("slides")[0]}))
        if system.startswith("You fix the words"):
            return self.once("deepseek repair", text, lambda: said({"slides": reworded(text)}))
        self.reached("deepseek ?", system[:200])
        return said({})

    def reply(self, role, brief):
        if role == "coordinator-call":
            return self.once("sol", brief, lambda: {"model": "stand-in", "result": self.next("plan")})
        if role == "creative-call":
            return self.once("opus", brief, lambda: {"model": "stand-in", "result": json.dumps(self.answer, ensure_ascii=False)})
        if role == "cold-reader":
            return self.once("sonnet", brief, self.reading)
        got = super().reply(role, brief)                                   # the picture or clip is on disk now
        if role in ("seedream-image", "seedance-video") and not got.get("error") and not got.get("reused"):
            who = role.split("-")[0]
            names = self.arrived.setdefault(who, [])
            if got["path"] not in names:                                   # one lost with its machine arrives again under the same number
                names.append(got["path"])
            self.at(f"arrived:{who}#{names.index(got['path']) + 1}")
        return got

    def reading(self):
        parts, whole = self.review
        if self.findings:
            self.findings -= 1
            parts, whole = rehearse.repair_findings(self.sb, self.slug, parts)
        return {"model": "stand-in", "results": parts, "result": whole}

    def image(self, key, payload):
        if self.reached("seedream", payload["prompt"][:400]):
            raise self.seedream.OutcomeUnknown("lost")
        return super().image(key, payload)

    def task(self, key, url, body=None):
        if body is None:
            return {"status": "succeeded", "content": {"video_url": "https://example.invalid/clip"}, "frames": 97}
        if self.reached("seedance", json.dumps(body)[:400]):
            raise self.seedance.OutcomeUnknown("lost")
        self.tasks["n"] = self.tasks.get("n", 0) + 1
        return {"id": f"task-{self.tasks['n']}"}

    def clip(self, url):
        if self.at(f"rendering:seedance#{self.tasks.get('n', 0)}"):
            raise self.seedance.ImageError("lost")
        made = self.sb / self.video(self.sb, self.work, "", self.slug, {**self.spec, "name": "stand-in-take"})["path"]
        data = made.read_bytes()
        made.unlink()
        return data + bytes([self.tasks.get("n", 0) % 256])               # two takes are never the same file

    def close(self):
        self.http.shutdown()
        super().close()


def reworded(message):
    """the repair round's answer: other words, the same figures (as in engine/rehearse.py ROUND)"""
    out = {}
    for r in json.loads(message.split("Slides to fix:\n", 1)[1].rsplit("\n\nReturn", 1)[0]):
        s = r["slide"]
        if r["n"] == 1:
            last = s["claim"][-1].split()
            out["1"] = {"set": {"claim": s["claim"][:-1] + [" ".join(last[:-1] if len(last) > 2 else last[::-1])]}}
            continue
        k = next(k for k in ("copy", "bullets", "items", "rows") if s.get(k))
        out[str(r["n"])] = {"set": {k: s[k][1:] + s[k][:1] if len(s[k]) > 1 else [s[k][0].rstrip(".") + " now."]}}
    return out


def predates(sb, slug):
    """a story saved before the early word checks may break them: its replies are fixed, so the check is off for it here and says so"""
    import early_checks
    m = sb / "studio/model-routing.json"
    import allocation
    post = sb / "studio/carousels" / slug
    spec, notes = json.loads((post / "carousel.json").read_text())["slides"], (post / "notes.md").read_text()
    said = early_checks.words(spec) or {0: allocation.check({"slides": [{**s, "n": n} for n, s in enumerate(spec, 1)]}, notes)}
    said = {n: p for n, p in said.items() if p} or ({0: ["more slides than stories"]} if allocation.slides(notes)[0] != len(spec) else {})
    route = json.loads(m.read_text())
    named = route["primary"]["economics"]["budget"]["phase_slugs"].get(early_checks.PHASE) or []
    more = route["primary"]["economics"]["budget"]["phase_slugs"].get("12_reserve_stories") or []
    if slug in more and not rehearse.saved_answers(sb / "studio/carousels" / slug, "facts-reserve"):
        more.remove(slug)                             # built before reserve stories: no saved reply answers that call
        m.write_text(json.dumps(route, indent=1, ensure_ascii=False) + "\n")
    if said and slug in named:
        named.remove(slug)
        m.write_text(json.dumps(route, indent=1, ensure_ascii=False) + "\n")
        print("saved before the early word checks, which would send it back: " + "; ".join(f"slide {n}: {p[0]}" for n, p in said.items()), flush=True)


class Scratch:
    """a brand-new post on the controller, and what the next run checks out after a kill"""

    def __init__(self, slug, work):
        self.slug, self.work = slug, work
        self.sb = sb = rehearse.scratch(slug, work / Path(work).name)
        post = sb / "studio/carousels" / slug
        self.answers = {"facts-reserve": rehearse.saved_answers(post, "facts-reserve"), **written(post)}
        self.answers["facts"] = [r for r in rehearse.saved_answers(post, "facts") if r not in self.answers["facts-reserve"]]
        self.creative = rehearse.creative_answer(sb, slug)
        self.articles = work / "articles.json"
        self.articles.write_text(json.dumps(articles(post)))
        gift = post / "gift-nifty.json"
        self.gift = gift.read_text() if gift.is_file() else "{}"
        rehearse.on_controller(sb, slug)
        predates(sb, slug)
        (sb / "engine/crash_hook.py").write_text(HOOK)
        for f, more in (("paid_calls.py", PAID), ("article.py", READ), ("gift_nifty.py", GIFT)):
            text = (sb / "engine" / f).read_text()
            cut = text.index('\nif __name__ == "__main__"')
            (sb / "engine" / f).write_text(text[:cut] + more + text[cut:])
        (sb / "driver.py").write_text(DRIVER)
        for old in (post, sb / "studio/posters" / f"{slug}-cover"):
            shutil.rmtree(old, ignore_errors=True)
        (sb / f"studio/jobs/{slug}.json").unlink(missing_ok=True)
        (sb / f"studio/readiness/{slug}.json").parent.mkdir(parents=True, exist_ok=True)
        (sb / f"studio/readiness/{slug}.json").write_text("{}\n")
        post.mkdir(parents=True)
        (post / "market-gate.json").write_text("{}\n")
        self.save("start")
        self.start = git("rev-parse", "HEAD", cwd=sb).stdout.strip()

    def save(self, why):
        """"Save to main" of the dead run, then the next run's checkout"""
        env = {**os.environ, "GIT_AUTHOR_NAME": "rehearsal", "GIT_AUTHOR_EMAIL": "r@example.invalid", "GIT_COMMITTER_NAME": "rehearsal",
               "GIT_COMMITTER_EMAIL": "r@example.invalid"}
        lock = Path(git("rev-parse", "--git-dir", cwd=self.sb).stdout.strip())
        for f in (lock if lock.is_absolute() else self.sb / lock).glob("*.lock"):
            f.unlink()
        for c in (["add", "-A", "--sparse"], ["commit", "-q", "--no-verify", "--allow-empty", "-m", why], ["clean", "-fdXq"]):
            r = git(*c, cwd=self.sb, env=env)
            if r.returncode:
                raise SystemExit(f"git {c[0]}: {r.stderr.strip()[-300:]}")
        now = time.time()
        for kind in ("carousels", "posters"):
            for f in (self.sb / "studio" / kind).glob(f"{self.slug}*/**/*"):
                os.utime(f, (now, now))

    def reset(self):
        git("reset", "-q", "--hard", self.start, cwd=self.sb)
        git("clean", "-fdxq", cwd=self.sb)


def written(post):
    """the planner's and the words call's answers that lead to the post as it is saved today (their first answers predate checks added
    since). Each comes in two parts, like most real ones: a first answer the engine sends back, then the correction"""
    import editorial_coordinator as ec
    import slide_build
    spec = json.loads((post / "carousel.json").read_text())
    plan = None
    for raw in rehearse.saved_answers(post, "plan"):
        plan = ec.patch_plan(plan, ec.parse(raw)) if plan else ec.parse(raw)
    if not plan:
        raise SystemExit("the post holds no saved plan answer")
    body = ("copy", "bullets", "items", "rows")
    notes = (post / "notes.md").read_text()
    raw = json.loads(json.dumps(plan))
    for p, s in zip(plan["slides"], spec["slides"]):
        first = {k: p.get(k) for k in ("heading", "dek")}
        for k in ("component", "cite", "who", "dek", "block"):
            if s.get(k):
                p[k] = s[k]
        p["heading"] = s.get("title") or s.get("heading")
        known = ec.nums(ec.fact_with_values(ec.fact_text(notes, p.get("cite"))))
        for k, was in first.items():                 # a repair may open a second fact for a slide; the planner had only the one it cites
            if was and p["n"] < len(spec["slides"]) and not ec.nums(p.get(k)) <= known and ec.nums(was) <= known:
                p[k] = was
        for k in body:
            if p["n"] not in (1, len(spec["slides"])):
                p.pop(k, None)
    plan["picks"] = spec["picks"]
    plan["structure"]["HOOK"] = plan["slides"][0]["heading"]
    plan["follow"] = {"slide3": spec["slides"][2]["follow"], "last": spec["slides"][-1].get("line") or spec["slides"][-1]["heading"]}
    if not ec.validate(json.loads(json.dumps(raw)), len(spec["slides"]), notes, post.name):
        plan = raw                              # the planner's own answer still passes: a repair may have written what no plan may (premarket-2026-12-24)
    words = {str(n): {k: s[k] for k in slide_build.FIELDS if s.get(k)} for n, s in enumerate(spec["slides"], 1) if s.get("builtBy") == "slide_build"}
    for w in words.values():                                             # the sentence code adds at every save is not the model's
        if w.get("copy"):
            w["copy"] = [x for x in w["copy"] if "GIFT Nifty" not in str(x)]
    # a repair opened a second fact for a slide and used its figure; the first writer had the one fact, so such a line was not its own
    cite = {p["n"]: p.get("cite") for p in plan["slides"]}
    for n, w in words.items():
        known = ec.nums(ec.fact_with_values(ec.fact_text(notes, cite[int(n)])))
        for k in body:
            if isinstance(w.get(k), list):
                kept = [x for x in w[k] if ec.nums(json.dumps(x, ensure_ascii=False)) <= known]
                bare = lambda x: re.sub(r"[₹$]?\d[\d,.]*%?(?: crore| lakh)?\s*", lambda m: m[0] if ec.nums(m[0]) <= known else "", x)  # noqa: E731
                w[k] = kept or [bare(x) if isinstance(x, str) else x for x in w[k]]
    last = max(words, key=int)
    say = lambda x: json.dumps(x, ensure_ascii=False)  # noqa: E731
    return {"plan": [say({**plan, "picks": []}), say({"picks": plan["picks"]}), say(plan)],
            "slides": [[{n: w for n, w in words.items() if n != last}, {}], [{last: words[last]}, {}], [words, {}]]}


def articles(post):
    reg = json.loads((post / "sources.json").read_text())
    out = {}
    texts = sorted((post / "sources").glob("S*.md"))
    for r in reg:
        f = post / "sources" / f"{r['id']}.md"
        if r.get("ok"):
            f = f if f.is_file() else texts[0]            # its text was dropped as another outlet's copy: it is a copy here too
            head, _, body = f.read_text().partition("\n\n")
            out[r["url"]] = {"headline": r.get("headline"), "published": r.get("published"), "domain": r.get("domain"), "words": r.get("words"),
                             "paragraphs": [p.strip() for p in body.split("\n\n") if p.strip()]}
    return out


def build(sc, prov, n, die="", redo="", spare=""):
    """one GitHub run → (its stage rows, or None when it was killed; its output)"""
    os.environ.update(REQ=REQ, GITHUB_RUN_ID=str(n), GITHUB_RUN_ATTEMPT="1")
    env = {**rehearse.clean_env(prov.sock), "RM_FLASH_RELAY": prov.relay, "CRASH_LOG": str(prov.log), "CRASH_AT": die, "NO_PROXY": "127.0.0.1",
           "no_proxy": "127.0.0.1", "CRASH_ARTICLES": str(sc.articles), "CRASH_GIFT": sc.gift, "SLUG": sc.slug,
           **({"RM_SAVE_REMOTE": spare, "GIT_ALLOW_PROTOCOL": "file"} if spare else {}), "PATH": f"{Path(sys.executable).parent}:{os.environ.get('PATH', '')}"}
    out = sc.work / f"run-{n}.txt"
    prov.die = die
    with out.open("w") as f:
        prov.build = subprocess.Popen([sys.executable, "driver.py", sc.slug, redo], cwd=sc.sb, env=env, stdout=f, stderr=subprocess.STDOUT, start_new_session=True)
        prov.build.wait()
    prov.build = None
    text = out.read_text(errors="ignore")
    rows = next((json.loads(x[5:]) for x in text.splitlines() if x.startswith("ROWS ")), None)
    return rows, text


def ended(rows):
    return bool(rows) and rows[-1][0] == "done" and rows[-1][1] in ("done", "skipped")


def rehearsal(slug, review="pass", redo="", only="", keep=None, gone=False, whole_only=False):
    work = Path(keep) if keep else Path(tempfile.mkdtemp(prefix="crash-"))
    work.mkdir(parents=True, exist_ok=True)
    report = {"slug": slug, "review": review, "redo": redo, "stops": []}
    sc = Scratch(slug, work)
    try:
        def fresh_providers(name):
            log = work / f"{name}.log"
            log.write_text("")
            p = Providers(sc.sb, slug, sc.answers, sc.creative, rehearse.review_answer(slug, True), log)
            p.findings = int(review == "repair")
            return p
        prov, n = fresh_providers("whole"), 1
        t0 = time.time()
        rows, text = build(sc, prov, n, redo=redo)
        points, whole = prov.log.read_text().split("\n")[:-1], Counter(a[0] for a in prov.asked)
        prov.close()
        report.update(whole=dict(whole), rows=rows)
        print(f"without a stop: {round(time.time() - t0)} s · {', '.join(f'{v}× {k}' for k, v in whole.items())}", flush=True)
        if not ended(rows):
            print("the build does not finish without a stop, so there is nothing to compare with:\n" + "\n".join(f"  {r}" for r in (rows or [text[-1500:]])[-3:]))
            return {**report, "ok": False}
        if whole_only:
            return {**report, "ok": True}
        points = [p for p in points if re.search(only, p)]
        print(f"{len(points)} stops: " + ", ".join(points), flush=True)
        sc.reset()
        prov = fresh_providers("stopped")
        lost, told, spare = Counter(), Counter(), str(work / "spare.git") if gone else ""
        if gone:
            git("init", "-q", "--bare", spare)
        for p in points + [""]:
            n, t0, before = n + 1, time.time(), len(prov.asked)
            rows, text = build(sc, prov, n, p, redo, spare)
            kind = p.partition(":")[0]
            if rows is None and (kind == "in flight" or gone and kind in ("arrived", "answered", "rendering")) and len(prov.asked) > before:
                lost[prov.asked[-1][0]] += 1
            now = Counter(a[0] for a in prov.asked)
            extra = {k: v - whole[k] - lost[k] for k, v in now.items() if v - whole[k] - lost[k] > told[k]}
            told.update({k: v - told[k] for k, v in extra.items()})
            report["stops"].append({"at": p or "to the end", "killed": rows is None, "seconds": round(time.time() - t0),
                                    "asked": [a[0] for a in prov.asked[before:]], **({"too_many": extra} if extra else {}),
                                    **({"rows": rows} if rows is not None else {})})
            mark = "✗" if extra or (p and rows is not None) or (not p and not ended(rows)) else "✓"
            print(f"{mark} {p or 'to the end'} · {round(time.time() - t0)} s · {Counter(a[0] for a in prov.asked[before:]) or 'nothing asked'}"
                  + (f" · asked too often: {extra}" if extra else ""), flush=True)
            if rows is not None and p:
                print("    not killed there: " + "; ".join(f"{r[0]} {r[1]} {r[2][:3]}" for r in rows if r[1] not in ("done", "skipped"))[:900])
                if not ended(rows):
                    break
            if gone:
                sc.reset()
            else:
                sc.save(p or "end")
        prov.close()
        total = Counter(a[0] for a in prov.asked)
        report.update(asked=dict(total), lost=dict(lost), finished=ended(rows))
        report["ok"] = report["finished"] and not told and all(total[k] <= whole[k] + lost[k] for k in total) and all(s["killed"] for s in report["stops"][:-1])
        return report
    finally:
        if keep:
            print(f"scratch copy and every run's output: {work}")
        else:
            git("worktree", "remove", "--force", str(sc.sb))
            shutil.rmtree(work, ignore_errors=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("slug")
    ap.add_argument("--review", choices=("pass", "repair"), default="pass")
    ap.add_argument("--redo", default="")
    ap.add_argument("--only", default="")
    ap.add_argument("--whole", action="store_true")
    ap.add_argument("--keep")
    ap.add_argument("--json")
    ap.add_argument("--lost", action="store_true")
    a = ap.parse_args()
    rep = rehearsal(a.slug, a.review, a.redo, a.only, a.keep, a.lost, a.whole)
    if a.json:
        Path(a.json).write_text(json.dumps(rep, indent=1, ensure_ascii=False) + "\n")
    if "asked" in rep:
        print(f"{'PASS' if rep['ok'] else 'FAIL'} · {rep['slug']} · {len(rep['stops']) - 1} stops · asked {sum(rep['asked'].values())}, without a stop "
              f"{sum(rep['whole'].values())}, lost in flight {sum(rep['lost'].values())} · 0 paid")
    sys.exit(0 if rep["ok"] else 1)


if __name__ == "__main__":
    main()
