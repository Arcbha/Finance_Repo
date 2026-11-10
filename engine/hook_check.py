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
     anything else ("Wait,", "Look,", "TRACK X 0542 Y 0699", "tracking the") is filler and fails;
  4. opener.moves {leader, impact, ground, exit, type}: no reference signature motif (studio/hook-motifs.json) and no
     slot identical to the last two reels' (E-027). Missing moves = a warning.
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
    # hook move set (editor 2026-11-10: "it's a repeat of the first animation style of neon dot moving"; E-027): the opener
    # declares its moves — leader / impact / ground / exit / type — and none may repeat the last two reels' or a hook
    # reference's signature motif (studio/hook-motifs.json). References teach grammar and timing, never motifs (AGENTS.md).
    warn = []
    moves = op.get("moves") or {}
    if not moves or not {"leader", "impact", "ground", "exit"} <= set(moves):
        fails.append("opener.moves must declare leader, impact, ground and exit (+ type) — the repeat check needs them (E-027)")
    else:
        mtext = {k: norm(str(v)) for k, v in moves.items()}
        motifs = json.loads((ROOT / "studio/hook-motifs.json").read_text()) if (ROOT / "studio/hook-motifs.json").exists() else {}
        hits = [f"{k}: '{m}' ({ref})" for ref, ms in motifs.items() if not ref.startswith("_") for m in ms for k, v in mtext.items() if norm(m) in v]
        if hits:
            fails.append("borrowed reference motif in the hook — " + "; ".join(hits[:4]))
        others = []
        for q in sorted(ROOT.glob("studio/reels/*/shotlist.json"), key=lambda q: q.stat().st_mtime, reverse=True):
            if q.parent.name == slug:
                continue
            om = (json.loads(q.read_text()).get("opener") or {}).get("moves")
            if om:
                others.append((q.parent.name, {k: norm(str(v)) for k, v in om.items()}))
            if len(others) == 2:
                break
        same = [f"{k} = {name}'s" for name, om in others for k, v in mtext.items() if v and om.get(k) == v]
        if same:
            fails.append("hook move repeats a recent reel — " + ", ".join(same))
        # families: renaming a move (comet → pulse) doesn't make it new. Compare by family against EVERY registered hook
        # (studio/hook-registry.json, incl. rejected ones) in the same slot, and the leader/impact/ground slots against the
        # families of every hook reference's motifs.
        fam = {k: v for k, v in motifs.get("_families", {}).items() if not k.startswith("_")}
        fam_of = lambda txt: {f for f, words in fam.items() for w in words if norm(w) in txt}
        reg_p = ROOT / "studio/hook-registry.json"
        reg = json.loads(reg_p.read_text()) if reg_p.exists() else {"hooks": []}
        prior = [(h["slug"], {k: norm(str(v)) for k, v in (h.get("moves") or {}).items()}) for h in reg["hooks"] if not h["slug"].startswith(slug + "__") and h["slug"] != slug]
        prior += [(name, om) for name, om in others if name not in {p[0] for p in prior}]
        clash = []
        for slot in ("leader", "impact", "ground", "exit"):
            mine = fam_of(mtext.get(slot, ""))
            for name, om in prior:
                both = mine & fam_of(om.get(slot, ""))
                if both:
                    clash.append(f"{slot} '{sorted(both)[0]}' family = {name}")
        ref_fams = {f for ref, ms in motifs.items() if not ref.startswith("_") for m in ms for f in fam_of(norm(m))}
        clash += [f"{slot} '{f}' family = a hook reference's motif" for slot in ("leader", "impact", "ground") for f in fam_of(mtext.get(slot, "")) & ref_fams]
        if clash:
            fails.append("hook move family already used — " + "; ".join(sorted(set(clash))[:5]))
    # design language (studio/design-languages.json): declared, known, not a sibling's, not inside its cooldown
    dl_p = ROOT / "studio/design-languages.json"
    if dl_p.exists():
        langs = json.loads(dl_p.read_text())["languages"]
        lang = op.get("design_language")
        if not lang:
            fails.append("opener.design_language missing — pick one from studio/design-languages.json")
        elif lang not in langs:
            fails.append(f"opener.design_language '{lang}' is not in studio/design-languages.json (add it there first)")
        else:
            base = re.sub(r"-[a-z]$", "", slug)
            sibs = [q for q in (ROOT / "studio/reels").glob(base + "-*/shotlist.json") if q.parent.name != slug and re.fullmatch(re.escape(base) + r"-[a-z]", q.parent.name)]
            for q in sibs:
                if ((json.loads(q.read_text()).get("opener") or {}).get("design_language")) == lang:
                    fails.append(f"design language '{lang}' = sibling version {q.parent.name} — versions must be different languages")
            reg_p = ROOT / "studio/hook-registry.json"
            hooks = (json.loads(reg_p.read_text()) if reg_p.exists() else {"hooks": []})["hooks"]
            recent = [h for h in hooks if not h["slug"].startswith(base)][-3:]
            used = {n for n, d in langs.items() for u in d.get("used_by", []) if not u.startswith(base)}
            if lang in used and any(h["slug"] in langs[lang].get("used_by", []) for h in recent) and not op.get("language_by_editor"):
                fails.append(f"design language '{lang}' was used by one of the last 3 hooks (cooldown) — choose another, or set opener.language_by_editor if the editor asked for it")
    res = {"pass": not fails, "fails": fails, "warnings": warn, "company_on_screen_s": seen_company, "declared": texts, "window_s": end}
    (reel / "audit").mkdir(exist_ok=True)
    (reel / "audit/hook.json").write_text(json.dumps(res, indent=1, ensure_ascii=False) + "\n")
    return res


def line(res):
    if res.get("note"):
        return res["note"]
    w = (" · ⚠ " + " · ".join(res.get("warnings") or [])) if res.get("warnings") else ""
    return ("✓ hook text: company on screen at " + f"{res['company_on_screen_s']}s, every word declared with a purpose" + w) if res["pass"] \
        else "✗ hook text: " + " · ".join(res["fails"]) + w


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    r = check(sys.argv[1])
    print(line(r))
    sys.exit(0 if r["pass"] else 1)
