#!/usr/bin/env python3
"""engine/cover_form.py — how many lines a cover needs (offline; nothing calls it).

Every cover of 16 to 27 December has the same three blocks: date, headline, one or two sentences. A cover may also be
    headline   the headline alone, larger: only when it names who and what happened, and nothing a reader must know is left out
    context    the headline and one short line of at most eight words: when, how sure, what comes next
    explain    the headline and one or two sentences that say why or what it means
`needs(o, facts)` says what a chosen form would leave out, `repeats(claim, dek)` whether the line under the headline adds anything.
Both advise the existing review; neither stops a post."""
import re

FORMS = {"headline": (112, 150), "context": (96, 128), "explain": (84, 112)}        # headline size, px
CONTEXT_WORDS = 8
ALIKE = [("pause", "paused", "pauses", "stop", "stopped", "stops", "halt", "halted", "suspend", "suspended", "suspension", "freeze", "frozen"),
         ("bank", "lender"), ("app", "mobile", "banking", "online"), ("rise", "rises", "rose", "gain", "gains", "gained", "climb", "climbed", "jump", "jumped", "up"),
         ("fall", "falls", "fell", "drop", "drops", "dropped", "slip", "slips", "slipped", "lost", "lose", "down"),
         ("company", "companies", "firm", "firms", "business"), ("shares", "share", "stock", "stocks"), ("staff", "employees", "worker", "workers"),
         ("limit", "wider", "widen", "extend", "extended"), ("file", "files", "filed", "sent", "send"), ("ipo", "listing")]
SAME = {w: row[0] for row in ALIKE for w in row}
EMPTY = set("a an the of to for in on at by its it is are was were be been has have had their this that these those and or but as with from into will would "
            "could may can still also just only briefly some more most one using use used customers people investors who which when while than so".split())
OPEN = re.compile(r"\b(must still|yet to|subject to|awaits?|proposed|proposal|draft|would|could|may|consent|approval|if)\b", re.I)


def meaning(text):
    words = re.findall(r"[A-Za-z][\w’'&-]*|[₹$]?\d[\d,.]*%?", text.replace("*", ""))
    return {SAME.get(w.lower().removesuffix("’s").removesuffix("'s"), w.lower().removesuffix("’s").removesuffix("'s").rstrip(".")) for w in words} - EMPTY


def repeats(claim, dek):
    """the line under the headline tells nothing new: at most one word in it carries a meaning the headline did not have"""
    new = meaning(dek) - meaning(claim)
    return len(new) <= 1 if meaning(dek) else False


def text(b):
    return " ".join(str(x) for x in (b or {}).get("lines") or []).replace("*", "").strip()


def needs(o, facts=()):
    """what this cover's form gets wrong → [line]"""
    form, claim, dek = o.get("form") or "explain", text(o.get("claim")), text(o.get("dek"))
    if form not in FORMS:
        return [f"form {form!r}: one of {', '.join(FORMS)}"]
    out = []
    if form == "headline" and dek:
        out.append("a headline alone has no line under it")
    if form != "headline" and not dek:
        out.append(f"the form {form!r} needs its line under the headline")
    if form == "context" and len(dek.split()) > CONTEXT_WORDS:
        out.append(f"the context line has {len(dek.split())} words (at most {CONTEXT_WORDS})")
    if dek and repeats(claim, dek):
        out.append(f"“{dek}” repeats the headline: say why, when or what next, or leave it out")
    if form == "headline":
        waits = [f for f in facts if OPEN.search(f) and len(meaning(f) & meaning(claim)) >= 2]
        if waits and not OPEN.search(claim) and not re.search(r"\b(pledges?|promises?|proposes?|plans?|seeks?|wants?|weighs?)\b", claim, re.I):
            out.append("the news is not final, and the headline alone does not say so")
    return out
