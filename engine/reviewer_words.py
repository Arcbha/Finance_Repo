#!/usr/bin/env python3
"""engine/reviewer_words.py — the review writes finished words, code prints them (E-192, 2026-12-24).

The first full midday test stopped at its second review on lines the repair writer had made worse than the reviewer's own. With this
phase on, the review returns the words as fields: "set" beside a desk fix, "clearer" for its own confusions. engine/repair_round.py
prints them through the checks every answer passes, and asks the writer model only for a slide whose words were refused.

On for posts named in studio/model-routing.json economics.budget.phase_slugs "20_reviewer_words". Off, the prompts, the desk pack and
the repair round are the ones from before.
"""
import json
import re

PHASE = "20_reviewer_words"
RULE = '''A slide whose words you want changed gets the finished words
in "set": only the fields that change, headline, dek or body (the body as the list of all its lines, as many as the pack shows), complete
and ready to print. The engine prints them as they are, so write them for a newcomer: who, what, since when, compared with what, and
every figure of the old line kept unless it is wrong, and what did happen: a line with "not", "never", "nothing" or "no one" is refused. On slide 1 name the change only, never "set".
Every line of your own reading's confusions and repeats that no fix covers gets the same finished words in "clearer", one entry a slide. An
entry there is help for the reader, not a fault: it leaves the verdict PASS. The two follow lines are the house's: never a repeat.
'''
QUESTION = '''When your own reading left exactly one confusion, add "question" about it, now that you know the facts: "understood" true only if your
reading had the line's meaning right, in one reading; "missing" what the line needs and the slides leave out, whether or not the pack holds
it: a figure's base or period, a date, a name, a status, a cause, a term's meaning; or "none"; "kind" "minor" only when it was understood, nothing is missing and the line can mislead nobody. A figure, date, period, company or
cause in doubt, or two possible meanings, is "blocking".
'''
PAIRS = (("- dates and IST times are right;", "- dates and IST times are right, read as of the edition day the pack names, whatever today is;"),
         ("Slide 3 shows the cover's character or object again", RULE + QUESTION + "Slide 3 shows the cover's character or object again"),
         ('"fixes": [{{"slide": 4, "change": "…"}}]',
          '"fixes": [{{"slide": 4, "change": "…", "set": {{"dek": "…"}}}}], "clearer": [{{"slide": 5, "set": {{"body": ["…"]}}}}], '
          '"question": {{"slide": 5, "understood": true, "missing": "none", "kind": "minor or blocking"}}'))


def on(slug):
    import post_budget
    return post_budget.phase_on(PHASE, slug)


def desk(text, slug):
    """the desk's part of the review prompt (cold_read.DESK, recheck.DESK), still a template"""
    if not on(slug):
        return text
    for old, new in PAIRS:
        if old not in text:
            raise ValueError(f"the desk prompt no longer holds {old[:50]!r}")
        text = text.replace(old, new, 1)
    return text


def reader(text, slug):
    """the blind reading's day: "Read on 25 December, the 22 December meeting has already passed" was held against a post of 19 December
    (test 52, E-304). The desk's part already had the day, the reader's did not"""
    day = re.search(r"20\d\d-\d\d-\d\d", slug) if on(slug) else None
    return text.replace("You have never seen this story.", "You have never seen this story. It came out on " + day[0] +
                        " and you read it that day, whatever today is.", 1) if day else text


def pack_head(slug):
    day = re.search(r"20\d\d-\d\d-\d\d", slug) if on(slug) else None
    return [f"Edition day: {day[0]}. Judge every date as of that day."] if day else []


def pack_words(slide, slug):
    """the paragraph or list a slide prints and its group: the desk cannot finish a line it is not shown"""
    if not on(slug):
        return []
    import repair_round
    return [f"body: {json.dumps(v, ensure_ascii=False)}"[:600] for k, v in repair_round.printed(slide).items() if k not in ("heading", "dek")] \
        + ([f"who: {slide['who']}"] if slide.get("who") and not slide.get("whoTold") else [])
