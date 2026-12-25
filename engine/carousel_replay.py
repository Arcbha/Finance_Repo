#!/usr/bin/env python3
"""engine/carousel_replay.py — past carousel failures played again, free (Archit's plan of 2026-12-24, step 4).

    python3 engine/carousel_replay.py                 faults, saved writing sessions and the audit cases · about 2 minutes
    python3 engine/carousel_replay.py --only faults|sessions|cases      one part
    python3 engine/carousel_replay.py --only history [--story TEXT] [--jobs 3] [--fast]    every failed build on today's engine
    python3 engine/carousel_replay.py --json FILE     the report as data
    python3 engine/carousel_replay.py --save <slug>   keep a post's saved DeepSeek replies as a session (facts and replies, no pictures)

  faults     engine/fixtures/replay/faults.json: one wording a real build stopped on, and the rule that has to catch it. To add one:
             {"id": "<short name>", "from": "<post or run>", "rule": "<rule of engine/copy_contract.py>", "slide": {fields of the slide},
              "fact": "<its fact row>", "fine": {fields that differ in the wording that must pass}}; "end": true for the follow slide
  sessions   engine/fixtures/replay/<slug>.json: the facts, the plan's slides and what DeepSeek really answered, call by call. The words
             stage of today's code gets the same answers; it has to finish within call_limits.POST_CALLS["slides"] requests. "left" names
             the slides whose saved answers never fitted, with the reason
  cases      engine/audit_cases.py: the behaviour cases (crash, two workers, a repeated repair, changed facts …) and their tests
  history    engine/replay_history.py: every carousel build that failed since 22 December, from its own commit. Two figures, the original
             stop cleared and the whole post finished → studio/benchmarks/history.json. About an hour, so it runs only when asked for;
             it fails when a build that was cleared stops again

Everything runs without provider keys and behind a fence: a connection to anything but this machine is refused and counted, and one
is enough to fail the run. Exit 0 = all passed, no connection tried, nothing paid.
"""
import argparse
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SAVED = ROOT / "engine/fixtures/replay"
sys.path.insert(0, str(ROOT / "engine"))
SECRET = re.compile(r"KEY|TOKEN|SECRET|PASSWORD|CREDENTIAL|_AUTH", re.I)
FENCE = '''"""every connection that leaves this machine is refused and written down (engine/carousel_replay.py)"""
import os, socket
_connect, _connect_ex = socket.socket.connect, socket.socket.connect_ex
def _out(sock, address):
    if sock.family not in (socket.AF_INET, socket.AF_INET6) or str(address[0]) in ("127.0.0.1", "::1", "localhost", "0.0.0.0"):
        return False
    with open(os.environ["RM_FENCE_LOG"], "a") as f:
        f.write(f"{address[0]}:{address[1]} · {os.environ.get('PYTEST_CURRENT_TEST', '')}\\\\n")
    return True
def connect(self, address):
    if _out(self, address):
        raise ConnectionRefusedError("the replay runs without a network")
    return _connect(self, address)
def connect_ex(self, address):
    return 111 if _out(self, address) else _connect_ex(self, address)
_lookup = socket.getaddrinfo
def getaddrinfo(host, port, *a, **k):
    if host in (None, "", "localhost", "127.0.0.1", "::1", b"localhost", b"127.0.0.1"):
        return _lookup(host, port, *a, **k)
    with open(os.environ["RM_FENCE_LOG"], "a") as f:
        f.write(f"{host}:{port} · {os.environ.get('PYTEST_CURRENT_TEST', '')}\\\\n")
    raise socket.gaierror("the replay runs without a network")
socket.socket.connect, socket.socket.connect_ex, socket.getaddrinfo = connect, connect_ex, getaddrinfo
'''.replace("\\\\n", "\\n")
TOOL = '#!/bin/sh\necho "$(basename "$0") $1 · command" >> "$RM_FENCE_LOG"\nexit 7\n'


def fenced(tmp):
    """the environment of everything the replay starts: no keys, no way out, no provider's own command"""
    fence, tools = Path(tmp) / "fence", Path(tmp) / "bin"
    fence.mkdir()
    tools.mkdir()
    (fence / "sitecustomize.py").write_text(FENCE)
    for name in ("codex", "claude", "curl", "wget"):
        (tools / name).write_text(TOOL)
        (tools / name).chmod(0o755)
    log = Path(tmp) / "escaped.log"
    log.touch()
    env = {k: v for k, v in os.environ.items() if not SECRET.search(k) and not k.startswith("GIT_CONFIG_") and not re.fullmatch(r"(?i)(?:https?|all)_proxy", k)}
    return {**env, "PYTHONPATH": os.pathsep.join([str(fence), str(ROOT / "engine")]), "PATH": f"{tools}{os.pathsep}{env.get('PATH', '')}",
            "RM_FENCE_LOG": str(log), "PYTHONWARNINGS": "ignore"}, log


def light_copy(tmp):
    """this checkout as a folder a session may write in: the engine's code copied, the studio's files linked, no post inside"""
    top = Path(tmp) / "repo"
    (top / "engine").mkdir(parents=True)
    (top / "studio/carousels").mkdir(parents=True)
    for f in (ROOT / "engine").iterdir():
        if f.suffix == ".py":
            (top / "engine" / f.name).write_bytes(f.read_bytes())
        else:
            (top / "engine" / f.name).symlink_to(f)
    for f in (ROOT / "studio").iterdir():
        if f.name != "carousels":
            (top / "studio" / f.name).symlink_to(f)
    for f in ROOT.iterdir():
        if f.name not in ("engine", "studio", ".git"):
            (top / f.name).symlink_to(f)
    return top


# ---- faults ---------------------------------------------------------------------------------------------------------------------

def fault(case):
    """→ why the case fails, or "" """
    import copy_contract
    base = {"type": "clip", "component": "BODY 1", "layout": "stack-bottom", "kicker": "Today", "heading": "Acme wins a power order", "dek": "Acme shareholders see more work ahead.",
            "block": "para", "copy": ["The order adds to its work."], "who": "Acme shareholders", "cite": ["F01"], "art": "a factory hall",
            "picture": {"subject": "a factory hall", "kind": "place", "why": "where it is made", "medium": "photo"}}

    def rules(fields):
        s = {**({"type": "end"} if case.get("end") else base), **fields}
        s["fact"] = case.get("fact") or s.get("fact") or ""
        cover = {"type": "cover", "layout": "full-bleed-caption", "title": "Power orders rise", "dek": "What it means for you."}
        spec = {"slug": case.get("slug") or "replay-case", "slides": [cover, s] + ([] if case.get("end") else [{"type": "end", "line": "Follow us"}])}
        return copy_contract.read(spec, [2], {"F01": {"id": "F01", "text": s["fact"], "status": "OK"}})
    got = {f["rule"] for f in rules(case["slide"])}
    if case["rule"] not in got:
        return f"not caught (found: {', '.join(sorted(got)) or 'nothing'})"
    if "fine" in case:
        left = [f["say"] for f in rules({**case["slide"], **case["fine"]}) if f["rule"] == case["rule"]]
        if left:
            return f"the corrected wording is refused too: {left[0][:120]}"
    return ""


def faults():
    return [(c["id"], c["rule"], fault(c)) for c in json.loads((SAVED / "faults.json").read_text())]


# ---- sessions -------------------------------------------------------------------------------------------------------------------

POST_FILES = ("notes.md", "facts.json", "gift-nifty.json", "market-context.json", "market-gate.json", "cover-strategy.md", "edition-size.json",
              "subject.json")
PLANNED = ("type", "component", "cite", "who", "heading", "title", "dek", "block", "fact", "follow", "line", "cta", "lockedCopy", "blockFixed",
           "slot", "kind", "role")
SPEC = ("slug", "title", "kind", "date", "structure", "story", "plannedBy", "shape", "practical", "edition", "caption", "picks", "acronyms")


def save(slug):
    d = ROOT / "studio/carousels" / slug
    rows = [r.get("reply") or r["refused_reply"] for r in json.loads((d / ".paid-calls.json").read_text()).values()
            if r.get("step") == "slides" and (r.get("reply") or r.get("refused_reply"))]
    if not rows:
        raise SystemExit(f"{slug}: no saved DeepSeek reply of the words stage")
    spec, slides = json.loads((d / "carousel.json").read_text()), []
    planned = {}                                            # the plan's own body stands in when the rewrites fail, so the session needs it
    for r in json.loads((d / ".paid-calls.json").read_text()).values():
        if r.get("step") == "plan" and isinstance(r.get("reply"), str):
            try:
                planned.update({x["n"]: x for x in json.loads(r["reply"])["slides"]})
            except (ValueError, KeyError, TypeError):
                continue
    written = {str(n) for a, _ in rows for n in a}           # a slide finished in an earlier run is no part of these answers
    for n, s in enumerate(spec["slides"], 1):
        if s.get("builtBy") == "slide_build" and str(n) in written:
            s = {**{k: s[k] for k in PLANNED if k in s}, **(s.get("lockedCopy") or {})}
            if not s.get("blockFixed"):
                s.pop("block", None)
            s.update({k: v for k, v in planned.get(n, {}).items() if k in ("block", "copy", "rows", "items", "bullets")})
        slides.append({k: v for k, v in s.items() if k != "seedreamAssets"})
    count = lambda u: sum(int(u.get(k) or 0) for k in ("input_tokens", "cache_read_input_tokens", "output_tokens"))  # noqa: E731
    data = {"slug": slug, "live": {"requests": len(rows), "tokens": sum(count(u) for _, u in rows)},
            "spec": {**{k: spec[k] for k in SPEC if k in spec}, "slides": slides},
            "files": {f: (d / f).read_text() for f in POST_FILES if (d / f).is_file()}, "replies": [a for a, _ in rows]}
    SAVED.mkdir(parents=True, exist_ok=True)
    (SAVED / f"{slug}.json").write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n")
    print(f"saved {slug}: {len(rows)} replies")


PLAY = r'''
import json, re, sys
from pathlib import Path
sys.path.insert(0, "engine")
import slide_build
data = json.loads(Path(sys.argv[1]).read_text())
versions, asked = {}, []
for reply in data["replies"]:
    for n, s in reply.items():
        versions.setdefault(str(n), []).append(s)
turn = {}
def answer(msg):
    nums = re.findall(r'^"n": (\d+)', msg.split("\nSlides to ")[1], re.M)
    out = {}
    for n in nums:
        k = turn[n] = turn.get(n, -1) + 1
        if n in versions:
            out[n] = versions[n][min(k, len(versions[n]) - 1)]
    asked.append({"slides": nums, "chars": len(slide_build.SYSTEM) + len(msg), "back": len(json.dumps(out, ensure_ascii=False))})
    return out, {}
code = slide_build.plan(data["slug"], ask_fn=answer)
print("REPLAY " + json.dumps({"code": code, "asked": asked}))
'''


def session(path, env, tmp):
    data = json.loads(path.read_text())
    top = light_copy(Path(tempfile.mkdtemp(dir=tmp)))
    d = top / "studio/carousels" / data["slug"]
    d.mkdir()
    for name, text in data["files"].items():
        (d / name).write_text(text)
    (d / "carousel.json").write_text(json.dumps(data["spec"], ensure_ascii=False, indent=1))
    r = subprocess.run([sys.executable, "-c", PLAY, str(path)], cwd=top, capture_output=True, text=True,
                       env={**env, "PYTHONPATH": env["PYTHONPATH"].replace(str(ROOT / "engine"), str(top / "engine"))}, timeout=600)
    row = next((json.loads(x[7:]) for x in r.stdout.splitlines() if x.startswith("REPLAY ")), None)
    out = {"slug": data["slug"], "live": data["live"], "log": r.stdout.strip().splitlines()[-12:]}
    if broke := next((x for x in r.stdout.splitlines() if "settle_words.py failed" in x), ""):      # a paid run goes on without it (E-250)
        return {**out, "why": broke[:200]}
    if row is None:
        return {**out, "why": "stopped: " + (r.stderr.strip().splitlines() or ["no output"])[-1][:200]}
    import call_limits
    cap = call_limits.POST_CALLS["slides"]["deepseek"]
    n = len(row["asked"])
    left = next((x for x in out["log"] if x.startswith("STILL FAILING")), "")
    known = data.get("left") or {}                  # slides whose saved answers never fitted: {"7": "why"}; a new one is a failure
    new = [x for x in re.findall(r"slide (\d+): ", left) if x not in known]
    why = f"{n} requests, at most {cap}" if n > cap else left[:300] if row["code"] and (new or not left) else ""
    return {**out, "requests": n, "asked": row["asked"], "why": why}


def sessions(env, tmp):
    return [session(f, env, tmp) for f in sorted(SAVED.glob("*.json")) if f.name != "faults.json"]


# ---- report ---------------------------------------------------------------------------------------------------------------------

def inside(only):
    """the parts that import the engine run in a fenced process of their own"""
    out = {}
    if only in (None, "faults"):
        out["faults"] = faults()
    if only in (None, "sessions"):
        out["sessions"] = sessions(dict(os.environ), os.environ["RM_REPLAY_TMP"])
    print("PARTS " + json.dumps(out, ensure_ascii=False))
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--only", choices=("faults", "sessions", "cases", "history"))
    ap.add_argument("--story", default="", help="history: only the builds whose id holds this")
    ap.add_argument("--jobs", type=int, default=3)
    ap.add_argument("--shard", default="", help="history: 2/4 = the second of four parts")
    ap.add_argument("--fast", action="store_true", help="history: only the stage each build stopped at")
    ap.add_argument("--json", dest="report")
    ap.add_argument("--save")
    ap.add_argument("--inside", action="store_true", help=argparse.SUPPRESS)
    a = ap.parse_args(argv)
    if a.save:
        return save(a.save)
    if a.inside:
        return inside(a.only)
    good, bad, lines, data = 0, 0, [], {}

    def tell(ok, line):
        nonlocal good, bad
        good, bad = good + ok, bad + (not ok)
        lines.append(f"{'✓' if ok else '✗'} {line}")
        print(lines[-1], flush=True)
    with tempfile.TemporaryDirectory(prefix="replay-") as tmp:
        env, log = fenced(tmp)
        env["RM_REPLAY_TMP"] = tmp
        if a.only == "history":
            import replay_history
            card = replay_history.run(env, a.story, a.jobs, a.fast, a.shard)
            data = {"history": card}
            tell(not card["worse"] and not card["broken"], f"history · {replay_history.headline(card)}" + (": worse than last time: " + ", ".join(card["worse"]) if card["worse"] else "")
                 + (": the replay itself broke for " + ", ".join(card["broken"]) if card["broken"] else ""))
        elif a.only != "cases":
            r = subprocess.run([sys.executable, __file__, "--inside", *(["--only", a.only] if a.only else [])], cwd=ROOT, env=env,
                               capture_output=True, text=True)
            row = next((x[6:] for x in r.stdout.splitlines() if x.startswith("PARTS ")), None)
            if row is None:
                tell(False, "faults and sessions: " + (r.stderr.strip().splitlines() or ["no output"])[-1][:200])
            data = json.loads(row or "{}")
            for name, rule, why in data.get("faults", []):
                tell(not why, f"fault · {name} · {rule}{': ' + why if why else ''}")
            for s in data.get("sessions", []):
                size = f"{s['requests']} request(s), {s['live']['requests']} when it ran" if "requests" in s else ""
                tell(not s["why"], f"session · {s['slug']} · {size}{': ' + s['why'] if s['why'] else ''}")
        if a.only in (None, "cases"):
            r = subprocess.run([sys.executable, "-W", "ignore", "engine/audit_cases.py"], cwd=ROOT, env=env, capture_output=True, text=True)
            rows = [x for x in r.stdout.splitlines() if x[:1] in "✓✗" and x]
            for x in rows or ["✗ the audit cases did not run: " + r.stderr.strip()[-200:]]:
                tell(x[0] == "✓", "case · " + x[2:])
        escaped = sorted(set(log.read_text().splitlines()))
    if escaped:
        print("connections tried:\n    " + "\n    ".join(escaped[:20]))
    ok = not bad and not escaped
    print(f"{'PASS' if ok else 'FAIL'} · {good} passed, {bad} failed · {len(escaped)} external call(s) tried · 0 paid")
    if a.report:
        Path(a.report).write_text(json.dumps({"ok": ok, "passed": good, "failed": bad, "external": escaped, "lines": lines, **data},
                                             ensure_ascii=False, indent=1) + "\n")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
