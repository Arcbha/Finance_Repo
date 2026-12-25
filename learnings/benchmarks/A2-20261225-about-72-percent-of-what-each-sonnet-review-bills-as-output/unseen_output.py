"""Billed output of each saved Sonnet review against the length of the answer it returned. Reads .paid-calls.json only. Run from the repository's root."""
import glob, json, statistics as st
rows = {"review": [], "recheck": []}
for f in sorted(glob.glob("studio/carousels/*/.paid-calls.json")):
    for r in json.load(open(f)).values():
        t = r.get("reply")
        if r.get("provider") != "claude-sonnet" or not isinstance(t, dict) or r["step"] not in rows:
            continue
        text = sum(len(x if isinstance(x, str) else json.dumps(x, ensure_ascii=False)) for x in t.get("results") or [t.get("result") or ""])
        out = sum(int((a.get("tokens") or {}).get("output") or 0) for u in t.get("usage") or [] for a in u.get("attempts") or [])
        if text and out:
            rows[r["step"]].append((out, text, f.split("/")[2], r["at"][:10]))
for step, xs in rows.items():
    for out, text, slug, day in xs:
        print(f"{step:8} {day} {slug:26} billed {out:5}  answer {text:5} characters, at most about {text // 3:4} tokens")
    b, a = sum(x[0] for x in xs), sum(x[1] // 3 for x in xs)
    print(f"== {step}: {len(xs)} answers, billed {b:,} (median {st.median(x[0] for x in xs):,.0f}), answers about {a:,}, unseen about {100 * (b - a) / b:.0f} %, {round((b - a) / len(xs)):,} a call\n")
