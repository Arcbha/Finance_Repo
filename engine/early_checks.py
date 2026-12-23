"""engine/early_checks.py — the final audit's word rules, read while the words are written (E-170).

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


def closing(slides):
    """[problem] when the closing slide prints a figure an earlier story slide already told"""
    import clear_copy
    if len(slides) < 5:
        return []
    said = {}
    for n, s in enumerate(slides[1:-2], 2):
        for x in clear_copy.lines(s):
            if not clear_copy.is_gift(x):
                for f in money(x):
                    said.setdefault(f, n)
    mine = set().union(*[money(x) for x in clear_copy.lines(slides[-2])] or [set()])
    return [f"{f} is already on slide {said[f]}: this slide looks ahead, so say what to watch and why, without that figure"
            for f in sorted(mine & set(said))]


def words(slides):
    """{n: [problem]}: what slide_build.check_all does not ask the audit's functions yet (it reads writing, trade words and names itself)"""
    import carousel
    import clear_copy
    import editorial
    out, last = {}, len(slides)
    for n, s in enumerate(slides, 1):
        if 1 < n < last:
            shown = [x for x in clear_copy.lines(s) if not clear_copy.is_gift(x)]
            out[n] = editorial.copy_issues(shown) + carousel.payment_problems(shown)
    out.setdefault(last - 1, []).extend(closing(slides))
    return {n: list(dict.fromkeys(p)) for n, p in out.items() if p}


def closing_story(plan, notes, slug):
    """[problem] when the plan's closing slide tells a story slide 2 to n-2 already tells, while the notes hold one nobody has told"""
    import editorial_coordinator as ec
    slides = plan.get("slides") or []
    if len(slides) < 5 or not slug.startswith(("premarket-", "postmarket-")):
        return []
    n, end = len(slides), slides[-2]
    src = lambda c: tuple(sorted(set(re.findall(r"\bS\d{1,3}\b", ec.fact_text(notes, c) or "")))) or (c,)  # noqa: E731
    told = {src(s["cite"]): s["n"] for s in slides[1:n - 2] if s.get("cite")}
    if src(end.get("cite")) not in told:
        return []
    good = ec.fact_status(notes)
    free = [k for k in sorted(ec.keys_of(notes)) if k != "F90" and src(k) not in told and good.get(k, "confirmed") == "confirmed"]
    if free:
        return [f"slide {n - 1}: the closing tells slide {told[src(end['cite'])]}'s story again — cite a story no slide has told "
                f"({', '.join(free[:6])}) and say what to watch in it"]
    return [f"slide {n - 1}: {x}" for x in closing([{"heading": s.get("heading"), "dek": s.get("dek"), "block": s.get("block"),
                                                    **{k: s.get(k) for k in ("rows", "items", "bullets", "copy") if s.get(k)}} for s in slides])]


HOUSE = ("House design, never a repeat or a confusion: the follow line on slide 3 and on the last slide, and a cover that previews "
         "one story's figure. The slides between are separate stories of one morning, so a new story needs no link to the one before.")


def reader(text, slug):
    """the fresh reader's brief, told what the house rules ask for: three of five paid reviews reported them as faults"""
    line = "\nBe strict and literal:"
    return text.replace(line, "\n" + HOUSE + line, 1) if on(slug) and slug.startswith(("premarket-", "postmarket-")) else text


def stories_text(notes):
    """for the plan prompt: which facts are one story, so no two slides tell the same one"""
    import editorial_coordinator as ec
    said = ("\nA dek adds something new: fewer than half of its headline's words come back in it. A number carries + or − only where the "
            "fact itself signs it.")
    by = {}
    for k in sorted(ec.keys_of(notes)):
        so = tuple(sorted(set(re.findall(r"\bS\d{1,3}\b", ec.fact_text(notes, k) or ""))))
        if so and k != "F90":
            by.setdefault(so, []).append(k)
    if not by:
        return said
    return said + ("\nSTORIES (facts in one bracket are the same story: at most one slide tells it, and the closing slide takes one no other "
            "slide tells when there is one; with none left, the closing names what to watch and why and prints no earlier figure):\n"
            + " ".join("[" + ", ".join(v) + "]" for v in by.values()))
