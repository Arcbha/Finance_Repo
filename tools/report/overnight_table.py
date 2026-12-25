"""tools/report/overnight_table.py [YYYYMMDD-HHMM] — one row per post built since that time (IST in the request names): kind, attempts,
outcome, preview, tokens by model and dollars for the whole post. Code only, from the build requests and token_ledger; for the
consolidated report Archit asked for on 26 Dec 2026. Run from the repository root."""
import glob
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "engine"))
import token_ledger as tl, post_cost
since = sys.argv[1] if len(sys.argv) > 1 else "20261225-2311"
slugs = {}
for f in sorted(glob.glob("studio/schedule/build/build-*.json")):
    stamp = Path(f).stem[6:19]
    if stamp < since: continue
    d = json.load(open(f)); slugs.setdefault(d["slug"], []).append((stamp, d.get("status")))
print("| Post | Kind | Attempts tonight | Outcome | Preview | DeepSeek | Sol | Opus | Sonnet | Tokens (whole post) | $ (whole post) |")
print("|---|---|---|---|---|---|---|---|---|---|---|")
for s, runs in slugs.items():
    g = tl.post(s); t = g["lifetime"]; m = {k: v["tokens"] for k, v in t["models"].items()}
    kind = "reel" if s.startswith("flow-") else "carousel"
    prev = next((p for p in [f"studio/previews/{s}.mp4", f"studio/previews/{s}.jpg", f"studio/previews/{s}"] if Path(p).exists()), "")
    print(f"| {s} | {kind} | {len(runs)} ({', '.join(x[1] or '?' for x in runs)}) | {g['outcome'] or 'not finished'} | {'yes' if prev else '—'} | "
          f"{m.get('deepseek',0):,} | {m.get('sol',0):,} | {m.get('opus',0):,} | {m.get('sonnet',0):,} | {t['tokens']:,} ({t['attempts']} att.) | {t['usd']:.3f} |")
