#!/usr/bin/env python3
"""engine/rehearse_suite.py — several saved stories and known faults in one free run, one failure report (Archit 2026-12-23).

    python3 engine/rehearse.py --suite premarket|regression|recovery|editions|all   [--jobs 2] [--report FILE] [--list]

  premarket    every saved pre-market story: facts to done with its saved replies, the same story as a brand-new post with a repair round,
               and the check that runs before any picture is bought (engine/dry_run.py)
  regression   past faults, saved writing sessions and the 21 audit cases (engine/carousel_replay.py), then the faults that stopped real builds: no leader, no photo, no picture, two refused clips, a failing review
  recovery     a build killed at every paid answer and resumed (engine/rehearse_crash.py, about 15 minutes)
  editions     midday, evening and post-market on frozen inputs (engine/edition_case.py, when it is there)

A case that fails never stops the next one. The report names each different cause once with the cases it stopped, so one run gives the
whole list. Nothing is bought: every case runs in its own scratch copy with stand-ins. Exit 0 = every case passed.
"""
import argparse
import json
import os
import re
import signal
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SUITES = ("premarket", "regression", "recovery", "editions")
LIMIT_S = 45 * 60


def stories(root=ROOT):
    """the pre-market posts that still hold their paid answers and written slides, newest first"""
    got = []
    for f in (root / "studio/carousels").glob("premarket-*/.paid-calls.json"):
        rows = json.loads(f.read_text()).values()
        have = {r.get("step") for r in rows if r.get("status") == "answered" and r.get("reply")}
        if {"facts", "plan", "slides"} <= have and all((f.parent / x).is_file() for x in ("carousel.json", "notes.md", "sources.json")):
            got.append(f.parent.name)
    return sorted(got, key=lambda s: (s[:20], len(s)), reverse=True)


def cases(suite, root=ROOT):
    """[(name, command)]"""
    have, out = stories(root), []
    py = lambda script, *a: [sys.executable, "-W", "ignore", f"engine/{script}", *a]  # noqa: E731
    if suite in ("premarket", "all"):
        for s in have:
            out += [(f"{s}: facts to done", py("rehearse_crash.py", s, "--whole")),
                    (f"{s}: new post with a repair", py("rehearse.py", s, "--fresh", "--review", "repair")),
                    (f"{s}: check before pictures", py("dry_run.py", s))]
    if suite in ("regression", "all"):
        out.append(("past faults, sessions and audit cases", py("carousel_replay.py")))
    if suite in ("regression", "all") and have:
        out += [(f"{have[0]}: {what}", py("rehearse.py", have[0], "--fresh", *flags)) for what, flags in (
            ("the leader is never named", ("--fault", "leader")), ("no photo of the leader", ("--fault", "photo")),
            ("every picture refused", ("--fault", "image")), ("both clips refused", ("--fault", "clip")),
            ("the review fails", ("--review", "fail")), ("only the reader stumbles", ("--review", "reader")))]
    if suite in ("recovery", "all") and have:
        out.append((f"{have[0]}: killed at every paid answer", py("rehearse_crash.py", have[0])))
    if suite in ("editions", "all") and (root / "engine/edition_case.py").is_file():
        out.append(("midday, evening and post-market", py("edition_case.py", "run", "all")))
    return out


def reasons(text, code):
    """what a failed case says stopped it: its ✗ lines and the indented lines under each"""
    out, under = [], False
    for ln in text.splitlines():
        if ln.startswith("✗"):
            under = True
            out.append(ln)
        elif under and ln.startswith("    ") and ln.strip():
            out.append(ln.strip())
        else:
            under = False
    lines = [x for x in out if not re.match(r"✗ [\w -]+ · \d+ s", x)] or out
    return [x.removeprefix("✗ ")[:300] for x in lines][:12] or [x.strip()[:300] for x in text.strip().splitlines()[-3:]] or [f"exit {code}, nothing said"]


def same(line):
    """two stories stopped by one cause read as one: slugs and numbers aside"""
    return re.sub(r"\d+(?:[.,]\d+)*", "#", re.sub(r"\b(?:premarket|postmarket|midday|evening)-[\w-]+", "<post>", line)).lower()[:140]


def one(name, cmd, limit=LIMIT_S):
    t0 = time.time()
    with tempfile.TemporaryFile("w+") as f:
        p = subprocess.Popen(cmd, cwd=ROOT, stdout=f, stderr=subprocess.STDOUT, start_new_session=True, env={**os.environ, "PYTHONUNBUFFERED": "1"})
        try:
            code = p.wait(limit)
        except subprocess.TimeoutExpired:
            os.killpg(p.pid, signal.SIGKILL)
            code = p.wait() or 1
            f.write(f"\n✗ not finished after {limit // 60} minutes\n")
        f.seek(0)
        text = f.read()
    row = {"case": name, "ok": code == 0, "seconds": round(time.time() - t0), "command": " ".join(cmd[3:]), **({} if code == 0 else {"why": reasons(text, code)})}
    print(f"{'✓' if row['ok'] else '✗'} {name} · {row['seconds']} s" + "".join(f"\n    {w}" for w in row.get("why") or []), flush=True)
    return row


def causes(rows):
    """[(cause, [cases])], the one that stops most cases first"""
    by = {}
    for r in rows:
        for w in dict.fromkeys(r.get("why") or []):
            k = by.setdefault(same(w), (w, []))
            if r["case"] not in k[1]:
                k[1].append(r["case"])
    return sorted(by.values(), key=lambda x: -len(x[1]))


def report(suite, rows):
    bad = [r for r in rows if not r["ok"]]
    out = [f"{'PASS' if rows and not bad else 'FAIL'} · {suite} · {len(rows) - len(bad)} of {len(rows)} cases passed · 0 paid"]
    for why, where in causes(rows):
        out += [f"- {why}", *(f"    {c}" for c in where)]
    return "\n".join(out + [f"  again: python3 {r['command']}" for r in bad])


def run(suite, jobs=1, save=None):
    todo = cases(suite)
    with ThreadPoolExecutor(max(1, jobs)) as pool:
        rows = list(pool.map(lambda c: one(*c), todo))
    text = report(suite, rows)
    print("\n" + text)
    if save:
        Path(save).write_text(json.dumps({"suite": suite, "ok": bool(rows) and all(r["ok"] for r in rows), "cases": rows,
                                          "causes": [{"why": w, "cases": c} for w, c in causes(rows)]}, indent=1, ensure_ascii=False) + "\n")
    return 0 if rows and all(r["ok"] for r in rows) else 1


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--suite", choices=(*SUITES, "all"), default="premarket")
    ap.add_argument("--jobs", type=int, default=1)
    ap.add_argument("--report")
    ap.add_argument("--list", action="store_true")
    a = ap.parse_args(argv)
    if a.list:
        print("\n".join(f"{n}\n    python3 {' '.join(c[3:])}" for n, c in cases(a.suite)))
        return 0
    return run(a.suite, a.jobs, a.report)


if __name__ == "__main__":
    sys.exit(main())
