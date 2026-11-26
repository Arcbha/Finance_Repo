#!/usr/bin/env python3
"""engine/build_now.py — RM Inbox "Build now" (editor, 2026-11-26: a story link / screenshots + an optional note + an optional
cover-art reference from the phone, and the post builds itself on GitHub right away).

RM Inbox → Add → News → "Send & build now" commits news/inbox/<slug>/ (meta.json with "kind", "notes"), optionally
studio/editor-assets/<slug>/cover-inspiration.<ext>, and studio/schedule/build/<stem>.json =
{"slug", "kind": "carousel|poster|reel", "note", "added", "status": "pending"}.
.github/workflows/build-now.yml runs Claude Code headless (the editor's Claude plan OAuth token) with engine/prompts/build-now.md (the full /carousel, /poster or
/reel visual pipeline, agents included) and pushes the result to main, where RM Inbox → Studio shows it.

    python3 engine/build_now.py request <slug> [--kind carousel] [--note "…"]
    python3 engine/build_now.py prepare                  CI: newest pending request → GITHUB_OUTPUT (id, slug, kind, note)
    python3 engine/build_now.py finish <id> <outcome>    CI: check the output exists, read its audit, mark done / failed
"""
import json, os, re, sys
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent.parent
Q = ROOT / "studio/schedule/build"
IST = ZoneInfo("Asia/Kolkata")
KINDS = ("carousel", "poster", "reel", "premarket", "postmarket")   # pre/post: RM Inbox → Pre & Post → Build now (slug <kind>-<date>)


def now():
    return datetime.now(IST).isoformat(timespec="seconds")


def wj(p, d):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(d, indent=2, ensure_ascii=False) + "\n")


def request(slug, kind="carousel", note=""):
    if kind not in KINDS:
        sys.exit(f"kind must be one of {KINDS}")
    if not (ROOT / "news/inbox" / slug).is_dir():
        sys.exit(f"no story at news/inbox/{slug}")
    stem = f"build-{datetime.now(IST):%Y%m%d-%H%M%S}-{slug}"[:90]
    wj(Q / f"{stem}.json", {"slug": slug, "kind": kind, "note": note, "added": now(), "status": "pending", "by": "chat"})
    print(f"✓ {stem} — push to main and the build-now Action runs it")


def prepare():
    pend = [p for p in sorted(Q.glob("*.json"), reverse=True) if json.loads(p.read_text()).get("status", "pending") == "pending"]
    if not pend:
        print("nothing pending"); sys.exit(0)
    p = pend[0]
    r = json.loads(p.read_text())
    r.update(status="running", started=now())
    wj(p, r)
    vals = {"id": p.stem, "slug": r["slug"], "kind": r.get("kind", "carousel"), "note": (r.get("note") or "").replace("\n", " ")[:400]}
    gh = os.environ.get("GITHUB_OUTPUT")
    if gh:
        with open(gh, "a") as f:
            for k, v in vals.items():
                f.write(f"{k}={v}\n")
    print(json.dumps(vals))


def output_of(kind, slug):
    """(found, verdict line, preview path) for what the pipeline should have made"""
    if kind in ("carousel", "premarket", "postmarket"):
        d = ROOT / "studio/carousels" / slug
        a = d / "audit.txt"
        verdict = a.read_text().splitlines()[0] if a.exists() else ""
        return (d / "out/01.png").exists(), verdict, f"studio/carousels/{slug}/contact.jpg"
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


def finish(rid, outcome):
    p = Q / f"{rid}.json"
    r = json.loads(p.read_text())
    found, verdict, preview = output_of(r.get("kind", "carousel"), r["slug"])
    said = ""
    log = os.environ.get("CLAUDE_LOG")
    if log and Path(log).exists():
        said = " ".join(Path(log).read_text(errors="ignore").split())[-400:]
    if not os.environ.get("ANTHROPIC_API_KEY") and not os.environ.get("CLAUDE_CODE_OAUTH_TOKEN"):
        r.update(status="failed", error="GitHub gave the run no ANTHROPIC_API_KEY (Finance_Repo → Settings → Secrets and variables → Actions).")
    elif found:
        r.update(status="done", verdict=verdict or "rendered", preview=preview)
        if said:
            r["summary"] = said[-300:]
    else:
        why = said or f"the run ended ({outcome}) without a render"
        if re.search(r"usage limit|limit reached|rate.?limit|resets?", why, re.I):
            why = "Your Claude plan's usage limit was reached mid-build. The work so far is saved; tap Build now again after it resets to continue."
        r.update(status="failed", error=why[-400:])
    r["finished"] = now()
    wj(p, r)
    print(f"{r['status']}: {r.get('verdict') or r.get('error', '')}")


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a or a[0] not in ("request", "prepare", "finish"):
        sys.exit(__doc__)
    if a[0] == "request":
        kind = a[a.index("--kind") + 1] if "--kind" in a else "carousel"
        note = a[a.index("--note") + 1] if "--note" in a else ""
        request(a[1], kind, note)
    elif a[0] == "prepare":
        prepare()
    else:
        finish(a[1], a[2] if len(a) > 2 else "?")
