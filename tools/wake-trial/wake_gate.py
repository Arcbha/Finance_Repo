#!/usr/bin/env python3
"""wake_gate.py: decide what, if anything, should run now. Reads files only. Calls no model, no network, writes nothing.

  wake_gate.py <checkout> [--now ISO] [--rev GIT_REV] [--ledger ledger.json] [--conditions conditions.json] [--providers p.json] [--jobs j.json]

Prints one JSON object and exits with:
   0  NOTHING    sleep until "next_check"
  10  RUN        Python or GitHub can do it all (queue a post, start build-now). No Claude.
  20  CLAUDE     engineering work has its evidence. Start ONE new chat, after wake_claim.py says yes.
  30  TELL       a person must act (provider out of credit, post missed, work that failed twice). No Claude.
   2  UNSURE     a file is missing or broken. Tell a person. Never treated as "nothing".
The highest of these wins, but every action found is in "actions". The rules copy engine/schedule.py (_due, missed), engine/build_now.py
(waiting) and engine/jobs.py (autoqueue, cover pick, stall retry); test_wake_gate.py compares them with the engine's own answers."""
import argparse, hashlib, json, re, subprocess, sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

IST = ZoneInfo("Asia/Kolkata")
DAYS = ["mon", "tue", "wed", "thu", "fri", "sat", "sun"]
GITHUB_KINDS = {"carousel", "poster", "premarket", "postmarket", "menu", "midday", "evening", "flowviz"}
RANK = {"NOTHING": 0, "RUN": 1, "CLAUDE": 2, "TELL": 3, "UNSURE": 4}
EXIT = {"NOTHING": 0, "RUN": 10, "CLAUDE": 20, "TELL": 30, "UNSURE": 2}
MIN = lambda n: timedelta(minutes=n)
RUNNER_DEAD, STALL, PICK, WORKER, GRACE, STUCK = MIN(180), MIN(60), MIN(60), MIN(30), MIN(10), MIN(180)
WAITING = ("pending", "running", "limited", "retry")
WORKER_STALL = re.compile(r"call.?cap|call limit|\bturns\b|tool-call limit|budget|Sol coordinator|no report|without a completion|rate.?limit|usage limit|"
                          r"needs the Sol|timed? ?out|no output|role.?server|socket|HTTP 5\d\d|overloaded|crash", re.I)
EDITOR_ASK = re.compile(r"COVER OPTIONS|\?\s*$|editor (to|must|should)|credits|sign-?off|which ", re.I)
SPENT = re.compile(r"token (?:cap|limit|budget)|budget (?:spent|exhausted|reached)|Flash limit reached|reached [0-9,]+ tokens", re.I)
CREDIT = re.compile(r"\b402\b|insufficient balance|\b403\b.*billing|billing.*\b403\b|out of credit", re.I)
VOLATILE = {"added", "status", "by"}
CHANGES_THE_ASK = ("note", "item", "cover_only", "reference_actions", "prefer", "trial", "controller_redo", "controller_keep")


class Broken(Exception):
    """a file the decision needs is missing or unreadable"""


class Folder:
    def __init__(self, root): self.root = Path(root)
    def names(self, d, ext=".json"):
        p = self.root / d
        if not p.is_dir(): raise Broken(f"{d} is missing")
        return sorted(f"{d}/{x.name}" for x in p.iterdir() if x.name.endswith(ext))
    def text(self, p):
        try: return (self.root / p).read_text()
        except (OSError, UnicodeError) as e: raise Broken(f"{p}: {type(e).__name__}")
    def json(self, p):
        try: return json.loads(self.text(p))
        except ValueError: raise Broken(f"{p} is not valid JSON")


class Commit(Folder):
    """the same files as they stood at one commit, for replays"""
    cache, pipes = {}, {}
    def __init__(self, root, rev):
        self.root, self.tree = root, {}
        for l in subprocess.run(["git", "-C", str(root), "ls-tree", "-r", rev, "--", "studio/schedule", "studio/jobs", "studio/token-plan",
                                 "studio/post-tokens.json"], capture_output=True, text=True, check=True).stdout.splitlines():
            m, p = l.split("\t"); self.tree[p] = m.split()[2]
    def names(self, d, ext=".json"):
        out = sorted(p for p in self.tree if p.rpartition("/")[0] == d and p.endswith(ext))
        if not out and not any(p.startswith(d + "/") for p in self.tree): raise Broken(f"{d} is missing")
        return out
    def text(self, p):
        if p not in self.tree: raise Broken(f"{p}: missing")
        b = self.tree[p]
        if b not in Commit.cache:
            q = Commit.pipes.get(self.root) or Commit.pipes.setdefault(self.root, subprocess.Popen(
                ["git", "-C", str(self.root), "cat-file", "--batch"], stdin=subprocess.PIPE, stdout=subprocess.PIPE))
            q.stdin.write(f"{b}\n".encode()); q.stdin.flush()
            n = int(q.stdout.readline().split()[2]); Commit.cache[b] = q.stdout.read(n + 1)[:-1].decode()
        return Commit.cache[b]


def when(s):
    """an ISO time with any offset, or None"""
    try: d = datetime.fromisoformat(str(s).replace("Z", "+00:00"))
    except ValueError: return None
    return d if d.tzinfo else d.replace(tzinfo=timezone.utc)


def mark(*parts):
    """same evidence, same fingerprint"""
    return hashlib.sha256(json.dumps(parts, sort_keys=True, default=str).encode()).hexdigest()[:16]


class Gate:
    def __init__(self, files, now, ledger=None, conditions=(), providers=None, jobs=None):
        self.f, self.now, self.ledger, self.conditions, self.providers = files, now, ledger or {}, conditions, providers or {}
        self.other_jobs = jobs or {}                                    # jobs.py all_jobs(): chats keep theirs on claude/ branches, not on main
        self.actions, self.quiet, self.later = [], [], []

    def add(self, verdict, what, why, *evidence):
        self.actions.append({"verdict": verdict, "do": what, "why": why, "fingerprint": mark(what, *evidence)})

    def hush(self, what, why): self.quiet.append(f"{what}: {why}")
    def at(self, t):
        if t and t > self.now: self.later.append(t)

    # ---- 1 posts whose time has come
    def posts(self):
        local = self.now.astimezone(IST)
        cfg = self.f.json("studio/schedule/recurring.json")
        try: runs = [r for r in cfg["runs"] if r.get("enabled", True)]
        except (KeyError, TypeError, AttributeError): raise Broken("recurring.json has no usable runs list")
        # one file says which days the market is shut; without it a holiday would look like a working day
        shut = set(self.holidays(local.year))
        started = {Path(p).stem for p in self.f.names("studio/schedule/runs")}
        for r in runs:
            for ahead in range(0, 8):                                   # today, then the next day it runs, for next_check
                day = local.date() + timedelta(days=ahead)
                if DAYS[day.weekday()] not in r.get("days", "mon,tue,wed,thu,fri").split(",") or r.get("market_days") and day.isoformat() in shut:
                    continue
                hh, mm = map(int, r["at"].split(":"))
                t = datetime(day.year, day.month, day.day, hh, mm, tzinfo=ZoneInfo(r.get("tz", "Asia/Kolkata")))
                if t > self.now: self.at(t); break
                rid = f"{day.isoformat()}-{r['id']}"
                if rid in started: continue
                if self.now <= t + MIN(r.get("late_after_min", 150)): self.add("RUN", f"start {rid}", f"due at {r['at']} IST", rid)
                else: self.add("TELL", f"missed {rid}", "its start window closed and nothing started it", rid)
        for p in self.f.names("studio/schedule/items") if self.has("studio/schedule/items") else []:
            it = self.f.json(p)
            if it.get("status") != "pending": continue
            t = when(it.get("run_at"))
            if not t: raise Broken(f"{p} has no usable run_at")
            if t > self.now: self.at(t)
            elif it.get("kind") in GITHUB_KINDS: self.add("RUN", f"start {it['id']}", "scheduled item is due", it["id"])
            else: self.add("TELL", f"start {it['id']}", f"a {it.get('kind')} has no clock of its own", it["id"])

    def has(self, d):
        try: self.f.names(d); return True
        except Broken: return False

    def holidays(self, year):
        c = self.f.json("studio/schedule/market-holidays.json")
        days = [d for v in c.values() if isinstance(v, list) for d in v] if isinstance(c, dict) else []
        local = self.now.astimezone(IST)
        for y in [year] + [year + 1] * ((local.month, local.day) >= (12, 20)):      # NSE publishes the next list in mid-December
            if not any(str(d).startswith(str(y)) for d in days): self.add("TELL", f"add NSE holidays {y}", f"no {y} holiday is listed", y)
        return days

    # ---- 2 build requests: start, wait, or already in hand
    def queue(self):
        reqs = self.reqs = [(Path(p).stem, self.f.json(p)) for p in self.f.names("studio/schedule/build")]
        live = [i for i, r in reqs if r.get("status") == "running" and (when(r.get("started")) or self.now) > self.now - RUNNER_DEAD]
        for i in live: self.at((when(dict(reqs)[i].get("started")) or self.now) + RUNNER_DEAD)
        ready = []
        for i, r in reqs:
            st = r.get("status", "pending")
            if st in ("pending", "queued"):
                twin = self.twin(i, r)
                if twin: self.hush(i, f"same request as {twin}")
                elif self.dead(r): self.hush(i, "its post is dead")
                else:
                    t = max(filter(None, (when(r.get("added")), when(r.get("kicked_at")))), default=None)
                    if t and timedelta(0) <= self.now - t < GRACE: self.at(t + GRACE); self.hush(i, "just added; its own push starts build-now")
                    else: ready.append((0, i, "waiting to start", t))
            elif st in ("limited", "retry"):
                t = when(r.get("retry_at"))
                if self.dead(r): self.hush(i, "its post is dead")
                elif t and t > self.now: self.at(t); self.hush(i, f"waits for its provider until {t.astimezone(IST):%d %b %H:%M}")
                else:
                    down = [n for n, ok in self.providers.items() if ok is False and n in json.dumps([r.get("error"), r.get("waiting")]).lower()]
                    if down: self.at(self.now + MIN(30)); self.hush(i, f"{down[0]} is still out (free check)")
                    else: ready.append((1, i, "its wait is over", t))
            elif st == "running" and i not in live and r.get("attempts", 1) < 3: ready.append((2, i, "its runner died", (when(r.get("started")) or self.now) + RUNNER_DEAD))
        ready.sort(key=lambda x: x[:2])
        for _, i, why, t in ready if not live else ():
            if t and self.now - t > STUCK: self.add("TELL", f"look at {i}", "ready for 3 hours and nothing starts it: check that GitHub Actions runs", i)
        if ready and live: self.hush(ready[0][1], f"{live[0]} is running and starts the next one itself")
        elif ready: self.add("RUN", "start build-now", f"{ready[0][1]}: {ready[0][2]} ({len(ready)} ready)", ready[0][1], dict(reqs)[ready[0][1]].get("attempts", 0))

    def dead(self, r):
        if r.get("by") not in ("auto-pick", "stall-retry", "auto-resume"): return False
        return self.jobs.get(r.get("slug"), {}).get("status") == "dead"

    def twin(self, i, r):
        for q, e in self.reqs:
            if q >= i or e.get("status") in ("failed", "dead"): continue
            if any(e.get(k) != v for k, v in r.items() if k not in VOLATILE) or any(e.get(k) and not r.get(k) for k in CHANGES_THE_ASK): continue
            a, b = when(e.get("finished")), when(r.get("added"))
            if e.get("status") == "done" and (not a or not b or a < b): continue
            return q

    # ---- 3 jobs that stopped, and covers waiting for a pick
    def stopped(self):
        rs = [r for _, r in self.reqs]
        for i, j in self.jobs.items():
            up, why, slug = when(j.get("updated")) or datetime(1970, 1, 1, tzinfo=timezone.utc), str(j.get("blocked", "")), j.get("id", i)
            mine = [r for r in rs if r.get("slug") == slug]
            if j.get("status") == "open" and j.get("where") == "chat" and str(j.get("branch", "")).startswith("claude/"):
                cont = [r for r in mine if r.get("kind") == "continue"]
                if any(r.get("status") in WAITING[:3] or r.get("from_updated") == j.get("updated") for r in cont): self.hush(slug, "already continued")
                elif up >= self.now - STALL: self.at(up + STALL)
                elif len(cont) >= 3: self.add("TELL", f"look at {slug}", "continued three times and still open", slug, j.get("updated"))
                else: self.add("RUN", f"continue {slug}", "its chat stopped an hour ago", slug, j.get("updated"))
            if j.get("status") != "blocked" or j.get("where") == "chat": continue
            m = re.match(r"COVER OPTIONS (\S+):", why)
            if m:
                post = m.group(1); its = [r for r in rs if r.get("slug") == post]
                if any(r.get("hold_cover") is True for r in its): self.hush(slug, "cover held for the editor")
                elif any(r.get("kind") == "revise" and (r.get("cover_only") or r.get("by") == "auto-pick" and r.get("status") in WAITING or
                         str(r.get("note", "")).startswith("Cover option") and (when(r.get("added")) or up) >= up) for r in its): self.hush(slug, "cover already picked")
                elif up >= self.now - PICK: self.at(up + PICK)
                else: self.add("RUN", f"pick cover for {post}", "no pick within 60 minutes", post, j.get("updated"))
                continue
            d = re.search(r"\d{4}-\d{2}-\d{2}", slug)
            if j.get("where") != "github" or not WORKER_STALL.search(why) or EDITOR_ASK.search(why) or SPENT.search(why) or not d or \
                    datetime.fromisoformat(d.group(0)).replace(tzinfo=timezone.utc) < self.now - timedelta(days=3): continue
            tried = [r for r in mine if r.get("by") == "stall-retry"]
            if any(r.get("status") in WAITING for r in mine) or any(r.get("from_updated") == j.get("updated") for r in tried): continue
            if up >= self.now - WORKER: self.at(up + WORKER)
            elif len(tried) >= 3: self.add("TELL", f"look at {slug}", "retried three times after worker limits", slug, j.get("updated"))
            else: self.add("RUN", f"resume {slug}", "a worker limit stopped it", slug, j.get("updated"))

    # ---- 4 a provider that ran out of credit: one message, not one per failed build
    def credit(self):
        done = [(when(r["finished"]), i, str(r.get("error", ""))) for i, r in self.reqs if when(r.get("finished"))]
        if not (past := [d for d in done if d[0] <= self.now]): return
        t, i, err = max(past)                                           # a later build without this error means the credit is back
        if t > self.now - timedelta(hours=24) and CREDIT.search(err):
            name = next((n for n in ("deepseek", "seedream", "seedance", "elevenlabs") if n in err.lower()), "a provider")
            self.add("TELL", f"top up {name}", f"{i} stopped: no credit", name, self.now.astimezone(IST).date())

    # ---- 5 engineering work, the only lane that may wake Claude
    def engineering(self):
        if not self.conditions: return
        opened = set(re.findall(r"^- \[ \] (S\w+)", self.f.text("studio/token-plan/PROGRESS.md"), re.M))
        for c in self.conditions:
            if c.get("in_progress_md", True) and c["id"] not in opened: self.hush(c["id"], "ticked"); continue
            got = {k: getattr(self, "is_" + k)(v) for k, v in c["when"].items()}
            if all(got.values()): self.add("CLAUDE", f"work on {c['id']}", c.get("why", ""), c["id"], got)
            else: self.hush(c["id"], "evidence not there yet")

    def is_switch_on(self, ids): return sorted(r["id"] for r in self.f.json("studio/schedule/recurring.json")["runs"] if r["id"] in ids and r.get("enabled"))
    def is_after(self, t):
        d = when(t)
        if not d: raise Broken(f"condition time {t}")
        self.at(d); return d <= self.now and t
    def is_finished(self, c):
        """live posts that finished since a time, on the new path"""
        out = []
        for p in self.f.json("studio/post-tokens.json")["posts"]:
            if p["slug"].startswith(c.get("prefix", "")) and not re.search(r"-v\d+$", p["slug"]) and p["outcome"] in ("publishable", "done") and \
               any((when(a.get("at")) or datetime.min.replace(tzinfo=timezone.utc)) >= when(c["since"]) and a.get("path", "controller") == "controller"
                   and (not c.get("stage") or c["stage"] in (a.get("stages") or {})) for a in p["attempts"]): out.append(p["slug"])
        return sorted(out)[: c.get("need", 1)] if len(out) >= c.get("need", 1) else []   # the first proof counts; later posts are not new work

    def run(self):
        try:
            self.jobs = {}
            for p in self.f.names("studio/jobs"):
                if not p.endswith("/autoresume.json"): self.jobs[Path(p).stem] = self.f.json(p)
            for i, j in self.other_jobs.items():
                if i not in self.jobs or (when(j.get("updated")) or self.now) > (when(self.jobs[i].get("updated")) or self.now): self.jobs[i] = j
        except Broken as e: self.jobs = {}; self.add("UNSURE", "read the repository", str(e), str(e))
        for i, j in self.jobs.items():                                  # jobs.py reap: a dated post left for 3 days is dead
            d = re.search(r"\d{4}-\d{2}-\d{2}", str(j.get("id", i)))
            if j.get("status") in ("open", "blocked") and not j.get("dead_why") and d and \
               datetime.fromisoformat(d.group(0)).replace(tzinfo=timezone.utc) < self.now - timedelta(days=3): self.jobs[i] = {**j, "status": "dead"}
        for lane in (self.posts, self.queue, self.stopped, self.credit, self.engineering):
            try: lane()
            except (Broken, KeyError, TypeError, AttributeError, ValueError) as e:
                self.add("UNSURE", f"check {lane.__name__}", f"{type(e).__name__}: {e}", lane.__name__, str(e))
                if not hasattr(self, "reqs"): self.reqs = []
        fresh, seen = [], set()
        for a in self.actions:
            old = self.ledger.get(a["fingerprint"])
            if a["fingerprint"] in seen: continue
            seen.add(a["fingerprint"])
            if a["verdict"] == "RUN" or not old: fresh.append(a); continue      # RUN is guarded by the repository's own receipts
            if old.get("state") in ("done", "told"): self.hush(a["do"], "already handled for this evidence"); continue
            end = when(old.get("until"))
            if end and end > self.now: self.at(end); self.hush(a["do"], "another worker has it"); continue
            if old.get("tries", 1) >= 2: a.update(verdict="TELL", why="two workers stopped without finishing it", fingerprint=mark(a["fingerprint"], "stuck"))
            if self.ledger.get(a["fingerprint"], {}).get("state") == "told": continue
            fresh.append(a)
        v = max((a["verdict"] for a in fresh), key=RANK.get, default="NOTHING")
        nxt = min(self.later, default=self.now + timedelta(hours=24))
        return {"verdict": v, "now": self.now.astimezone(IST).isoformat(timespec="seconds"), "actions": fresh, "quiet": self.quiet,
                "next_check": min(nxt, self.now + timedelta(hours=24)).astimezone(IST).isoformat(timespec="seconds")}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root"); ap.add_argument("--now"); ap.add_argument("--rev"); ap.add_argument("--ledger"); ap.add_argument("--conditions"); ap.add_argument("--providers"); ap.add_argument("--jobs")
    a = ap.parse_args()
    load = lambda p: json.loads(Path(p).read_text()) if p else None            # a named file that is missing stops here, loudly
    out = Gate(Commit(a.root, a.rev) if a.rev else Folder(a.root), when(a.now) if a.now else datetime.now(timezone.utc),
               load(a.ledger), load(a.conditions) or (), load(a.providers), load(a.jobs)).run()
    print(json.dumps(out, indent=1, ensure_ascii=False)); sys.exit(EXIT[out["verdict"]])


if __name__ == "__main__":
    main()
