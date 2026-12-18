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
Every DeepSeek call goes through the relay, so the post budget (engine/post_budget.py) holds: past the ceiling the copy step is
skipped and the hand-on says so; optional gates are skipped past the essential mark.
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
LIST_FIELDS = ("items", "bullets")
NUM = re.compile(r"\d[\d,]*(?:\.\d+)?")
# a figure with its sign and unit (2026-12-18 review: "Profit fell -5%" → "Profit rose +5%" passed a digits-only check)
FIG = re.compile(r"([+\-−–]?)\s?([₹$]?)\s?(\d[\d,]*(?:\.\d+)?)\s?(%|bps|cr\b|crore|lakh|bn\b|billion|mn\b|million|x\b|pts|points|"
                 r"trillion|tn\b)?", re.I)
UP = re.compile(r"\b(rose|rise|rises|rising|up|gain|gains|gained|higher|jump|jumped|jumps|surge|surged|surges|climb|climbed|"
                r"rally|rallied|increase|increased|grew|grow|growth|advance|advanced|beat|beats|record high|soar|soared|boost|lifted|lift)\b", re.I)
DOWN = re.compile(r"\b(fell|fall|falls|falling|down|drop|dropped|drops|lower|decline|declined|slump|slumped|slid|slide|lose|lost|"
                  r"loss|losses|cut|shrank|shrink|miss|missed|weak|weaker|plunge|plunged|sank|sink|tumble|tumbled|cooled|warning)\b", re.I)
NEG = re.compile(r"\b(not|no|never|none|without)\b|n't", re.I)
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


def figures(text):
    """{(sign, currency, number, unit)} — a figure keeps its sign, currency and unit"""
    out = set()
    for sign, cur, num, unit in FIG.findall(text):
        sign = {"−": "-", "–": "-"}.get(sign, sign)
        out.add((sign, cur, num.replace(",", ""), (unit or "").lower()))
    return out


def meaning_problem(s, clean, sources):
    """a rewrite may change words, never what the figures say: no figure with a new sign or unit, no new direction (up/down)
    the slide and its fact never stated, no new negation"""
    old_text = json.dumps(public(s), ensure_ascii=False) + " " + json.dumps(sources, ensure_ascii=False)
    old_figs = figures(old_text)
    for field, value in clean.items():
        old_field = json.dumps(s.get(field, ""), ensure_ascii=False)
        new = json.dumps(value, ensure_ascii=False)
        for sign, cur, num, unit in figures(new):
            same = [f for f in old_figs if f[2] == num]
            if not same:
                continue
            if sign and not any(f[0] == sign for f in same):
                return f"figure {sign}{num}{unit} changes its sign"
            if unit and not any(f[3] == unit for f in same):
                return f"figure {num}{unit} changes its unit"
            if cur and not any(f[1] == cur for f in same):
                return f"figure {cur}{num} changes its currency"
        # direction and negation are judged where a figure is: a sentence that carries a number (words around a story,
        # "cooled the chip rally", stay free)
        with_fig = " ".join(x for x in re.split(r"(?<=[.!?;])\s+|\\n", new) if NUM.search(x))
        old_fig = " ".join(x for x in re.split(r"(?<=[.!?;])\s+|\\n", old_field) if NUM.search(x))
        if not with_fig:
            continue
        signs = {f[0] for f in old_figs}          # a signed figure states its direction: "+3.86%" lets "rose" stand
        for word, rx, sign in (("up", UP, {"+"}), ("down", DOWN, {"-", "−", "–"})):
            if rx.search(with_fig) and not rx.search(old_text) and not signs & sign:
                return f"field {field} says the figure went {word}; the slide and its fact never did"
        if len(NEG.findall(with_fig)) > len(NEG.findall(old_fig)):
            return f"field {field} adds a negation next to a figure"
        if (UP.search(with_fig) and DOWN.search(old_fig) and not UP.search(old_fig)) or \
                (DOWN.search(with_fig) and UP.search(old_fig) and not DOWN.search(old_fig)):
            return f"field {field} turns the direction of a figure around"
    return ""


def check_patch(s, patch, sources):
    """(clean patch, problem) — only word fields, figures locked"""
    if not isinstance(patch, dict) or not patch:
        return None, "empty answer"
    clean = {}
    for k, v in patch.items():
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
            clean[k] = rows
        else:
            return None, f"field {k!r} may not change"
    new_nums = numbers(clean) - numbers(public(s)) - numbers(sources)
    if new_nums:
        return None, f"new figure(s) {sorted(new_nums)[:4]} not in the slide or its fact"
    meaning = meaning_problem(s, clean, sources)
    if meaning:
        return None, meaning
    if re.search(r"\b(Economic Times|ET Markets|Mint|Livemint|Moneycontrol|Reuters|Bloomberg)\b", json.dumps(clean)):
        return None, "names a news source"
    return clean, ""


def ask(slide_json, lines):
    """one tool-free DeepSeek call through the relay (the post budget holds there)"""
    import flash_agent
    msg = ("Failing checks for this slide:\n- " + "\n- ".join(lines) + "\n\nThe slide (JSON):\n"
           + json.dumps(slide_json, ensure_ascii=False, indent=1) + "\n\nReturn the JSON object now.")
    r = flash_agent.call([{"role": "user", "content": msg}], SYSTEM, max_tokens=900, draft_only=True)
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
    for attempt in range(a.attempts):
        bad = autofix.failing(d)
        spec = json.loads(cj.read_text())
        S, N = spec["slides"], len(spec["slides"])
        per_slide = {}
        for gate, line in bad.items():
            if kind(gate) != "copy":
                continue
            for n in slides_for(gate, line, N):
                if compose.composable(S[n - 1], n, N) and not (d / "build" / f"custom-{n}.html").exists():
                    per_slide.setdefault(n, []).append(line[2:])
        todo = {n: ls for n, ls in per_slide.items() if last.get(n) != ls and tries.get(n, 0) < a.attempts}
        if not todo or a.no_ai or budget_note or audit_failed:
            break
        changed = []
        for n, lines in sorted(todo.items()):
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
            calls += 1
            for k in used:
                used[k] += u[k]
            patch, problem = check_patch(s, answer.get("set") if isinstance(answer, dict) else None, s.get("fact", ""))
            if problem:
                notes.append(f"slide {n}: answer rejected — {problem}")
                continue
            s.update(patch)
            changed.append(n)
            notes.append(f"slide {n}: {', '.join(patch)} rewritten — {str(answer.get('why', ''))[:90]}")
        if not changed:
            break
        backup = cj.read_text()
        cj.write_text(json.dumps(spec, indent=1, ensure_ascii=False) + "\n")
        subprocess.run([sys.executable, str(ROOT / "engine/compose.py"), a.slug, "--slides", ",".join(map(str, changed))],
                       cwd=ROOT, capture_output=True, text=True)
        try:
            audit(a.slug)
        except AuditFailed as exc:
            # a repair whose audit cannot be read is not accepted: put the words back and re-render those slides
            cj.write_text(backup)
            subprocess.run([sys.executable, str(ROOT / "engine/compose.py"), a.slug, "--slides", ",".join(map(str, changed))],
                           cwd=ROOT, capture_output=True, text=True)
            notes.append(f"AUDIT FAILED after the copy repair of slide(s) {','.join(map(str, changed))}: {exc} — rolled back")
            audit_failed = str(exc)
            break

    # 3 · the hand-on: what is left, mandatory first
    left = autofix.failing(d)
    rows = [{"gate": g, "mandatory": mandatory(g), "repair": kind(g), "line": l[2:][:300]} for g, l in left.items()]
    rows.sort(key=lambda r: (not r["mandatory"], r["repair"]))
    hand = {"slug": a.slug, "at": time.strftime("%Y-%m-%dT%H:%M:%S"), "left": rows, "ai_calls": calls, "budget": budget_note,
            "audit_failed": audit_failed, "notes": notes}
    out = Path(os.environ.get("RUNNER_TEMP", "/tmp")) / f"repair-{a.slug}.json"
    out.write_text(json.dumps(hand, indent=1, ensure_ascii=False) + "\n")
    log_row(a.slug, calls, used, "budget" if budget_note else "done", notes)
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
