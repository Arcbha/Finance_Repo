#!/usr/bin/env python3
"""engine/audit_learn.py — the audit learns from its own failures (editor 2026-12-08: "when the audit fails, how do we setup a
system that it learns why it failed and it improves on those automatically and modifies its rules or so" → "Yes, build it").

Every audit run (engine/carousel.py, engine/poster.py, engine/poster.py loop) is recorded here, not only the last one, so a
failure fixed mid-run is not lost. After each run the review sorts the failures and acts — deterministic, no model, no cost:

  repeat offender   a check failing in ≥ REPEAT of the last WINDOW posts → a pre-flight lesson in studio/LESSONS.md that every
                    builder reads before it builds (with the fixes that cleared it before); retired after WINDOW clean posts
  fix recipe        when a failed check passes on the next run of the same post, what changed in carousel.json / poster.json
                    between the two runs is saved and offered first the next time that check fails
  too strict        a floor check that was still failing on posts the editor loved or published (studio/ratings.json) on
                    ≥ STRICT posts → a proposal to make it a taste note (studio/rule-proposals/, RM Inbox → More → Rule proposals)
  stuck             a check still failing after ≥ STUCK runs on the same post, on ≥ 2 posts → an engine-request proposal

It never loosens a check, edits the PLAYBOOK / AGENTS.md / CLAUDE.md, or touches colour by itself: those are proposals the
editor accepts or rejects. An accepted "taste" proposal moves the check in studio/gates.json (the page does it in one commit);
an accepted engine request lands in studio/requests.md for the next maintenance session.

    python3 engine/audit_learn.py record <carousel|poster|loop> <slug>   (the engines call it after writing the audit)
    python3 engine/audit_learn.py review                                  → studio/LESSONS.md + studio/rule-proposals/
    python3 engine/audit_learn.py brief                                   → the lessons, short, for a builder's prompt
    python3 engine/audit_learn.py backfill                                → seed the ledger from the audit files on disk
    python3 engine/audit_learn.py status <slug>                           → this post's failures + how often each was seen
"""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parent.parent
LEDGER = ROOT / "studio/audit-ledger.jsonl"
STATE = ROOT / "studio/audit-learn/state"          # last spec + fails per post (for fix recipes)
RECIPES = ROOT / "studio/audit-learn/recipes.json"
LESSONS = ROOT / "studio/LESSONS.md"
PROPOSALS = ROOT / "studio/rule-proposals"
GATES = ROOT / "studio/gates.json"
RATINGS = ROOT / "studio/ratings.json"
REQUESTS = ROOT / "studio/requests.md"
WINDOW, REPEAT, STRICT, STUCK = 10, 3, 3, 3
KIND_DIR = {"carousel": ("studio/carousels", "carousel.json", "audit.txt"),
            "poster": ("studio/posters", "poster.json", "audit.txt"),
            "loop": ("studio/posters", "poster.json", "loop.json")}


def now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def parse(txt):
    """audit text → [{gate, got, want}] for every ✗ line (carousel "Name · got · want …", poster "Name: got")"""
    out = []
    for line in txt.splitlines():
        m = re.match(r"^\s*✗\s+(.+)$", line)
        if not m:
            continue
        t = m[1]
        dot, colon = t.find(" · "), t.find(": ")
        cut = (dot, 3) if dot > -1 and (colon < 0 or dot < colon) else (colon, 2) if colon > -1 else (len(t), 0)
        gate, body = t[:cut[0]].strip(), t[cut[0] + cut[1]:]
        w = re.match(r"^(.*?) · want (.*)$", body, re.S)
        out.append({"gate": gate[:80], "got": (w[1] if w else body).strip()[:240], "want": (w[2] if w else "").strip()[:400]})
    return out


def loop_fails(lj):
    """loop.json → the same shape (poster.py loop prints ✗ lines; loop.json keeps the numbers)"""
    f = []
    if lj.get("ok"):
        return f
    checks = [("Loop seamless", lj.get("seam") is not None and lj["seam"] > 2.5, f"seam {lj.get('seam')}×"),
              ("Loop moves throughout", lj.get("alive") is not None and lj["alive"] < 0.8, f"alive {lj.get('alive')}"),
              ("Loop type clear", (lj.get("type_over_motion") or 0) > 0.15, f"type over motion {lj.get('type_over_motion')}"),
              ("Loop clip matches plate", lj.get("clip_delta0") is not None and lj["clip_delta0"] > 9, f"Δ {lj.get('clip_delta0')}"),
              ("Loop visible", lj.get("peak", 1) < 0.06 or lj.get("mean", 1) < 0.025, f"peak {lj.get('peak')} mean {lj.get('mean')}")]
    f = [{"gate": g, "got": got, "want": ""} for g, bad, got in checks if bad]
    return f or [{"gate": "Loop gates", "got": "loop.json ok=false", "want": "every ✓ line of poster.py loop"}]


def flat(obj, pre=""):
    """a JSON spec → {path: value} for leaves (lists by index), for the fix-recipe diff"""
    out = {}
    if isinstance(obj, dict):
        for k, v in obj.items():
            out.update(flat(v, f"{pre}.{k}" if pre else str(k)))
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            out.update(flat(v, f"{pre}[{i}]"))
    else:
        out[pre] = obj
    return out


def diff(a, b, limit=12):
    fa, fb = flat(a), flat(b)
    keys = sorted(set(fa) | set(fb))
    ch = []
    for k in keys:
        if fa.get(k) != fb.get(k):
            ch.append({"path": k, "from": str(fa.get(k))[:80] if k in fa else None, "to": str(fb.get(k))[:80] if k in fb else None})
    return ch[:limit], len(ch)


def read_ledger():
    rows = []
    if LEDGER.exists():
        for line in LEDGER.read_text().splitlines():
            try:
                rows.append(json.loads(line))
            except ValueError:
                pass
    return rows


def record(kind, slug, quiet=False):
    """append this run to the ledger; save a fix recipe for every check that failed last run and passes now"""
    base, spec_name, audit_name = KIND_DIR[kind]
    d = ROOT / base / slug
    if slug.startswith("_") or not d.is_dir():
        return None
    p = d / audit_name
    if not p.exists():
        return None
    if kind == "loop":
        try:
            fails = loop_fails(json.loads(p.read_text()))
        except ValueError:
            return None
        verdict = "PASS" if not fails else "FAIL"
    else:
        txt = p.read_text()
        fails = parse(txt)
        verdict = "PASS" if txt.startswith("PASS") or (not fails and "FAIL" not in txt.splitlines()[0]) else "FAIL"
    try:
        spec = json.loads((d / spec_name).read_text())
    except (OSError, ValueError):
        spec = {}
    sha = hashlib.sha256(json.dumps(spec, sort_keys=True).encode()).hexdigest()[:12]
    key = f"{kind}:{slug}"
    STATE.mkdir(parents=True, exist_ok=True)
    sp = STATE / (re.sub(r"[^\w.-]", "_", key) + ".json")
    prev = json.loads(sp.read_text()) if sp.exists() else None
    run = (prev or {}).get("run", 0) + 1
    gates = [f["gate"] for f in fails]
    if prev and prev.get("fails"):
        cleared = [g for g in prev["fails"] if g not in gates]
        if cleared:
            changes, n = diff(prev.get("spec") or {}, spec)
            rec = json.loads(RECIPES.read_text()) if RECIPES.exists() else {}
            for g in cleared:
                rec.setdefault(g, []).append({"post": slug, "kind": kind, "at": now(), "changed": n,
                                              "changes": changes or [{"path": "(no spec change: assets, page or engine)"}]})
                rec[g] = rec[g][-5:]
            RECIPES.parent.mkdir(parents=True, exist_ok=True)
            RECIPES.write_text(json.dumps(rec, indent=1, ensure_ascii=False) + "\n")
    sp.write_text(json.dumps({"run": run, "fails": gates, "spec": spec}, ensure_ascii=False) + "\n")
    row = {"at": now(), "kind": kind, "slug": slug, "run": run, "verdict": verdict, "spec": sha, "fails": fails}
    with LEDGER.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(row, ensure_ascii=False) + "\n")
    if not quiet:
        print(f"  audit ledger: {key} run {run} · {verdict}" + (f" · {len(fails)} failed" if fails else ""))
    return row


def post_of(slug):
    """a cover poster belongs to its carousel: midday-2026-12-08-cover → midday-2026-12-08"""
    return re.sub(r"-cover(-[a-z0-9]+)?$", "", slug)


def taste_names():
    try:
        g = json.loads(GATES.read_text())
    except (OSError, ValueError):
        return set()
    return set(g.get("carousel_taste", [])) | set(g.get("poster_taste", []))


def editor_liked():
    """posts the editor published or loved (studio/ratings.json)"""
    try:
        r = json.loads(RATINGS.read_text())
    except (OSError, ValueError):
        return set()
    out = set()
    for x in r if isinstance(r, list) else []:
        n = str(x.get("notes", "")).lower()
        if x.get("published") or x.get("colour") == "loved" or re.search(r"\bloved?\b|\bgreat\b|\bperfect\b|keep it like this", n):
            out.add(post_of(str(x.get("slug", ""))))
    return out


def review(quiet=False):
    rows = read_ledger()
    order = []                                         # posts in first-seen order
    by_post = {}
    for r in rows:
        p = post_of(r["slug"])
        if p not in by_post:
            order.append(p)
            by_post[p] = []
        by_post[p].append(r)
    recent = order[-WINDOW:]
    taste = taste_names()
    liked = editor_liked()
    recipes = json.loads(RECIPES.read_text()) if RECIPES.exists() else {}
    stats = {}
    for p in recent:
        seen = {}
        for r in by_post[p]:
            for f in r["fails"]:
                s = seen.setdefault(f["gate"], {"runs": 0, "last": f})
                s["runs"] += 1
                s["last"] = f
        final = {}                                     # each (kind, slug)'s last run in this post
        for r in by_post[p]:
            final[(r["kind"], r["slug"])] = r
        final_fails = {f["gate"] for r in final.values() for f in r["fails"]}
        for g, s in seen.items():
            st = stats.setdefault(g, {"posts": [], "final": [], "stuck": [], "last": s["last"]})
            st["posts"].append(p)
            st["last"] = s["last"]
            if g in final_fails:
                st["final"].append(p)
                if s["runs"] >= STUCK:
                    st["stuck"].append(p)
    # 1. lessons for repeat offenders (retire the rest by rebuilding the file)
    lessons = sorted(((g, s) for g, s in stats.items() if len(s["posts"]) >= REPEAT and g not in taste),
                     key=lambda x: -len(x[1]["posts"]))
    lines = ["# Lessons from failed audits — read before you build",
             "",
             "Written by `engine/audit_learn.py review` after every audit (editor 2026-12-08). Each lesson is a check that failed in",
             f"≥ {REPEAT} of the last {WINDOW} posts. Before the first render, check your post against each one, and when it fails",
             "try the fix that cleared it before. A lesson retires by itself after it stops failing. Generated: never hand-edit;",
             "the editor's rules stay in PLAYBOOK / AGENTS.md.", ""]
    if not lessons:
        lines.append("_No repeat failures in the last posts._")
    for g, s in lessons:
        want = s["last"].get("want") or ""
        lines.append(f"## {g} — failed in {len(s['posts'])} of the last {len(recent)} posts")
        if want:
            lines.append(f"- **Needs:** {want}")
        lines.append(f"- **Last seen:** {s['posts'][-1]} — {s['last'].get('got', '')}")
        for rc in (recipes.get(g) or [])[-2:]:
            ch = "; ".join(f"`{c['path']}`" + (f" → {c['to']}" if c.get("to") else "") for c in rc["changes"][:4])
            lines.append(f"- **Cleared before** on {rc['post']} by changing: {ch}")
        lines.append("")
    LESSONS.write_text("\n".join(lines).rstrip() + "\n")
    # 2. proposals
    PROPOSALS.mkdir(parents=True, exist_ok=True)
    made = []
    for g, s in stats.items():
        liked_fail = [p for p in s["final"] if p in liked]
        if g not in taste and len(liked_fail) >= STRICT:
            made.append(propose("taste", g, f"'{g}' was still failing on {len(liked_fail)} posts you loved or published "
                                f"({', '.join(liked_fail[-4:])}). Make it a taste note (shown, never blocks)?", liked_fail))
        if len(s["stuck"]) >= 2:
            made.append(propose("engine", g, f"'{g}' kept failing after {STUCK}+ fix rounds on {len(s['stuck'])} posts "
                                f"({', '.join(s['stuck'][-4:])}): the agents can't clear it, so the engine or the check likely "
                                f"needs a fix. Last: {s['last'].get('got', '')[:160]}", s["stuck"]))
    applied = apply_accepted()
    if not quiet:
        print(f"  audit learn: {len(lessons)} lesson(s) in studio/LESSONS.md · {sum(1 for m in made if m)} new proposal(s)"
              + (f" · {applied} accepted request(s) filed" if applied else ""))
    return lessons


def propose(kind, gate, why, posts):
    pid = f"{kind}-{re.sub(r'[^a-z0-9]+', '-', gate.lower()).strip('-')[:50]}"
    p = PROPOSALS / f"{pid}.json"
    if p.exists():
        j = json.loads(p.read_text())
        if j.get("status") != "pending":
            return None                                 # answered: never re-asked (a rejected proposal stays rejected)
        j.update(why=why, posts=posts[-6:], updated=now())
        p.write_text(json.dumps(j, indent=1, ensure_ascii=False) + "\n")
        return None
    j = {"id": pid, "kind": kind, "gate": gate, "why": why, "posts": posts[-6:], "status": "pending", "created": now(),
         "action": "move the check to the taste list in studio/gates.json" if kind == "taste"
         else "file an engine request in studio/requests.md for the next maintenance session"}
    p.write_text(json.dumps(j, indent=1, ensure_ascii=False) + "\n")
    return pid


def apply_accepted():
    """accepted engine requests → studio/requests.md (once). Taste proposals are applied by RM Inbox in the same commit."""
    n = 0
    for p in sorted(PROPOSALS.glob("*.json")):
        j = json.loads(p.read_text())
        if j.get("kind") == "engine" and j.get("status") == "accepted" and not j.get("filed"):
            with REQUESTS.open("a", encoding="utf-8") as fh:
                fh.write(f"\n- **{now()[:10]} · audit learn: '{j['gate']}' keeps failing** — {j['why']} (accepted by the editor in "
                         "RM Inbox; studio/rule-proposals/" + p.name + ")\n")
            j["filed"] = now()
            p.write_text(json.dumps(j, indent=1, ensure_ascii=False) + "\n")
            n += 1
    return n


def brief():
    print(LESSONS.read_text() if LESSONS.exists() else "No lessons yet.")


def status(slug):
    rows = read_ledger()
    post = post_of(slug)
    order = []
    for r in rows:
        p = post_of(r["slug"])
        if p not in order:
            order.append(p)
    recent = set(order[-WINDOW:])
    count = {}
    for r in rows:
        if post_of(r["slug"]) in recent:
            for f in r["fails"]:
                count.setdefault(f["gate"], set()).add(post_of(r["slug"]))
    mine = [r for r in rows if post_of(r["slug"]) == post]
    for r in mine:
        print(f"{r['kind']}:{r['slug']} run {r['run']} · {r['verdict']}")
        for f in r["fails"]:
            print(f"   ✗ {f['gate']} · seen in {len(count.get(f['gate'], ()))} of the last {len(recent)} posts")


def backfill():
    if LEDGER.exists() and LEDGER.stat().st_size:
        print("ledger already has rows; backfill skipped")
        return
    n = 0
    for kind in ("poster", "carousel"):
        base = ROOT / KIND_DIR[kind][0]
        dirs = sorted((d for d in base.iterdir() if (d / "audit.txt").exists() and not d.name.startswith("_")),
                      key=lambda d: (d / "audit.txt").stat().st_mtime)
        for d in dirs:
            if record(kind, d.name, quiet=True):
                n += 1
    print(f"backfilled {n} audit(s)")


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("record"); s.add_argument("kind", choices=list(KIND_DIR)); s.add_argument("slug")
    sub.add_parser("review"); sub.add_parser("brief"); sub.add_parser("backfill")
    s = sub.add_parser("status"); s.add_argument("slug")
    a = ap.parse_args()
    if a.cmd == "record":
        record(a.kind, a.slug)
        review()
    elif a.cmd == "review":
        review()
    elif a.cmd == "brief":
        brief()
    elif a.cmd == "backfill":
        backfill()
        review()
    else:
        status(a.slug)


def after_audit(kind, slug):
    """called by the engines: never lets a learning hiccup break a render"""
    try:
        if record(kind, slug):
            review(quiet=False)
    except Exception as exc:  # noqa: BLE001
        print(f"  audit learn skipped: {exc}", file=sys.stderr)


if __name__ == "__main__":
    main()
