#!/usr/bin/env python3
"""trial_report.py <clone with history> <rows folder> --from "YYYY-MM-DD HH:MM" --to "YYYY-MM-DD HH:MM" [--out report.md]      (times IST)

Judges the trial against what really happened on main. Truth = every scheduled start and automatic restart that landed on main in the window.
Each is checked twice: did a live row see it first, and does the check see it on the commit just before it? Starts nothing. The clone may be blobless."""
import argparse, json, subprocess, sys
from datetime import timedelta
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent)); sys.dont_write_bytecode = True
import trial_log as T, wake_gate as W

VERB = {"auto-resume": "continue ", "stall-retry": "resume ", "auto-pick": "pick cover for "}
git = lambda root, *a: subprocess.run(["git", "-C", root, *a], capture_output=True, text=True, check=True).stdout


def events(root, main, a, b):
    """(when it was started, the commit before, what was started)"""
    out, head, parent = [], None, None
    log = git(root, "log", "--first-parent", "-m", "--reverse", "--diff-filter=A", "--name-only", "--format=@%H %P", f"--since={a.isoformat()}", f"--until={b.isoformat()}",
              main, "--", "studio/schedule/runs", "studio/schedule/build")
    for l in log.splitlines():
        if l.startswith("@"): head, parent = l[1:].split()[:2]
        elif l.endswith(".json"):
            j = json.loads(git(root, "show", f"{head}:{l}")); at = W.when(j.get("added") or j.get("started"))
            if "/runs/" in l and j.get("recurring"): out.append((at, parent, "start " + j["id"]))
            elif j.get("by") in VERB: out.append((at, parent, VERB[j["by"]] + j["slug"]))
    return out


def judge(root, rows, ev, a, b, code=None):
    rows = sorted((r for r in rows if a <= W.when(r["at"]) <= b), key=lambda r: W.when(r["at"])); seen = {"live": [], "replay": [], "by hand": [], "missed": []}
    for at, parent, what in ev:
        if any(at - timedelta(hours=6) <= W.when(r["at"]) <= at and any(x["do"] == what for x in r["actions"]) for r in rows): seen["live"].append((at, what)); continue
        f = W.Commit(root, parent)
        if any(x["do"] == what for x in W.Gate(f, at).run()["actions"]): seen["replay"].append((at, what)); continue
        eng = T.engine(f, code or f"{root}/engine", at, {})               # the engine wouldn't start it either: somebody pressed Build now
        known = what[6:] in eng.get("start", []) if what.startswith("start ") else what in eng.get("new", [])
        seen["missed" if known or "error" in eng else "by hand"].append((at, what))
    span = [W.when(r["at"]) for r in rows]; gaps = [(y - x, x) for x, y in zip([a, *span], [*span, b])]
    return rows, seen, max(gaps, default=(b - a, a))


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("root"); ap.add_argument("rows"); ap.add_argument("--from", dest="a", required=True); ap.add_argument("--to", dest="b", required=True)
    ap.add_argument("--main", default="origin/main"); ap.add_argument("--engine", help="the engine folder, if the clone has no files checked out"); ap.add_argument("--out"); o = ap.parse_args()
    a, b = (W.datetime.strptime(x, "%Y-%m-%d %H:%M").replace(tzinfo=W.IST) for x in (o.a, o.b))
    rows, bad = [], 0
    for p in sorted(Path(o.rows).glob("*.json")):
        try: rows.append(json.loads(p.read_text()))
        except ValueError: bad += 1
    rows, seen, gap = judge(o.root, rows, events(o.root, o.main, a, b), a, b, o.engine)
    of = lambda v: {x["fingerprint"]: (r["at"], x) for r in reversed(rows) for x in r["actions"] if x["verdict"] == v}
    diff = [(r["at"], d) for r in rows for d in r["differences"]]; claude, tell, unsure = of("CLAUDE"), of("TELL"), of("UNSURE")
    unread = sum("branches not read" in r["why"] for r in rows); days = (b - a).total_seconds() / 86400; found = len(seen["live"]) + len(seen["replay"])
    marks = [("Seven full days", days >= 7, f"{days:.1f} days"), ("At least 20 checks a day", len(rows) >= 20 * days, f"{len(rows)} checks"),
             ("No real start missed", not seen["missed"], f"{len(seen['missed'])} missed, {found} found"), ("Enough real starts to judge", found >= 5, f"{found}, needs 5"),
             ("Never disagrees with the engine", not diff, f"{len(diff)} differences"), ("No unreadable file", not unsure and not bad, f"{len(unsure)} alarms, {bad} broken rows"),
             ("Branches read in 95% of checks", unread <= .05 * len(rows), f"{unread} not read")]
    t = lambda d: d.astimezone(W.IST).strftime("%d %b %H:%M")
    L = ["# Log-only trial report", "", f"{t(a)} to {t(b)} IST. **{'PASS' if all(m[1] for m in marks) else 'NOT PASSED'}**", "", "| Mark | Result | Detail |", "|---|---|---|"]
    L += [f"| {n} | {'pass' if ok else '**fail**'} | {x} |" for n, ok, x in marks]
    L += ["", f"**Look at these by hand:** {len(claude)} times Claude would have started, {len(tell)} notices you would have had.", ""]
    L += [f"- {at[5:16].replace('T', ' ')} {n}: {x['do']} ({x['why']})" for n, g in (("CLAUDE", claude), ("TELL", tell), ("UNSURE", unsure)) for at, x in sorted(g.values(), key=lambda v: v[0])]
    L += ["", f"**The timer** (not part of the pass): longest time without a check {gap[0].total_seconds() / 3600:.1f} h, from {t(gap[1])}. {len(seen['live'])} starts were seen by a live check "
          f"before they happened, {len(seen['replay'])} only when replayed because no check ran in time, {len(seen['by hand'])} were started by hand.", ""]
    L += [f"- {n}: {t(x[0])} {x[1]}" for n in ("missed", "by hand") for x in seen[n]] + [f"- difference {d[0][5:16].replace('T', ' ')}: {d[1]}" for d in diff[:40]]
    text = "\n".join(L) + "\n"
    if o.out: Path(o.out).write_text(text)
    print(text); sys.exit(0 if all(m[1] for m in marks) else 1)


if __name__ == "__main__":
    main()
