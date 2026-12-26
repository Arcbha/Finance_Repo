#!/usr/bin/env python3
"""engine/learning_board.py save · day [YYYY-MM-DD] — the production half of RM Inbox → Studio → Analytics → Learning & Improvement.

Archit 2026-12-25: today, yesterday, seven days and lifetime, "deterministically from existing execution receipts and learning records", with
no model call and no new scheduled chat. This adds up what the builds already saved, one row per IST day, so the page can sum any window
against its own clock and "today" is never yesterday's file. build_now.finish writes it after every build.

The page reads the other records where they live, so each shows as soon as it changes: findings from learnings/index.json on the `learnings`
branch, past failures from studio/benchmarks/history.json, our own sessions from studio/dev-usage.json. Nothing here opens the learnings
branch: what the other account submits never reaches a build.

A day's row (every figure adds up over days; a missing key is zero):
  attempted · settled · first_try     posts first started from their facts that day; of them, those that ended or failed once; of those,
                                      the ones finished clean with no failed build before
  completed · needs_repair            posts that ended that day; only a clean end is a completed post (post_cost.outcome)
  done_tokens · done_usd · done_builds   everything the completed posts took, failed builds included
  builds · tokens · usd · unread      every carousel build that ended that day; unread = builds with a meter nobody read
  steps · steps_first                 build steps that asked a model, and those whose first answer passed our checks (kept since 22 December 2026)
  reviews · rechecks                  whole looks and looks at repaired slides (kept since 22 December 2026)
  paid_twice                          the same request paid again: a call resent after its run died, a picture answer lost on the way
  rebought · rebought_usd             a picture or clip bought again for a place an earlier build had filled (its brief may have changed)
  asked_again                         a stage asked its model again in the same build because our checks refused the answer
  reels_attempted · reels_completed   the flow reel's own build requests
"""
import json
import sys
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE / "engine"))
import post_cost  # noqa: E402
import token_ledger  # noqa: E402

OUT = "studio/learning-board.json"
IST = timezone(timedelta(hours=5, minutes=30))
ONE_ANSWER = ("facts", "plan", "slides", "creative")      # a review and its rechecks are several calls by design
MONEY = ("done_usd", "usd", "rebought_usd")


def moment(at):
    try:
        t = datetime.fromisoformat(str(at).replace("Z", "+00:00"))
    except ValueError:
        return None
    return t if t.tzinfo else t.replace(tzinfo=IST)


def day(at):
    t = moment(at)
    return t and t.astimezone(IST).date().isoformat()


def requests(root):
    return [r for f in sorted((root / "studio/schedule/build").glob("*.json")) if isinstance(r := post_cost.rj(f, {}), dict)]


def ended(slug, root):
    """when the post's job was last done"""
    got = [h.get("at") for h in post_cost.rj(root / "studio/jobs" / f"{slug}.json", {}).get("history") or [] if h.get("stage") == "done"]
    return got[-1] if got else None


def bought(attempts, runs):
    """[(when, dollars)] of each picture or clip whose place in the post an earlier build had already filled"""
    out, filled = [], set()
    for a in attempts:
        mine = [m for m in (runs.get(a["run"]) or {}).get("measurements") or [] if m.get("model") in token_ledger.MEDIA]
        place = lambda m: (m["model"], m.get("role"), m.get("slide_number"))  # noqa: E731
        out += [(m.get("at") or a["at"], float(m.get("spend") or 0)) for m in mine if place(m) in filled]
        filled |= {place(m) for m in mine}
    return out


def days(root=HERE):
    """{IST day: its row}"""
    book = defaultdict(Counter)

    def add(at, **more):
        if day(at):
            book[day(at)].update(more)

    posts = token_ledger.overview(root, days=36_500)["posts"]
    runs, asked = post_cost.receipts(), requests(root)
    for p in posts:
        tries, slug = p["attempts"], p["slug"]
        for a in tries:
            add(a["at"], builds=1, tokens=a["tokens"], usd=a["usd"].get("total") or 0, unread=int(bool(a["unknown"])), reviews=a["reviews"][0], rechecks=a["reviews"][1],
                steps_first=a["first_pass"][0], steps=a["first_pass"][1],
                paid_twice=sum(int(m.get("lost_answers") or 0) for m in (runs.get(a["run"]) or {}).get("measurements") or []))
        for at, usd in bought(tries, runs):
            add(at, rebought=1, rebought_usd=usd)
        end = p["outcome"] and (ended(slug, root) or tries[-1]["at"])
        good = p["outcome"] == "publishable"
        if end:
            add(end, **({"completed": 1, "done_tokens": p["lifetime"]["tokens"], "done_usd": p["lifetime"]["usd"], "done_builds": len(tries)} if good else {"needs_repair": 1}))
        first = next((a["at"] for a in tries if a["kind"] == "fresh"), None)
        if first:
            fell = [r.get("finished") or r.get("added") for r in asked if r.get("slug") == slug and r.get("status") in ("failed", "dead")]
            fell += [a["at"] for a in tries if a["status"] in ("failed", "dead")]        # a request keeps only its last attempt's word
            before = [t for t in map(moment, fell) if t and (not end or t < moment(end))]
            add(first, attempted=1, settled=int(bool(end or before)), first_try=int(good and not before))
    for f in sorted((root / "studio/carousels").glob("*/.paid-calls.json")):
        rows = [r for r in post_cost.rj(f, {}).values() if isinstance(r, dict)]
        for r in rows:
            if r.get("resent_after"):
                add(r.get("at"), paid_twice=1)
        same = defaultdict(list)
        for r in rows:
            if r.get("step") in ONE_ANSWER:
                same[r.get("req"), r.get("attempt"), r["step"]].append(str(r.get("at")))
        for ats in same.values():
            for at in sorted(ats)[1:]:
                add(at, asked_again=1)
    reels = defaultdict(list)
    for r in asked:
        if r.get("kind") == "flowviz":
            reels[r.get("slug")].append(r)
    for rows in reels.values():
        add(min(str(r.get("added")) for r in rows), reels_attempted=1)
        done = [str(r.get("finished")) for r in rows if r.get("status") == "done"]
        if done:
            add(min(done), reels_completed=1)
    return {d: {k: round(v, 4) if k in MONEY else v for k, v in sorted(row.items()) if v} for d, row in sorted(book.items())}


def recovery(root, kept):
    """the replay's figures as they stood at the end of each day: its own file holds only the newest"""
    card = post_cost.rj(root / "studio/benchmarks/history.json", {})
    o, d = card.get("original") or {}, day(card.get("at"))
    if not o or not d:
        return kept
    return {**kept, d: {"cleared": o.get("cleared", 0), "earlier": o.get("earlier", 0), "failed": card.get("builds_failed", 0),
                        "finished": len(card.get("completed_posts") or []), "posts": card.get("posts", 0)}}


def board(root=HERE):
    rows = days(root)
    kept = post_cost.rj(root / OUT, {}).get("recovery") or {}
    return {"version": 1, "at": max((str(r["at"]) for r in post_cost.receipts().values() if r.get("at")), default=None),
            "since": min(rows, default=None), "target": {"tokens": token_ledger.TARGET["total"], "usd": token_ledger.USD}, "days": rows, "recovery": recovery(root, kept)}


def save(root=HERE):
    p = root / OUT
    p.write_text(json.dumps(board(root), ensure_ascii=False, separators=(",", ":")) + "\n")
    return p


def main(argv):
    if argv[1:] == ["save"]:
        print(save().relative_to(HERE))
        return 0
    if argv[1:2] == ["day"] and len(argv) < 4:
        d = argv[2] if len(argv) == 3 else datetime.now(IST).date().isoformat()
        row = days().get(d)
        print(f"{d}: " + (" · ".join(f"{k.replace('_', ' ')} {v:,}" for k, v in row.items()) if row else "no build ended"))
        return 0
    sys.exit(__doc__)


if __name__ == "__main__":
    sys.exit(main(sys.argv))
