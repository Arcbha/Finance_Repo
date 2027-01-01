#!/usr/bin/env python3
"""What the hand scores of 62 finished covers can and can't say, with the three kinds of label kept apart (Codex, 1 January 2027).

PREFERENCE is the editor's own: loved, praised or wrong, and a tap between two covers of one story. REVIEW is Codex's written opinion. PUBLICATION only says a post went out.
They are never pooled. Every rule is chosen on the other stories and tried on the one left out, all covers of a story together; the scores are one person's, by hand, not blind, so
even a good result here would describe the scorer first. Nothing in the engine reads this file.

    python3 studio/benchmarks/creative-trial/cover_labels.py        → evidence/cover-assessment/labels.md"""
import itertools
import json
import sys
from math import comb
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cover_scores as C  # noqa: E402

AX = ("angle", "relevance", "metaphor", "link", "originality", "reference", "thumbnail", "motion")
GROUP = {"loved": ("preference", 1), "praised": ("preference", 1), "wrong": ("preference", 0), "codex+": ("review", 1), "codex-": ("review", 0), "published": ("publication", 1)}


def covers():
    for line in C.SCORES.strip().splitlines():
        if line.startswith("#") or line.count("|") < 4:
            continue
        slug, opt, verdict, marks, _ = line.split("|", 4)
        yield {"slug": slug, "opt": opt, "verdict": verdict.strip(), **{a: None if m == "-" else float(m) for a, m in zip(AX, marks.split(), strict=True)}}


def mark(c, axes):
    got = [c[a] for a in axes if c[a] is not None]
    return sum(got) / len(got) if got else None


RULES = [(a,) for a in AX if a != "reference"] + list(itertools.combinations([a for a in AX if a != "reference"], 2)) + [("angle", "relevance", "metaphor", "link", "originality", "thumbnail", "motion")]


def pairs(cs):
    """a story where the editor tapped or loved one cover and passed over the other"""
    out = []
    for slug in dict.fromkeys(c["slug"] for c in cs):
        mine = [c for c in cs if c["slug"] == slug]
        won, lost = [c for c in mine if c["verdict"] in ("picked", "loved")], [c for c in mine if c["verdict"] == "passed over"]
        if len(won) == len(lost) == 1:
            out.append((slug, won[0], lost[0]))
    return out


def right(rule, p):
    a, b = mark(p[1], rule), mark(p[2], rule)
    return .5 if a == b else float(a > b)


def chance(k, n):
    """how often a coin does at least as well"""
    return sum(comb(n, i) for i in range(int(k + .5), n + 1)) / 2 ** n


def held_out_pairs(ps):
    got = []
    for p in ps:
        rest = [q for q in ps if q[0] != p[0]]
        best = max(RULES, key=lambda r: sum(right(r, q) for q in rest))
        got.append((p[0], best, right(best, p)))
    return got


def cut(cs, rule):
    """the limit with the fewest mistakes on these covers, and the lower of two that tie"""
    vals = sorted({mark(c, rule) for c in cs})
    return min(vals + [vals[-1] + 1], key=lambda t: (sum((mark(c, rule) >= t) != bool(GROUP[c["verdict"]][1]) for c in cs), t))


def held_out_limits(cs, rules=RULES):
    """→ (wrong covers let in, liked covers refused), each story judged by a rule and a limit chosen without it"""
    let, lost = [], []
    for slug in dict.fromkeys(c["slug"] for c in cs):
        rest, mine = [c for c in cs if c["slug"] != slug], [c for c in cs if c["slug"] == slug]
        if len({GROUP[c["verdict"]][1] for c in rest}) < 2:
            continue
        miss = lambda r: sum((mark(c, r) >= cut(rest, r)) != bool(GROUP[c["verdict"]][1]) for c in rest)  # noqa: E731
        rule = min(rules, key=miss)
        for c in mine:
            good, passes = GROUP[c["verdict"]][1], mark(c, rule) >= cut(rest, rule)
            if passes and not good:
                let.append(slug)
            if good and not passes:
                lost.append(slug)
    return let, lost


def main():
    cs = list(covers())
    ps = pairs(cs)
    out = ["# Cover scores against three kinds of label, kept apart", "", __doc__.split("\n\n")[1], "", f"{len(cs)} covers, {len({c['slug'] for c in cs})} stories.", "",
           "## The editor's choice between two covers of one story", "", f"{len(ps)} pairs. A tie counts half.", "", "| Rule | Agrees, all pairs | A coin does as well |", "|---|---|---|"]
    table = sorted(((sum(right(r, p) for p in ps), r) for r in RULES), reverse=True)
    for k, r in [*table[:5], *[x for x in table[5:] if len(x[1]) != 2]]:
        out.append(f"| {' + '.join(r) if len(r) < 7 else 'all seven'} | {k:g} of {len(ps)} | {chance(k, len(ps)):.0%} |")
    h = held_out_pairs(ps)
    k = sum(x[2] for x in h)
    out += ["", f"The table's best rule is picked out of {len(RULES)} after seeing the answers. Chosen on the other stories and tried on the one left out: **{k:g} of {len(h)}**, which a coin reaches {chance(k, len(h)):.0%} of the time.",
            f"Rules chosen: {', '.join(sorted({' + '.join(x[1]) for x in h}))}.", "", "## Liked or not, each kind by itself", "", "| Label | Liked | Not liked | Not-liked covers let in | Liked covers refused |", "|---|---|---|---|---|"]
    for g in ("preference", "review", "publication"):
        mine = [c for c in cs if GROUP.get(c["verdict"], ("",))[0] == g]
        good = [c for c in mine if GROUP[c["verdict"]][1]]
        if len(mine) - len(good) < 2:
            out.append(f"| {g} | {len(good)} | {len(mine) - len(good)} | can't be tried | can't be tried |")
            continue
        let, lost = held_out_limits(mine)
        out.append(f"| {g} | {len(good)} | {len(mine) - len(good)} | {len(let)}: {', '.join(let) or 'none'} | {len(lost)}: {', '.join(lost) or 'none'} |")
    blind = json.loads((Path(__file__).resolve().parent / "evidence/cover-assessment/blind-thumbnail.json").read_text())
    by, n = {p[0]: p for p in ps}, len(blind["pairs"])
    hit = lambda said: sum(p["liked"] == x for p, x in zip(blind["pairs"], said, strict=True))  # noqa: E731
    first, hand = sum(by[p["slug"]][1]["opt"] == "a" for p in blind["pairs"]), sum(right(("thumbnail",), by[p["slug"]]) for p in blind["pairs"])
    out += ["", "## Is the thumbnail mark real? No sign of it", "", f"{n} of the pairs have both pictures saved. A fresh reader saw them at grid size, sides mixed, no scores, no choices:", "",
            "| Who says which cover the editor took | Right | A coin does as well |", "|---|---|---|", f"| my thumbnail mark, given when the choices were known | {hand:g} of {n} | {chance(hand, n):.0%} |",
            f"| the fresh reader: taken in faster | {hit(blind['read'])} of {n} | {chance(hit(blind['read']), n):.0%} |", f"| the fresh reader: makes me stop | {hit(blind['stop'])} of {n} | {chance(hit(blind['stop']), n):.0%} |",
            f"| always option a, the one made from saved artwork | {first} of {n} | {chance(first, n):.0%} |", "",
            "The one mark that looked good was most likely coloured by knowing the answer, and a rule that looks at nothing does nearly as well. No axis here may choose or refuse a cover. What would settle it: marks given before",
            "the editor chooses, on new posts, with the choice recorded afterwards."]
    out += ["", "Rule and limit chosen without the story they are tried on. “Publication” has no opposite: a post that was not published was mostly never finished, which says nothing of its cover."]
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    text = main()
    (Path(__file__).resolve().parent / "evidence/cover-assessment/labels.md").write_text(text)
    print(text)
