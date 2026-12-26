"""One paid post with switch 25_short_cover_answer against the saved cover calls. Reads saved files, no calls.
usage: python3 trial.py <slug> [repository]     exit 0 = keep the switch and name more posts, 1 = take it off, 2 = no paid cover call found"""
import glob
import json
import re
import statistics as st
import sys

slug, root = sys.argv[1], (sys.argv[2] if len(sys.argv) > 2 else ".")
SINCE = "2026-12-25T18"                # the cover call as it is now: low effort, one request
CALL, SECOND = 21_000, 7_500           # below every first call of the baseline (lowest 21,596) and of the second requests (lowest 8,990)


def calls(f):
    out = []
    for line in open(f):
        d = json.loads(line)
        if d.get("step") == "creative" and d.get("at", "") > SINCE:
            out += [c["tokens"] for c in d.get("calls") or [] if c.get("tokens")]
    return out


base = {f.split("/")[-2]: calls(f) for f in glob.glob(f"{root}/studio/carousels/*/steps.jsonl")}
mine = base.pop(slug, [])
first = [v[0] for v in base.values() if v]
if not mine:
    print("no paid cover call on this post")
    sys.exit(2)
print(f"baseline: {len(first)} first calls, median {st.median(first):,.0f}, {min(first):,} to {max(first):,}")
print(f"{slug}: {', '.join(f'{x:,}' for x in mine)} tokens")
rows = [r for r in json.load(open(f"{root}/studio/carousels/{slug}/.paid-calls.json")).values() if r["step"] == "creative"]
rows.sort(key=lambda r: r["at"])
text = next((r[k] for r in rows for k in ("reply", "refused_reply", "earlier_reply") if isinstance(r.get(k), str)), "")
got = json.loads(text[text.find("{"):text.rfind("}") + 1]) if text else {}
said = [x for x in str(got.get("strategy") or "").splitlines() if x.strip() and not x.startswith("#")]
checks = [x for x in said if re.match(r"\W*CHECK slide", x)]
tests = [("the first call is below every one of the baseline", mine[0] <= CALL, f"{mine[0]:,} (≤ {CALL:,})"),
         ("no second request, or a short one", len(mine) == 1 or max(mine[1:]) <= SECOND, f"{len(mine)} call(s)"),
         ("the strategy keeps to five lines and its CHECK lines", bool(said) and len(said) - len(checks) <= 6, f"{len(said) - len(checks)} + {len(checks)}"),
         ("no list was copied after all", bool(got) and "offered" not in json.dumps(got.get("cover_spec") or {}), "")]
for what, ok, seen in tests:
    print("✓" if ok else "✗", what, seen)
for x in checks:
    print("  read by hand:", x)
print("By hand, before widening: is the cover as strong as the last five, does the post's own audit and review say nothing new about the cover, "
      "and is any CHECK line right about a slide the review also questioned?")
sys.exit(0 if all(ok for _, ok, _ in tests) else 1)
