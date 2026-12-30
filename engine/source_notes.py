#!/usr/bin/env python3
"""engine/source_notes.py — two things a source says that never reached a slide right (Codex on midday-2026-12-30-v2, 30 December 2026; E-641). Free, no model.
Behind switch 33_attribution (off); engine/trial_facts.py calls it once, before the plan reads the facts.

  one measure     a source that writes ₹1.81 trillion in one sentence and ₹18,561 crore in the next leaves the reader to find a tenfold rise. Rupees in
                  trillion or billion become lakh crore or crore, the same number: only in a pack that has crore too, and the source's own words are kept
                  beside it, so whoever checks the fact finds them in the article.
  dated limits    "based the figures on returns filed up to 30 November 2026 … and up to 31 May 2021 for earlier years" stood in no fact, so a slide could only
                  say "a cutoff years earlier" and the reader failed it three times. Such a sentence is a fact of the source, with its own key."""
import json
import re
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MONEY = re.compile(r"(?P<cur>₹|\bRs\.?|\bINR)\s?(?P<n>\d[\d,]*(?:\.\d+)?)(?P<to>\s?[-–]\s?(?:₹\s?)?\d[\d,]*(?:\.\d+)?|\s(?:to|and)\s(?:₹\s?)?\d[\d,]*(?:\.\d+)?)?\s?(?P<unit>trillion|billion)\b", re.I)
CRORE = re.compile(r"(?i)(?:₹|\bRs\.?|\bINR)\s?\d[\d,]*(?:\.\d+)?\s?(?:lakh )?crore\b")
DATED = re.compile(r"(?i)\b(?:19|20)\d\d\b")
TOLD = ("text", "why", "background", "compare")


def indian(n):
    """5160000 → 51,60,000"""
    whole, _, part = str(n).partition(".")
    head, tail = whole[:-3], whole[-3:]
    head = re.sub(r"(?<=\d)(?=(?:\d\d)+$)", ",", head)
    return (f"{head},{tail}" if head else tail) + (f".{part}" if part else "")


def crore(text):
    """the same rupees in the measure the rest of the pack uses. A range keeps both ends"""
    def one(m):
        def turn(x):
            if m["unit"].lower() == "trillion":
                return x
            v = (Decimal(x.replace(",", "")) * 100).normalize()
            return indian(f"{v:f}")
        to = re.sub(r"\d[\d,]*(?:\.\d+)?", lambda k: turn(k[0]), m["to"]) if m["to"] else ""
        return f"₹{turn(m['n'])}{to} {'lakh crore' if m['unit'].lower() == 'trillion' else 'crore'}"
    return MONEY.sub(one, str(text))


def one_measure(rows):
    """→ [what was put right]. Rows are changed in place; `as_written` keeps the source's words"""
    live = [r for r in rows if r.get("status") == "OK"]
    if not (any(CRORE.search(r.get("text") or "") for r in live) and any(MONEY.search(r.get("text") or "") for r in live)):
        return []
    import fact_pack
    done = []
    for r in live:
        was = r.get("text") or ""
        for k in TOLD:
            if r.get(k):
                r[k] = crore(r[k])
        if r["text"] != was:
            r["as_written"] = was
            r["figures"] = sorted(n + u for n, u in fact_pack.norm_figs(r["text"]))
            done.append(f"{r.get('id')}: rupees in one measure: “{r['text']}”")
    return done


def dated_limits(slug, rows, most=2):
    """→ new rows: the sentences in which a source limits its figures by a date, word for word. Never more than two, never one a fact already tells"""
    import art_direction
    have = {re.sub(r"\W+", " ", r.get("text") or "").lower() for r in rows}
    last = max([int(re.sub(r"\D", "", str(r.get("id"))) or 0) for r in rows], default=0)
    out = []
    for sid, x in art_direction.limits_from(slug):
        x = re.sub(r"^(?:\W|note:?\s)+", "", x, flags=re.I).strip()
        if not DATED.search(x) or x.endswith("…") or re.sub(r"\W+", " ", x).lower() in have or len(out) == most:
            continue
        out.append({"id": f"F{last + len(out) + 1:02d}", "text": x[:1].upper() + x[1:], "who": "", "sources": [sid], "figures": [], "verified_in": [sid], "cited": [sid], "status": "OK", "reason": "stated", "limits": True})
    return out


def settle(slug, rows):
    """→ all rows, with facts.json and facts.md written when something changed"""
    import fact_pack
    d = ROOT / "studio/carousels" / slug
    done, more = one_measure(rows), dated_limits(slug, rows)
    if not done and not more:
        return rows
    rows = [*rows, *more]
    pack = json.loads((d / "facts.json").read_text())
    pack["facts"] = rows
    (d / "facts.json").write_text(json.dumps(pack, indent=1, ensure_ascii=False) + "\n")
    (d / "facts.md").write_text(fact_pack.table(rows, json.loads((d / "sources.json").read_text())))
    print("\n".join(f"facts: {x}" for x in done + [f"{r['id']}: the source's own limit, with its dates: “{r['text']}”" for r in more]))
    return rows
