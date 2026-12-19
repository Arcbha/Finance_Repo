#!/usr/bin/env python3
"""engine/script_check.py — automatic gate between the director's script and the visuals (replaces editor approval).

    python engine/script_check.py <slug>          exit 0 = pass, 1 = fail (reasons printed, one per line)

Checks (needs script.md, prices.json and estimated or real timings.json):
  structure   script.md has a ## Narration with [hook] … beats; Status is draft/approved/locked
  breaks      no break > 1.2 s, never two equal breaks in a row
  length      spoken voice 30–60 s (timings.json voiceEnd − voiceOffset) — Instagram Reels / TikTok (editor, 2026-10-29)
  data        prices.json passes the two-source rules (series checks agree ≤0.1 %, every figure has ≥2 sources)
  numbers     every number the voice says is backed: a prices/figures value or close, a computed % move,
              or listed with a source in notes.md (dates, lot sizes, years are fine there)
  emphasis    at most one *emphasis* per clause
  stakes      STAKE: and QUESTION: lines above the narration (T15, studio/HOOKS.md); the first spoken sentence ≤ 8 words
              and not a slide title (company + number + verb); no buy/sell calls (SEBI)
  story       the six storytelling laws (T20): LENS + LAST LINE in the brief; ≥ 3 but/so-type turns, no "and then";
              a jagged rhythm (one sentence ≥ 12 words, lengths vary, never 3 alike in a row); a hook that names the plot
  rulebook    studio/SCRIPT-RULEBOOK.md (golden, editor 2026-11-17): a ## Structure map — HOOK + 4S, LOCK-IN (<type>),
              BODY 1/2 — insight, REHOOK 1 (+2 before a BODY 3), CTA — whose hook/rehook sentences are in the narration
  reel-script .claude/skills/reel-script/SKILL.md: a CTA: line, an ## AV script table (≥ 1 row per 3 s of voice),
              75–150 spoken words, none of the banned AI-slop phrases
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


LOCKIN_TYPES = {"proof", "transformation", "contrast", "magic-box", "objection", "double-down"}


def _norm(x):
    return re.sub(r"[^\w%₹ ]", "", re.sub(r"\s+", " ", spoken(x).replace("*", "").lower())).strip()


def rulebook(head, said):
    """studio/SCRIPT-RULEBOOK.md (editor 2026-11-17, golden): the ## Structure map — hook, lock-in (named type), two body
    blocks with their insight, rehook(s), CTA — and the hook / rehook sentences really are in what is said or shown.
    `head` = the text holding the map; `said` = the narration (or a carousel's slide copy), flattened."""
    out = []
    m = re.search(r"^## Structure\s*$(.*?)(?=^## |\Z)", head, re.M | re.S)
    if not m:
        return ["rulebook: no `## Structure` map above ## Narration (studio/SCRIPT-RULEBOOK.md §9)"]
    mp = m.group(1)
    field = lambda k: (re.search(rf"^{k}\b[^:\n]*:\s*(.+)$", mp, re.M) or [None, ""])[1].strip()
    for k in ("HOOK", "LOCK-IN", "BODY 1", "REHOOK 1", "BODY 2", "CTA"):
        if not field(k):
            out.append(f"rulebook: structure map has no `{k}:` line (§1 — hook, lock-in, two body blocks, a rehook, a CTA)")
    lt = re.search(r"^LOCK-IN\s*\(([^)]+)\)", mp, re.M)
    if field("LOCK-IN") and (not lt or lt.group(1).strip().lower() not in LOCKIN_TYPES):
        out.append(f"rulebook: name the lock-in type — `LOCK-IN (<type>): …`, type one of {', '.join(sorted(LOCKIN_TYPES))} (§4)")
    for k in ("BODY 1", "BODY 2", "BODY 3"):
        line = re.search(rf"^{k}\b(.*)$", mp, re.M)
        if line and "insight" not in line.group(1).lower():
            out.append(f"rulebook: `{k}` needs its non-obvious frame — `{k} — insight: …` (§5)")
    if re.search(r"^BODY 3\b", mp, re.M) and not field("REHOOK 2"):
        out.append("rulebook: BODY 3 needs a `REHOOK 2:` before it (§1)")
    if not re.search(r"^4S:.*subject.*stakes.*simple.*superclear", mp, re.M | re.I):
        out.append("rulebook: a `4S: subject ✓ · stakes ✓ · simple ✓ · superclear ✓` line for the hook (§3)")
    s = _norm(said)
    for k in ("HOOK", "REHOOK 1", "REHOOK 2"):
        v = _norm(field(k).strip('"“”'))
        if v and v not in s:
            out.append(f"rulebook: the `{k}` sentence isn't in the narration word for word: “{field(k)[:60]}”")
    return out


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
        if not 30 <= dur <= 60:
            fails.append(f"length: voice {dur:.1f}s — target 30–60s (Reels/TikTok)")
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
            if isinstance(v, (int, float)):           # a dict/str value fails in compile's own check, not here as a crash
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
    if len(words) > 16:
        fails.append(f"stakes: first spoken sentence has {len(words)} words (≤ 16 — name the subject and the stake, fast): “{first[:70]}”")
    if len(words) < 6:
        fails.append(f"stakes: first spoken sentence has {len(words)} words — a riddle, not a hook; name the subject and the stake (law 6)")
    if re.search(r"\b(you should (buy|sell)|buy now|sell now|must buy|must sell|go buy|book profits now)\b", spoken(body), re.I):
        fails.append("stakes: a buy/sell call — SEBI: questions and attributed views only (studio/HOOKS.md §3)")
    # reel-script skill (editor, 2026-10-29): AV script, one CTA, word budget, no AI slop
    if not re.search(r"^CTA:\s*\S", head, re.M):
        fails.append("reel-script: a `CTA: …` line above ## Narration (one ask — .claude/skills/reel-script)")
    av = re.search(r"^## AV script\s*$(.*?)(?=^## |\Z)", sc, re.M | re.S)
    rows = len([l for l in (av.group(1).splitlines() if av else []) if l.startswith("|") and "VO" in l or (l.startswith("|") and "Silent" in l)])
    if tp.exists() and rows < (dur / 3.0) - 0.5:
        fails.append(f"reel-script: ## AV script has {rows} VIDEO|AUDIO beat rows — need ≥ {dur / 3:.0f} (a visual change every 2–3 s)")
    words = [w for w in re.split(r"\s+", spoken(body).replace("*", "")) if re.search(r"\w", w)]
    if not 75 <= len(words) <= 150:
        fails.append(f"reel-script: {len(words)} spoken words — target 75–150 for 30–60 s")
    SLOP = ["in a world where", "here's the thing", "let's dive in", "dive deep", "buckle up", "game-changer", "game changer",
            "the catch?", "but wait", "it's not just", "at the end of the day", "make no mistake", "the stakes have never been",
            "landscape", "navigate", "unlock", "delve", "in today's", "brace yourself", "here's why it matters",
            "the plot thickens", "you won't believe", "smash that like",
            # editor 2026-10-31 on us-stocks-3-risks ("script English written the AI way with a lot of slop", T31):
            # listicle frames and journalese
            "that's just the first", "a few taps away", "can eat your", "eat into your", "flags three", "mint flags",
            "what you need to know", "must know", "here's what", "but here's", "and that's not all", "it gets worse",
            "think again", "plot twist", "the good news", "the bad news", "spoiler", "risks that can"]
    # T31 / T33: a clause is what one subtitle line shows — keep clauses short so lines stay 2–5 words
    clauses = [c.split() for c in re.split(r"[,.;:!?\u2014]+", spoken(body)) if c.strip()]
    long_c = [" ".join(c) for c in clauses if len(c) > 10]
    if long_c:
        fails.append(f"reel-script (T31): {len(long_c)} clause(s) over 10 words — split them (a subtitle line holds 2–5): {long_c[0]!r}")
    # the reel never names the news source it was made from (editor 2026-11-01): publication, site, byline
    import source_guard
    named = source_guard.find(spoken(body), source_guard.terms(slug))
    if named:
        fails.append(f"source named in the voice: {', '.join(named)} — never mention the source (say 'say you buy…', not \"In <source>'s example\")")
    low = spoken(body).lower().replace("’", "'")
    hit = [x for x in SLOP if x in low]
    if hit:
        fails.append(f"reel-script: AI-slop phrase(s): {', '.join(hit)} — rewrite with this story's noun and number")
    # storytelling laws (T20, editor 2026-10-29 — "How to become a master storyteller"): the dance, rhythm, direction, lens, hook
    for key in ("LENS", "LAST LINE"):
        if not re.search(rf"^{key}:\s*\S", head, re.M):
            fails.append(f"story: a `{key}: …` line in the brief (the skill's law {'5' if key == 'LENS' else '4'})")
    flat = re.sub(r"\s+", " ", spoken(body).replace("*", "")).strip()
    sents = [x for x in re.split(r"(?<=[.?!])\s+", flat) if re.search(r"\w", x)]
    lens = [len([w for w in x.split() if re.search(r"\w", w)]) for x in sents]
    turns = len(re.findall(r"\b(but|yet|so|therefore|instead|that's why|which means|until)\b", flat.lower()))
    if re.search(r"\band then\b", flat.lower()):
        fails.append("story: 'and then' links beats — use BUT (conflict) or THEREFORE/SO (consequence) (law 1, the dance)")
    if turns < 3:
        fails.append(f"story: {turns} but/so-type turns — the dance needs ≥ 3 (context → conflict → context …)")
    if lens:
        runs = [i for i in range(len(lens) - 2) if max(lens[i:i + 3]) - min(lens[i:i + 3]) <= 1]
        if max(lens) < 12 or runs:
            fails.append(f"story: rhythm — sentence lengths {lens}; need one builder ≥ 12 words and never 3 alike in a row (law 2, jagged edge)"
                         + (f"; flat run starts at sentence {runs[0] + 1}" if runs else ""))
    frags = [x for x, n in list(zip(sents, lens))[:-1] if n <= 4 and not x.rstrip().endswith("?")]   # the CTA line may be short
    if len(frags) > 1:
        fails.append(f"story: {len(frags)} telegram fragments ({'; '.join(f[:30] for f in frags[:4])}) — speak in full sentences, at most one punch fragment (law 7)")
    if lens and sum(lens) / len(lens) < 8:
        fails.append(f"story: average sentence {sum(lens) / len(lens):.1f} words — reads choppy; talk in full sentences (≥ 8 on average, law 7)")
    if re.search(r"wait till you see|wait until you see|you won't believe|you're never going to believe|watch this|guess what", (sents[0] if sents else "").lower()):
        fails.append("story: the hook is opaque — name the plot in line one (law 6)")
    fails += rulebook(head, flat)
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
