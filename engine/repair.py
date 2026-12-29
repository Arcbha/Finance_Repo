#!/usr/bin/env python3
"""engine/repair.py <slug> — the engine owns repairs (editor 2026-12-18, Phase 1).

Why: premarket-2026-12-18's two fix stages were DeepSeek workers in a shell loop (render → audit → write a throwaway script → edit):
585 calls, $0.35 of a $0.20 post. The engine already knows how to fix most of it. Order, every time:
  1. engine/autofix.py — mechanical gates, no AI (contrast inks from the approved palette, recomposition, the follow footer).
  2. copy gates on engine-composed slides (studio/audit-classes.json repair "copy") — ONE tool-free DeepSeek call per slide: it
     gets that slide's words and the failing lines and returns JSON {"set": {field: text}}. The engine checks the answer (only word
     fields, every figure unchanged, no new number, no source named), applies it, recomposes the slide and audits once.
     At most 2 attempts per slide; a failure that reads the same after an attempt is not tried again (no progress).
  3. what is left goes in the hand-on ($RUNNER_TEMP/repair-<slug>.json): mandatory vs optional, and which need the planner
     (art, cover, review agents). A worker fix stage (engine/flash_agent.py --stage fix…) runs only after this, capped at 40 calls.
The relay tracks every copy call. Paid work is refused at thresholds only when enforcement is enabled.
Exit 0 nothing mandatory left · 3 mandatory gate(s) still failing (the planner blocks the job with them) · 1 error, or the audit
crashed / wrote no fresh audit.txt (a repair is accepted only on a finished audit; a copy repair whose audit fails is rolled back).

  python3 engine/repair.py <slug> [--no-ai] [--attempts 2]
"""
import argparse
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))
import autofix  # noqa: E402
import compose  # noqa: E402

CLASSES = json.loads((ROOT / "studio/audit-classes.json").read_text())
TEXT_FIELDS = ("title", "sub", "dek", "heading", "line", "kicker", "para", "head", "text", "followLine")
LIST_FIELDS = ("items", "bullets", "copy")
NUM = re.compile(r"\d[\d,]*(?:\.\d+)?")
# a figure with its sign and unit (2026-12-18 review: "Profit fell -5%" → "Profit rose +5%" passed a digits-only check)
FIG = re.compile(r"([+\-−–]?)\s?([₹$]?)\s?(\d[\d,]*(?:\.\d+)?)\s?(%|bps|cr\b|crore|lakh|bn\b|billion|mn\b|million|x\b|pts|points|"
                 r"trillion|tn\b)?", re.I)
UP = re.compile(r"\b(rose|rise|rises|rising|up|gain|gains|gained|higher|jump|jumped|jumps|surge|surged|surges|climb|climbed|"
                r"rally|rallied|increase|increased|grew|grow|growth|advance|advanced|beat|beats|record high|soar|soared|boost|lifted|lift)\b", re.I)
DOWN = re.compile(r"\b(fell|fall|falls|falling|down|drop|dropped|drops|lower|decline|declined|slump|slumped|slid|slide|lose|lost|"
                  r"loss|losses|cut|shrank|shrink|miss|missed|weak|weaker|plunge|plunged|sank|sink|tumble|tumbled|cooled|warning)\b", re.I)
NEG = re.compile(r"\b(not|no|never|none|without)\b|n't", re.I)
FREE = re.compile(r"(?i)\b([a-z]+)-free\b")
SYSTEM = """You fix the words of ONE slide of an Instagram carousel for Indian retail investors (The Rupee Magazine).
Return ONLY a JSON object, no prose: {"set": {"<field>": <new value>}, "why": "<one line>"}.
Change only the fields needed to clear the listed failures; leave everything else out of "set".
Rules: keep every figure exactly as written (no new number, no rounding, no new date); keep company names in full; never name or
hint at a news outlet; plain full sentences a 12-year-old could repeat; the headline says what happened; a dek is 1-2 sentences,
at most 26 words and 16 words a sentence; a heading, title or line is at most 12 words; sentence case, no emoji, no exclamation.
Editable fields: title, sub, dek, heading, line, kicker, para, head, text (strings) · items, bullets (lists of strings) ·
rows (list of {"name": ...}: only the row names may change, in the same order; values and changes are fixed)."""


def gate_name(line):
    return line[1:].split(" · ")[0].strip()


def kind(gate):
    for name, k in CLASSES["repair"].items():
        if gate.startswith(name):
            return k
    return "agent"


def mandatory(gate):
    return any(gate.startswith(m) for m in CLASSES["mandatory"])


def slides_for(gate, line, N):
    seen = line.split(" · want ")[0]
    if gate.startswith("Words per slide"):
        seen = seen.split("words/limit per slide")[0]
        nums = {int(x) for x in re.findall(r"(?:^|[ ,·])(\d{1,2}):", seen)}
    else:
        nums = set(autofix.slides_in(line))
    return sorted(n for n in nums if 1 <= n <= N)


def public(s):
    out = {k: s[k] for k in TEXT_FIELDS + LIST_FIELDS if s.get(k)}
    if s.get("rows"):
        out["rows"] = [{k: r.get(k) for k in ("name", "value", "change") if k in r} for r in s["rows"]]
    for k in ("fact", "slot", "kind", "block"):
        if s.get(k):
            out[k] = s[k]
    return out


def numbers(x):
    return set(n.replace(",", "") for n in NUM.findall(json.dumps(x, ensure_ascii=False)))


# India's financial year runs April to March: "Q3 FY27" is October to December. "H2" is October to March
SPAN = {"Q1": ("apr", "jun"), "Q2": ("jul", "sep"), "Q3": ("oct", "dec"), "Q4": ("jan", "mar"), "H1": ("apr", "sep"), "H2": ("oct", "mar")}
PERIOD = re.compile(r"\b(?P<part>Q[1-4]|H[12])[ -]?FY ?(?:20)?\d\d\b")


def lost_figures(old, new):
    """the figures of the old words the new ones no longer print. A period code told in its own months ("Q3 FY27" → "October to December")
    is the same period in plain words, not a lost figure; other months leave it lost (E-309)"""
    said = json.dumps(new, ensure_ascii=False)
    months = [tuple(x[:3].lower() for x in m) for m in re.findall(r"\b((?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*)(?: ?[–-] ?| to | and )([A-Z][a-z]{2,})\b", said)]
    plain = PERIOD.sub(lambda m: "" if SPAN[m["part"]] in months else m[0], json.dumps(old, ensure_ascii=False))
    return numbers(plain) - numbers(new)


def figures(text):
    """{(sign, currency, number, unit)} — a figure keeps its sign, currency and unit"""
    out = set()
    for sign, cur, num, unit in FIG.findall(text):
        sign = {"−": "-", "–": "-"}.get(sign, sign)
        out.add((sign, cur, num.replace(",", ""), (unit or "").lower()))
    return out


def meaning_problem(s, clean, sources):
    """a rewrite may change words, never what the figures say (engine/fig_meaning.py): no figure with a new sign, unit,
    currency or direction, judged in the figure's own clause against what the slide and its fact said; no new negation"""
    import fig_meaning
    refs = [json.dumps(public(s), ensure_ascii=False)] + [x if isinstance(x, str) else json.dumps(x, ensure_ascii=False)
                                                         for x in (sources if isinstance(sources, list) else [sources])]
    refs = [re.sub(r'\\n|[{}\[\]"]', lambda m: "\n" if m.group(0) == "\\n" else " ", r) for r in refs]
    for field, value in clean.items():
        new = value if isinstance(value, str) else "\n".join(
            " ".join(str(x) for x in (i.values() if isinstance(i, dict) else [i])) for i in value)
        import claims
        why = fig_meaning.compare(new, refs) or claims.not_close(new, refs) or claims.quarter(new, refs) or claims.span(new, refs[1:]) or claims.owner(new, refs, refs, str(s.get("heading") or ""))
        if why:
            return f"field {field}: {why[0]}"
        old = s.get(field, "")
        old = old if isinstance(old, str) else json.dumps(old, ensure_ascii=False)
        with_fig = " ".join(x for x in fig_meaning.clauses(new) if NUM.search(x))
        old_fig = " ".join(x for x in fig_meaning.clauses(old) if NUM.search(x))
        for x in FREE.findall(" ".join([old_fig, *refs])):      # "a cash-free, debt-free basis" → "without its cash or debt": the same thing said plainly
            with_fig = re.sub(rf"(?i)\bwithout\b(?=(?:\W+\w+){{0,3}}?\W+{re.escape(x)}\b)", "free of", with_fig)
        if with_fig and len(NEG.findall(with_fig)) > len(NEG.findall(old_fig)):
            return f"field {field} adds a negation next to a figure"
    return ""


LOCKED_GATES = {"Say what happened": {"heading"}, "Words per slide": {"dek"}}      # gates that mean a field without naming it


def about(line, n):
    """the part of a failing line that speaks of slide n (a gate lists several slides on one line)"""
    gate, dot, said = line.split(" · want ")[0].partition(" · ")
    parts = re.split(r"(?=\bslides? \d)|\s\|\s", said)
    mine = [p for p in parts if re.match(rf"slides? (?:\d+, ?)*{n}\b", p)]
    return gate + dot + (" ".join(mine) if mine else said)


def flat(text):
    return " ".join(re.findall(r"\w+", str(text or "").lower()))


def pieces(quote):
    """a reviewer joins a slide's lines with " / " or "…": each part of three words or more, as flat text"""
    return [q for q in (flat(x) for x in re.split(r" / |…|\.\.\.|(?<=[.!?]) ", str(quote or ""))) if len(q.split()) >= 3]


def unlocked(s, lines):
    """locked fields (Sol's headline and dek) a failing check names, by field name or by quoting their words. Until 2026-12-23 every
    answer that touched one was refused, also when the headline itself was the defect: one wasted call, then a worker loop"""
    out = set()
    for field in s.get("lockedCopy") or {}:
        names = {"heading": r"\b(heading|headline|title)\b", "dek": r"\b(dek|sub-?heading|sub-?headline)\b"}.get(field, rf"\b{field}\b")
        for line in lines:
            gate, _, said = line.partition(" · ")
            quotes = [p for q in re.findall(r"[‘“\"]([^”\"]{8,}?)[”\"]|'([^']{8,}?)'", line) for p in pieces(q[0] or q[1])]
            if field in LOCKED_GATES.get(gate.strip(), ()) or re.search(names, said or gate, re.I) or \
                    any(q in flat(s.get(field)) or flat(s.get(field)) in q for q in quotes if flat(s.get(field))):
                out.add(field)
    return out


NEEDS_FIGURE = r"nearly|almost|around|approximately|roughly|over|under|about|up to|at least|more than|less than"
JOINS = r"of|in|on|at|by|to|from|per|for|and|with|as|than"
FIGURE = r"(?:₹|\$|rs\.? ?)?\d[\d.,]*%?(?: ?(?:lakh|crore|million|billion|trillion|percentage points?|per cent|percent))*"


def figure_cut_out(text, sources):
    """the place where a sentence of the fact had a figure and this one has a hole: told to print the slide's figures nowhere, the writer
    answered "Nearly small investors together held of Vedanta Aluminium Metal." (midday-2026-12-19-v2, E-349). A figure left out of a
    sentence that still stands ("the shares fell on Friday") is no hole"""
    low = " ".join(str(text).lower().split())
    for src in sources:
        for m in re.finditer(rf"\b(?=([a-z]+(?: to| least| than)?) {FIGURE} ([a-z]+))", " ".join(str(src).lower().split())):
            a, b = m[1], m[2]
            words = a.split()[-1:] if not re.fullmatch(NEEDS_FIGURE, a) else [a]
            if b in ("lakh", "crore") or not re.search(rf"\b{re.escape(words[0])} {re.escape(b)}\b", low):
                continue
            if re.fullmatch(r"nearly|almost|approximately|roughly", words[0]) or re.fullmatch(rf"{JOINS}|{NEEDS_FIGURE}", words[0]) and re.fullmatch(JOINS, b) \
                    or b == "of" and re.fullmatch(r"held|holds?|owns?|owned|bought|buys?|sold|sells?|raised|acquired", words[0]):
                return f"{words[0]} … {b}"
    return ""


def check_patch(s, patch, sources, unlock=(), drop=(), shorter=False):
    """(clean patch, problem) — only word fields, figures locked. unlock: locked fields a failing check names (unlocked());
    their words may change, their figures may not go, except the ones a finding asks to remove (drop). shorter: a paragraph may lose a line (its caller checks the figures)"""
    if not isinstance(patch, dict) or not patch:
        return None, "empty answer"
    clean = {}
    for k, v in patch.items():
        if k in (s.get("lockedCopy") or {}) and v != s.get(k):
            if k not in unlock:
                return None, f"field {k!r} is locked"
            if lost_figures(s.get(k), v) - set(drop):
                return None, f"field {k!r} lost a figure"
        if k == "copy" and (not isinstance(v, list) or not v or not (len(v) == len(s.get(k) or []) or shorter and len(v) < len(s.get(k) or []))
                            or not all(isinstance(line, str) and line.strip() for line in v)):
            return None, "paragraph repair must preserve nonempty lines"
        if k in TEXT_FIELDS and isinstance(v, str) and v.strip():
            clean[k] = v.strip()
        elif k in LIST_FIELDS and isinstance(v, list) and all(isinstance(i, (str, dict)) for i in v):
            clean[k] = v
        elif k == "rows" and isinstance(v, list) and len(v) == len(s.get("rows") or []):
            rows = []
            for old, new in zip(s["rows"], v):
                name = new.get("name") if isinstance(new, dict) else None
                if not isinstance(name, str) or not name.strip():
                    return None, "a row lost its name"
                rows.append({**old, "name": name.strip()})
                # a value with a figure is the fact's; one in words only may be said more clearly. "Shares in index" stood through six looks
                # because the clearer "Stock joining FTSE indices" was dropped here without a word (midday-2026-12-19-v2, E-346)
                was, said = old.get("value"), new.get("value")
                # with a figure it may be said more fully, never with one figure less: "5 kVA to the top rating" stood through four looks because
                # the review's "5 kVA to 3,750 kVA" was dropped here (midday-2026-12-26-v6, E-555). Its figures must stand on the slide or in its fact
                if all(isinstance(x, str) and x.strip() for x in (was, said)) and (not re.search(r"\d", was + said) or re.search(r"\d", said) and
                                                                                  re.search(r"[A-Za-z]{3}", was) and not lost_figures(was, said)
                                                                                  and not numbers(said) - numbers(public(s)) - numbers(sources)):
                    rows[-1]["value"] = said.strip()
                # the words under a figure too: "above reported FY26" stood beside a dek the review wrote for "EBITDA margin, FY26" (E-433)
                was, said = old.get("change"), new.get("change")
                if all(isinstance(x, str) and x.strip() for x in (was, said)) and not lost_figures(was, said):
                    rows[-1]["change"] = said.strip()
                # a label without a figure beside one row alone ("Cummins · Power source") goes when the new row has none (E-555)
                elif isinstance(was, str) and not said and not re.search(r"\d", was) and sum(bool(r.get("change")) for r in s["rows"] if isinstance(r, dict)) == 1:
                    rows[-1].pop("change")
            clean[k] = rows
        else:
            return None, f"field {k!r} may not change"
    new_nums = numbers(clean) - numbers(public(s)) - numbers(sources)
    if new_nums:
        return None, f"new figure(s) {sorted(new_nums)[:4]} not in the slide or its fact"
    hole = next((h for v in clean.values() for x in (v if isinstance(v, list) else [v]) if isinstance(x, str)
                 and (h := figure_cut_out(x, sources))), "")
    if hole:
        return None, f"the sentence has a hole where a figure was (“{hole}”): write a whole sentence that needs no figure"
    meaning = meaning_problem(s, clean, sources)
    if meaning:
        return None, meaning
    if re.search(r"\b(Economic Times|ET Markets|Mint|Livemint|Moneycontrol|Reuters|Bloomberg)\b", json.dumps(clean)):
        return None, "names a news source"
    return clean, ""


def apply(s, patch):
    s.update(patch)
    for k in s.get("lockedCopy") or {}:
        if k in patch:
            s["lockedCopy"][k] = patch[k]


def ask(slide_json, lines):
    """one tool-free DeepSeek call through the relay (the post budget holds there)"""
    import flash_agent
    msg = ("Failing checks for this slide:\n- " + "\n- ".join(lines) + "\n\nThe slide (JSON):\n"
           + json.dumps(slide_json, ensure_ascii=False, indent=1) + "\n\nReturn the JSON object now.")
    r = flash_agent.call([{"role": "user", "content": msg}], SYSTEM, max_tokens=1500, draft_only=True, think=False)
    text = "".join(b.get("text", "") for b in r.get("content") or [] if b.get("type") == "text")
    u = r.get("usage") or {}
    used = {"input": int(u.get("input_tokens") or 0), "output": int(u.get("output_tokens") or 0),
            "cache_read": int(u.get("cache_read_input_tokens") or 0)}
    m = re.search(r"\{.*\}", text, re.S)
    try:
        return (json.loads(m.group(0)) if m else {}), used
    except ValueError:
        return {}, used


class AuditFailed(Exception):
    """carousel.py crashed or wrote no new audit.txt: its verdict cannot be trusted (2026-12-18 review)"""


def audit(slug):
    """one render + audit; raises AuditFailed unless it finished and wrote a fresh audit.txt"""
    f = ROOT / "studio/carousels" / slug / "audit.txt"
    before = f.stat().st_mtime if f.exists() else 0
    r = subprocess.run([sys.executable, str(ROOT / "engine/carousel.py"), slug, "--no-preview"], cwd=ROOT, capture_output=True,
                       text=True)
    err = (r.stderr or "") + (r.stdout or "")
    if "Traceback (most recent call last)" in err or not f.exists() or f.stat().st_mtime <= before:
        tail = [l for l in err.strip().splitlines() if l.strip()][-1:] or [f"exit {r.returncode}"]
        raise AuditFailed(f"the audit did not finish ({tail[0][:200]})")


def log_row(slug, calls, used, status, notes):
    import edition_budget
    row = {"stage": "repair", "role": "engine", "status": status, "turns": calls, "tools": 0, **used,
           "est_usd": round(edition_budget.cost(used), 4), "pack_chars": 0, "repeats": [], "last_calls": notes[-6:],
           "blocked": False, "at": time.strftime("%Y-%m-%dT%H:%M:%S")}
    log = Path(os.environ.get("RM_FLASH_LOG") or Path(os.environ.get("RUNNER_TEMP", "/tmp")) / "flash-stages.jsonl")
    try:
        with log.open("a") as f:
            f.write(json.dumps(row) + "\n")
    except OSError:
        pass


def check_repair(before, after):
    """Only keep a copy edit that removes a failure without adding another."""
    if not set(after) < set(before):
        raise AuditFailed("no net progress or new failures: " + ", ".join(sorted(set(after) - set(before))))


def compose_and_check(slug, changed, d, before):
    import art_direction
    art_direction.pages_now(slug, set(changed))
    cmd = [sys.executable, str(ROOT / "engine/compose.py"), slug, "--slides", ",".join(map(str, changed))]
    if subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True).returncode:
        raise AuditFailed("composition failed")
    audit(slug)
    lines = (d / "audit.txt").read_text().splitlines()
    after = autofix.failing(d)
    header = lines[0].strip() if lines else ""
    n = len(after) + sum(ln.startswith("◌ ") for ln in lines)         # a pending review counts in the verdict, it is no ✗ to repair
    if header.partition(" · ")[0] != ("FAIL — %d gate(s)" % n if n else "PASS"):
        raise AuditFailed("incomplete or inconsistent audit")
    if before is not None:
        check_repair(before, after)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("slug")
    ap.add_argument("--no-ai", action="store_true", help="mechanical repairs only")
    ap.add_argument("--attempts", type=int, default=2)
    a = ap.parse_args()
    d = ROOT / "studio/carousels" / a.slug
    cj = d / "carousel.json"
    if not cj.is_file():
        sys.exit(f"no {cj}")
    try:
        if not (d / "audit.txt").is_file():
            audit(a.slug)
    except AuditFailed as exc:
        print(f"AUDIT FAILED: {exc} — nothing repaired")
        sys.exit(1)

    # 1 · mechanical (no AI)
    r = subprocess.run([sys.executable, str(ROOT / "engine/autofix.py"), a.slug], cwd=ROOT, capture_output=True, text=True)
    notes = [l for l in r.stdout.splitlines() if l.strip()][:12]

    # 2 · copy, one tool-free call per slide, at most --attempts, stop on no progress
    used = {"input": 0, "output": 0, "cache_read": 0}
    calls, tries, budget_note, audit_failed = 0, {}, "", ""
    if r.returncode != 0:
        audit_failed = ([l for l in r.stdout.splitlines() if l.startswith("AUDIT FAILED")]
                                        or ["autofix did not finish: " + ((r.stderr or "").strip().splitlines() or ["?"])[-1][:200]])[0]
    last = {}
    for attempt in range(min(2, a.attempts)):
        bad = autofix.failing(d)
        spec = json.loads(cj.read_text())
        S, N = spec["slides"], len(spec["slides"])
        per_slide = {}
        for gate, line in bad.items():
            if kind(gate) != "copy":
                continue
            for n in slides_for(gate, line, N):
                if compose.composable(S[n - 1], n, N) and not ((d / "build" / f"custom-{n}.html").exists() and not (S[n - 1].get("drawn") or S[n - 1].get("pictureOrder"))):
                    per_slide.setdefault(n, []).append(line[2:])
        todo = {n: ls for n, ls in per_slide.items() if last.get(n) != ls and tries.get(n, 0) < a.attempts}
        if not todo or a.no_ai or budget_note or audit_failed:
            break
        changed = []
        for n, lines in sorted(todo.items()):
            if calls >= 5:
                break
            calls += 1
            tries[n] = tries.get(n, 0) + 1
            last[n] = lines
            s = S[n - 1]
            try:
                answer, u = ask(public(s), lines)
            except Exception as exc:          # noqa: BLE001 — the budget refusal, a relay error: the engine goes on without AI
                if "budget" in str(exc).lower() or type(exc).__name__ == "BudgetStop":
                    budget_note = str(exc)
                    break
                notes.append(f"slide {n}: DeepSeek did not answer ({type(exc).__name__})")
                continue
            for k in used:
                used[k] += u[k]
            patch, problem = check_patch(s, answer.get("set") if isinstance(answer, dict) else None, s.get("fact", ""),
                                         unlocked(s, [about(x, n) for x in lines]))
            if problem:
                notes.append(f"slide {n}: answer rejected — {problem}")
                continue
            apply(s, patch)
            changed.append(n)
            notes.append(f"slide {n}: {', '.join(patch)} rewritten — {str(answer.get('why', ''))[:90]}")
        if not changed:
            break
        backup = cj.read_text()
        cj.write_text(json.dumps(spec, indent=1, ensure_ascii=False) + "\n")
        try:
            compose_and_check(a.slug, changed, d, bad)
        except AuditFailed as exc:
            cj.write_text(backup)
            try:
                compose_and_check(a.slug, changed, d, None)
            except AuditFailed as restore:
                audit_failed = f"Restored source but failed to rebuild it: {restore}"
            notes.append(f"ROLLED BACK copy repair of slide(s) {','.join(map(str, changed))}: {exc}")
            break

    # 3 · the hand-on: what is left, mandatory first
    left = autofix.failing(d)
    rows = [{"gate": g, "mandatory": mandatory(g), "repair": kind(g), "line": l[2:][:300]} for g, l in left.items()]
    rows.sort(key=lambda r: (not r["mandatory"], r["repair"]))
    hand = {"slug": a.slug, "at": time.strftime("%Y-%m-%dT%H:%M:%S"), "left": rows, "ai_calls": calls, "budget": budget_note,
            "audit_failed": audit_failed, "notes": notes}
    out = Path(os.environ.get("RUNNER_TEMP", "/tmp")) / f"repair-{a.slug}.json"
    out.write_text(json.dumps(hand, indent=1, ensure_ascii=False) + "\n")
    log_row(a.slug, calls, used, "failed" if audit_failed else "budget" if budget_note else "done", notes)
    print("\n".join(notes) or "nothing repaired")
    if budget_note:
        print(f"BUDGET: {budget_note}")
    if audit_failed:
        print(f"AUDIT FAILED: {audit_failed} — the gate list below is from the last good audit; fix the audit before trusting it")
        sys.exit(1)
    must = [r for r in rows if r["mandatory"]]
    print(f"repair: {calls} DeepSeek call(s) · {len(rows)} gate(s) left · {len(must)} mandatory"
          + (": " + "; ".join(r["gate"] for r in must) if must else ""))
    for r in rows:
        print(f"  {'MANDATORY' if r['mandatory'] else 'optional '} · {r['repair']:10} · {r['line'][:160]}")
    sys.exit(3 if must else 0)


if __name__ == "__main__":
    main()
