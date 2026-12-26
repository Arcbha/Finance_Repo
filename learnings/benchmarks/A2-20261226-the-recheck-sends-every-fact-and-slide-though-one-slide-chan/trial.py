"""Paid second looks with switch 26_short_recheck against what the present request would have cost on the same post. No calls.
usage: python3 trial.py <slug> [repository]     exit 0 = keep the switch and name more posts, 1 = take it off, 2 = no paid one-slide look found
Limits set on 26 December 2026, before any paid use. The present request can be counted from the saved post: over 29 saved one-slide looks
the receipt was a median 1,340 tokens above that count (the command line's own words and the blind reading). Expected saving 1,219."""
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
slug, root = sys.argv[1], Path(sys.argv[2] if len(sys.argv) > 2 else ".").resolve()
sys.path[:0] = [str(root / "engine"), str(HERE)]
import cold_read  # noqa: E402
import recheck  # noqa: E402
import short_recheck as sr  # noqa: E402
import small_review  # noqa: E402
from named import load  # noqa: E402

OVER, SAVED, ANSWER = 1_340, 700, 2_600      # above the count · the least it must save · written: the saved median is 1,998
d = root / "studio/carousels" / slug
pack = cold_read.desk_pack(slug).read_text()
facts = {m[1]: m[2] for m in re.finditer(r"(?m)^- ([A-Za-z]+\d*\w*): (.*)", pack)}


def present(n):
    """tokens the present request sends for slide n of this post as it stands"""
    job = {"changed": [n], "own": [], "pictures": [], "old": json.loads((d / "cold-read.json").read_text())}
    sent = [{"text": t, "images": [{"label": a, "path": str(p.relative_to(root))} for a, p in shown if p.is_file()]} for t, shown in recheck.parts(slug, job, True)]
    sent = small_review.shrink(sent, d / "cold-read")
    return round(sum(len(m["text"]) / 2.7 + sum(small_review.picture_tokens(root / i["path"]) for i in m["images"]) for m in sent)) + OVER


ok = []
for r in sorted(json.loads((d / ".paid-calls.json").read_text()).values(), key=lambda r: r["at"]):
    j = load(r.get("reply") or r.get("earlier_reply") or r.get("refused_reply")) if r["step"] == "recheck" else None
    if not isinstance(j, dict) or not j.get("results") or not j.get("usage"):
        continue
    a, t = cold_read.merge(j["results"]), j["usage"][0]["attempts"][0].get("tokens") or {}
    desk = a.get("desk") or {}
    on = {x.get("slide") for k in ("figures", "fixes", "clearer") for x in desk.get(k) or []} | {x.get("slide") for x in a.get("confusions") or []}
    if len(on) != 1 or a.get("motion") or a.get("freshness") or not t.get("cache_write"):
        continue
    limit, sent = present(on.pop()) - SAVED, t["cache_write"] + t.get("input", 0) + t.get("cache_read", 0)
    missed = [x for x in desk.get("figures") or [] if str(x.get("fact") or "none").lower() == "none"
              and any(sr.figures(x.get("figure")) & sr.figures(v) for v in facts.values())]
    for what, good, seen in (("sent", sent <= limit, f"{sent:,} (≤ {limit:,})"), ("written", t["output"] <= ANSWER, f"{t['output']:,} (≤ {ANSWER:,})"),
                             ("the desk gave its verdict", bool(desk.get("verdict")), ""),
                             ("no figure without a fact that a fact left out holds", not missed, str(missed or ""))):
        ok.append(good)
        print("✓" if good else "✗", r["at"][5:16], what, seen)
if not ok:
    print("no paid one-slide look on this post")
    sys.exit(2)
print("By hand, before widening: read each changed slide beside notes.md. A wrong figure, date or name that a look passed takes the switch off.")
sys.exit(0 if all(ok) else 1)
