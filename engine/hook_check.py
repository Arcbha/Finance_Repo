#!/usr/bin/env python3
"""engine/hook_check.py — every word in the opening hook has a job in the story (editor, 2026-11-05: "no important text
coming but random gibberish … the name of the company should be coming to drive context … every text that comes on the
frames has to have a purpose with the larger news").

    python3 engine/hook_check.py <slug>       → audit/hook.json + one line; exit 1 on a fail

The shot list declares the hook's words up front:
    "opener": {"style": "bold", "company": ["Sun Pharma", "SUNPHARMA"],
               "texts": [{"text": "Sun Pharma", "purpose": "company"}, {"text": "profit fell 36%", "purpose": "figure"},
                         {"text": "so why did shares rise?", "purpose": "tension"}, …]}
purpose ∈ company · figure · tension · payoff · context. Checks, over the opener window (the first shot, ≤ 5 s):
  1. declared: a company (name or ticker) and texts covering at least company + figure + tension;
  2. the company is ON SCREEN by 1.0 s;
  3. every text visible on screen is part of a declared text (letters typed on or split around the subject count) —
     anything else ("Wait,", "Look,", "TRACK X 0542 Y 0699", "tracking the") is filler and fails.
The PREVIEW stamp is ignored. Captions are not scanned (hooks run with subtitles off).
"""
import asyncio, json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "engine"))
PURPOSES = {"company", "figure", "tension", "payoff", "context"}


def norm(s):
    s = s.replace("−", "-").replace("’", "'").lower()
    return re.sub(r"\s+", " ", re.sub(r"[^\w%₹$.\-+' ]", " ", s)).strip()


def check(slug):
    import style_audit as sa
    import compile as compiler
    reel = ROOT / "studio/reels" / slug
    sl = json.loads((reel / "shotlist.json").read_text())
    op = sl.get("opener") or {}
    if not op:
        return {"pass": True, "note": "no opener declared"}
    fails = []
    company = op.get("company")
    company = [company] if isinstance(company, str) else (company or [])
    texts = op.get("texts") or []
    bad = [t for t in texts if t.get("purpose") not in PURPOSES or not t.get("text")]
    have = {t.get("purpose") for t in texts}
    if not company:
        fails.append("opener.company is not declared (name or ticker)")
    if bad:
        fails.append(f"{len(bad)} declared text(s) without a valid purpose ({', '.join(sorted(PURPOSES))})")
    miss = {"company", "figure", "tension"} - have
    if miss:
        fails.append(f"declared texts lack a {', '.join(sorted(miss))} line — the hook must say who, what happened, and the twist")
    _, tl = compiler.compile_reel(slug)
    end = tl["shots"][1]["at"]["in"] if len(tl["shots"]) > 1 else tl["duration"]
    end = min(end, 5.0)
    times = [round(x * 0.1, 2) for x in range(int(end * 10) + 1)]
    _, _, _, reads, _ = asyncio.run(sa.dom_scan(reel, [], [], times))
    pool = " | ".join(norm(t["text"]) for t in texts) + " | " + " | ".join(norm(c) for c in company)
    seen_company = None
    stray = {}
    for t in times:
        for raw in reads.get(t, []):
            if raw.startswith("PREVIEW"):
                continue
            n = norm(raw)
            if not n:
                continue
            if seen_company is None and any(norm(c) in n or n in norm(c) and len(n) >= 3 for c in company):
                seen_company = t
            if n not in pool and not all(w in pool for w in n.split()):
                stray.setdefault(raw.strip()[:40], t)
    if company and (seen_company is None or seen_company > 1.0):
        fails.append(f"company not on screen by 1.0 s (first seen: {seen_company if seen_company is not None else 'never'})")
    if stray:
        fails.append(f"{len(stray)} undeclared text(s) — filler with no job in the story: " +
                     ", ".join(f"{k!r} at {v:.1f}s" for k, v in list(stray.items())[:6]))
    res = {"pass": not fails, "fails": fails, "company_on_screen_s": seen_company, "declared": texts, "window_s": end}
    (reel / "audit").mkdir(exist_ok=True)
    (reel / "audit/hook.json").write_text(json.dumps(res, indent=1, ensure_ascii=False) + "\n")
    return res


def line(res):
    if res.get("note"):
        return res["note"]
    return ("✓ hook text: company on screen at " + f"{res['company_on_screen_s']}s, every word declared with a purpose") if res["pass"] \
        else "✗ hook text: " + " · ".join(res["fails"])


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    r = check(sys.argv[1])
    print(line(r))
    sys.exit(0 if r["pass"] else 1)
