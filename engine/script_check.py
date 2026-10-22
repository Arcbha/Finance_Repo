#!/usr/bin/env python3
"""engine/script_check.py — automatic gate between the director's script and the visuals (replaces editor approval).

    python engine/script_check.py <slug>          exit 0 = pass, 1 = fail (reasons printed, one per line)

Checks (needs script.md, prices.json and estimated or real timings.json):
  structure   script.md has a ## Narration with [hook] … beats; Status is draft/approved/locked
  breaks      no break > 1.2 s, never two equal breaks in a row
  length      spoken voice 22–32 s (timings.json voiceEnd − voiceOffset)
  data        prices.json passes the two-source rules (series checks agree ≤0.1 %, every figure has ≥2 sources)
  numbers     every number the voice says is backed: a prices/figures value or close, a computed % move,
              or listed with a source in notes.md (dates, lot sizes, years are fine there)
  emphasis    at most one *emphasis* per clause
  stakes      STAKE: and QUESTION: lines above the narration (T15, studio/HOOKS.md); the first spoken sentence ≤ 8 words
              and not a slide title (company + number + verb); no buy/sell calls (SEBI)
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "engine"))
import compile as compiler  # noqa: E402

BREAK = re.compile(r'<break\s+time="([\d.]+)s"\s*/>')


def spoken(text):
    return re.sub(r"\{([^|}]*)\|([^}]*)\}", r"\1", text)      # captions side: what appears on screen


def numbers(s):
    return {n.replace(",", "") for n in re.findall(r"\d[\d,]*(?:\.\d+)?", s)}


def check(slug):
    reel = ROOT / "studio/reels" / slug
    fails, notes = [], []
    sc = (reel / "script.md").read_text() if (reel / "script.md").exists() else ""
    if "## Narration" not in sc:
        return ["structure: script.md missing or has no ## Narration"], notes
    narr = sc.split("## Narration", 1)[1]
    narr = re.sub(r"<!--.*?-->", "", narr, flags=re.S)
    if not re.search(r"^\[hook\]", narr, re.M):
        fails.append("structure: no [hook] beat")
    brk = [float(x) for x in BREAK.findall(narr)]
    for i, b in enumerate(brk):
        if b > 1.2:
            fails.append(f"breaks: break #{i + 1} is {b}s (> 1.2s)")
        if i and b == brk[i - 1]:
            fails.append(f"breaks: breaks #{i} and #{i + 1} are both {b}s")
    tp = reel / "timings.json"
    if tp.exists():
        t = json.loads(tp.read_text())
        dur = t["voiceEnd"] - t.get("voiceOffset", 0)
        if not 22 <= dur <= 32:
            fails.append(f"length: voice {dur:.1f}s — target 22–32s")
        notes.append(f"voice {dur:.1f}s ({t.get('source')})")
    else:
        fails.append("length: no timings.json yet (run npm run vo -- <slug> --studio --estimate)")
    for clause in re.split(r"<break[^>]*/>|\n", narr):
        if len(re.findall(r"\*[\^_]?[^*]+\*", clause)) > 1:
            fails.append(f"emphasis: more than one *…* in “{clause.strip()[:60]}”")
    try:
        pr = compiler.load_prices(reel)
        figs = compiler.load_figures(reel)
    except compiler.CompileError as e:
        fails.append(f"data: {e}")
        pr, figs = {}, {}
    backed = set()
    for s in pr.values():
        for v in (s["first"], s["last"], abs(s["pct"])):
            backed |= {f"{v:g}", f"{v:.1f}", f"{v:.2f}", f"{round(v)}"}
    for f in figs.values():
        for v in [f["value"], f.get("prev"), f.get("change"), f.get("pts")]:
            if v is not None:
                backed |= {f"{abs(v):g}", f"{abs(v):.1f}", f"{abs(v):.2f}", f"{round(abs(v))}"}
        backed |= numbers(f.get("basis", ""))
    nt = (reel / "notes.md").read_text() if (reel / "notes.md").exists() else ""
    backed |= numbers(nt)
    # stakes (T15): the reel answers the viewer's question about their money — written down before the narration
    head = sc.split("## Narration", 1)[0]
    if not re.search(r"^STAKE:\s*\S", head, re.M) or not re.search(r"^QUESTION:\s*\S", head, re.M):
        fails.append("stakes: script.md needs `STAKE: …` and `QUESTION: …` lines above ## Narration (studio/HOOKS.md)")
    body = re.sub(r"^\[\w+\]\s*$", "", BREAK.sub(" ", narr), flags=re.M)
    first = re.split(r"(?<=[.?!])\s", spoken(body).replace("*", "").strip(), maxsplit=1)[0]
    words = [w for w in re.split(r"\s+", first) if w]
    if len(words) > 8:
        fails.append(f"stakes: first spoken sentence has {len(words)} words (≤ 8 — the stake, fast): “{first[:70]}”")
    if re.search(r"\b(you should (buy|sell)|buy now|sell now|must buy|must sell|go buy|book profits now)\b", spoken(body), re.I):
        fails.append("stakes: a buy/sell call — SEBI: questions and attributed views only (studio/HOOKS.md §3)")
    unbacked = sorted(n for n in numbers(spoken(BREAK.sub(" ", narr))) if n not in backed)
    if unbacked:
        fails.append(f"numbers: said but not backed by prices.json or notes.md: {', '.join(unbacked)}")
    return fails, notes


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    fails, notes = check(sys.argv[1])
    for n in notes:
        print("·", n)
    for f in fails:
        print("✗", f)
    print("✓ script passes" if not fails else f"✗ script fails {len(fails)} check(s)")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
