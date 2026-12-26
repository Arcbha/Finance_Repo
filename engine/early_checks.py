"""engine/early_checks.py — the final audit's word rules, read while the words are written (E-171).

The audit reads about fifteen things from the words alone (figures told twice, a term nobody explains, a line that points at nothing),
yet a post reached it only after its Opus call and its pictures. slide_build.check_all asks here, so the writer's own retries fix them.
Every rule is the audit's own function; nothing is worded twice. The closing slide has one rule more: 5 of 5 paid reviews on
22 and 23 December said it told an earlier slide's story again.

On for posts named in studio/model-routing.json economics.budget.phase_slugs "17_early_checks".
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))
PHASE = "17_early_checks"
MONEY = re.compile(r"[₹$€]\s?\d[\d,]*(?:\.\d+)?|\d[\d,]*(?:\.\d+)?\s?%")


def on(slug):
    import post_budget
    return post_budget.phase_on(PHASE, slug)


def money(text):
    """the amounts and percentages a reader remembers: "$91", "8%" """
    return {re.sub(r"[\s,]", "", x) for x in MONEY.findall(str(text))}


def closing(slides, by_slide=False):
    """[problem] when the closing slide prints a figure an earlier story slide already told. by_slide → {n: [problem]}: a figure
    the plan put in the closing slide's own headline or dek (the words call may not change them) while the earlier slide has it only
    in a body line goes back to that earlier slide, whose body the words call does write (test 33, premarket-2026-12-17-v2, E-219:
    "Patanjali Foods sets ₹400 buyback ceiling" on slide 6 refused three times for slide 4's "It offers up to ₹400 per share")"""
    import clear_copy
    if len(slides) < 5:
        return {} if by_slide else []
    said, in_body = {}, {}
    for n, s in enumerate(slides[1:-2], 2):
        top = set().union(*[money(x) for x in (s.get("heading") or s.get("title"), s.get("dek") or s.get("sub")) if x] or [set()])
        for x in clear_copy.lines(s):
            if not clear_copy.is_gift(x):
                for f in money(x):
                    said.setdefault(f, n)
                    if f not in top:
                        in_body.setdefault(n, set()).add(f)
    end = slides[-2]
    locked = set().union(*[money(x) for x in (end.get("heading") or end.get("title"), end.get("dek") or end.get("sub")) if x] or [set()])
    mine = set().union(*[money(x) for x in clear_copy.lines(end)] or [set()])
    out = {}
    for f in sorted(mine & set(said)):
        n = said[f]
        if f in locked and f in in_body.get(n, set()):
            out.setdefault(n, []).append(f"{f} is in the closing slide's headline: leave it out of this slide's body and keep the "
                                         f"rest of the line")
        else:
            out.setdefault(len(slides) - 1, []).append(f"{f} is already on slide {n}: this slide looks ahead, so say what to watch "
                                                       f"and why, without that figure")
    if by_slide:
        return out
    return [x for xs in out.values() for x in xs]


def words(slides, slug=""):
    """{n: [problem]}: what slide_build.check_all does not ask the audit's functions yet (it reads writing, trade words and names itself)"""
    import allocation
    import carousel
    import clear_copy
    import editorial
    out, last = {}, len(slides)
    for n, s in enumerate(slides, 1):
        if 1 < n < last:
            shown = [x for x in clear_copy.lines(s) if not clear_copy.is_gift(x)]
            out[n] = editorial.copy_issues(shown) + carousel.payment_problems(shown)
    for n, more in closing(slides, by_slide=True).items():
        out.setdefault(n, []).extend(more)
    # a deep dive tells one story: "a weak quarter" on slide 6 was called slide 2's (rehearsal of the gold-loan story, E-220)
    for n, more in allocation.strangers(slides).items() if not slug or roundup(slug) else ():
        out.setdefault(n, []).extend(more)
    return {n: list(dict.fromkeys(p)) for n, p in out.items() if p}


HOUSE = ("House design, never a repeat or a confusion: the follow line on slide 3 and on the last slide, and a cover that previews "
         "what one inner slide tells. A follow line whose own words made no sense to you still counts.")
ROUNDUP = " The slides between are separate stories of one morning, so a new story needs no link to the one before."


def reader(text, slug):
    """the fresh reader's brief, told what the house rules ask for: three of five paid reviews reported them as faults, and then 12 of 23,
    because midday and evening posts and every second look were never told (E-469)"""
    line = "\nBe strict and literal:"
    return text.replace(line, "\n" + HOUSE + (ROUNDUP if roundup(slug) else "") + line, 1) if on(slug) else text


def plan_text(notes, slug=""):
    """for the plan prompt: rules the engine tested and never said, and whose story each fact is"""
    import allocation
    return ("\nA dek adds something new: fewer than half of its headline's words come back in it. A number carries + or − only where the "
            "fact itself signs it.") + (allocation.text(notes) if not slug or roundup(slug) else "")


def roundup(slug):
    return on(slug) and slug.startswith(("premarket-", "postmarket-"))
