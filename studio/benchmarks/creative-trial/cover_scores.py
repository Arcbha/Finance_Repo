#!/usr/bin/env python3
"""The cover assessment (engine/cover_assess.py) held against 35 past stories. Offline: no model is called, nothing is bought.

SCORES are MANUAL RETROSPECTIVE ASSESSMENTS, written by Claude in one sitting on 31 December 2026 from the finished covers and their saved ideas. No past post holds
scores on these axes and none is claimed. They were not blind: the picks and the loved list had been read before. VERDICTS are independent of the scorer: Archit's ratings
(studio/ratings.json), Archit's taps between two covers (studio/cover-picks.jsonl, by editor), Archit's blind choice of 28 December, Codex's written reviews.
Which stories: every one with such a verdict and a saved cover; none was left out for its result.

    python3 studio/benchmarks/creative-trial/cover_scores.py        → evidence/cover-assessment/{results.json,results.md}
"""
import glob
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "engine"))
import cover_assess as A  # noqa: E402

# story | option | verdict | angle relevance metaphor link originality reference thumbnail motion (- = does not apply) | what the picture adds, or lacks
# verdicts: loved, praised, published (the post) · picked / passed over (the editor's tap, or the blind choice) · wrong · codex+ / codex- · none
SCORES = """
postmarket-2026-12-01|a|wrong|7 7 7 8 7 9 8 8|a fall in steps, far steeper than 0.98%
postmarket-2026-12-01|c|passed over|6 4 5 8 5 - 6 7|a hot brake fits every slowdown
midday-2026-12-02|a|loved|7 5 5 5 7 9 7 5|the borrower's home, but the room is a space cabin
midday-2026-12-02|c|passed over|8 8 7 6 7 - 6 5|the RBI's own tower as the gauge
premarket-2026-12-02|a|passed over|6 8 8 9 7 9 8 4|patience as a tortoise with the trophy
premarket-2026-12-02|c|loved|6 7 5 6 6 - 7 6|his face as a board of lights
midday-2026-12-04|a|picked|4 5 4 5 9 9 8 4|copper round a head, no deal and no price
midday-2026-12-04|c|passed over|5 8 6 5 7 - 5 4|the company's own wire
postmarket-2026-12-04|a|loved|6 7 6 5 7 9 9 8|the rate as a key somebody pressed; the banks' rise is missing
postmarket-2026-12-04|c|passed over|7 7 8 7 7 - 6 7|from floor 5.50 to floor 6.00 in one lift
ambani-jio-accenture-20261205|a|loved|8 8 7 8 8 9 7 8|a showman sends his machine abroad
ambani-jio-accenture-20261205|c|passed over|7 8 7 7 7 - 5 6|what is packed for the buyer
premarket-2026-12-07|a|picked|8 8 8 9 8 8 9 6|one bell cut by two frames with two times
premarket-2026-12-07|c|passed over|8 9 9 9 8 - 7 6|one bell, two shadows, two times
midday-2026-12-07|a|passed over|7 7 8 8 7 8 7 7|an open switch waits to close
midday-2026-12-07|c|picked|8 8 7 9 6 - 7 5|two towers with no wire between them
evening-2026-12-07|a|loved|8 7 8 8 7 9 8 7|the builder ahead of the shopper
evening-2026-12-07|c|passed over|8 8 8 8 8 - 7 7|a crane lifts a shopping trolley
midday-2026-12-08|a|picked|7 7 6 7 5 8 7 4|the glass is here, the clerk still writes
midday-2026-12-08|c|passed over|8 8 7 8 6 - 5 4|a cut seal and an empty duty tag
postmarket-2026-12-08|a|passed over|5 4 5 4 6 8 6 6|a dancer behind a rail says nothing of 26,000
postmarket-2026-12-08|c|picked|7 7 8 8 7 - 6 6|water under its own painted mark
midday-2026-12-09|a|picked|7 8 5 7 7 8 8 4|the company's box with the day drawn on it
midday-2026-12-09|c|passed over|5 6 5 4 4 - 4 3|shelves nobody reads as a chart
postmarket-2026-12-09|a|picked|7 5 6 7 6 8 7 7|a level scale fits any balance
postmarket-2026-12-09|c|passed over|8 6 8 9 7 - 6 8|still above, split below
midday-2026-12-10|a|picked|6 6 6 7 7 9 9 5|one company comes out of another
midday-2026-12-10|c|passed over|7 9 8 8 8 - 6 6|the company's own fibre, one strand leaves
premarket-2026-12-15|a|passed over|6 4 5 5 7 9 7 5|an arch almost closed, only if told
premarket-2026-12-15|c|picked|9 8 9 10 8 - 8 5|signed, but in pencil
premarket-2026-12-16|a|picked|6 5 6 6 7 9 8 5|one hand signs, one lets go
premarket-2026-12-16|c|passed over|5 5 6 5 6 - 6 6|a spool unwinds, two stories in one
midday-2026-12-16|a|picked|8 8 7 5 8 8 7 8|the part flies while the ship crawls
midday-2026-12-16|c|passed over|8 9 8 6 9 - 6 3|the part has a seat on the plane
postmarket-2026-12-16|a|picked|7 6 7 10 8 9 9 6|a ghost with an unsigned folder
postmarket-2026-12-16|c|passed over|7 6 6 7 5 - 6 5|a pen stopped above the line
postmarket-2026-12-17|a|picked|7 7 7 7 8 9 9 5|a level brow and a thermometer
postmarket-2026-12-17|c|passed over|8 8 8 8 9 - 7 7|level on top of the kitchen's heat
midday-2026-12-19|a|picked|5 7 4 4 6 8 7 3|the chairman with an ingot, no forced buying
midday-2026-12-19|c|passed over|7 5 5 6 5 - 5 7|a board changes a name
evening-2026-12-29-v2|only|none|6 7 5 5 6 7 7 6|sacks on a boat: exports, not the higher price
evening-2026-12-29-v3|a|codex+|8 9 7 9 7 8 8 6|a marshaller and no plane
evening-2026-12-29-v3|c|codex-|8 9 8 9 7 - 5 4|stairs that lead to nothing, small on a phone
evening-2026-12-29-v4|a|passed over|6 6 6 6 5 8 7 5|a torch on files: any probe
evening-2026-12-29-v4|c|codex+|8 7 8 9 8 - 7 5|few cases, one of them enormous
midday-2026-12-30-v2|a|passed over|5 3 5 6 6 - 7 3|two trees fit any two sums
midday-2026-12-30-v2|c|codex-|6 5 6 5 8 7 6 5|both boats lie low, one tax rose
evening-2026-12-30-v2|a|codex-|7 5 7 9 6 8 9 4|just short of the bar: true, and true of every near miss
evening-2026-12-30-v2|c|passed over|6 5 6 6 7 - 6 6|a wrapped box: any takeover
evening-2026-11-27|only|published|8 7 8 9 7 8 8 6|the banks' boat on dry ground
evening-2026-11-28|only|praised|8 8 7 9 8 9 8 7|the thermometer breaks the 6% line
evening-2026-11-29|only|loved|6 7 5 4 8 8 7 6|a jewelled bird, not the gap of the two figures
evening-2026-11-29-2|only|wrong|8 8 7 7 7 - 5 5|a taped price behind a locked door; the words were the fault
india-us-tariff-25-or-17|only|loved|7 4 3 5 6 10 8 4|the goods that pay, a bag anybody owns
market-top5-nov26|only|published|7 7 7 7 7 8 7 6|the city stops under its ceiling
postmarket-2026-11-27|only|praised|5 5 6 5 5 9 8 6|bull and bear, any falling day
sebi-draft-blind|a|passed over|6 5 4 5 6 8 7 4|snow on stamps
sebi-draft-blind|c|picked|8 8 9 9 7 - 7 5|a desk in ice, the relatives outside
india-eu-blind|a|picked|7 6 7 8 8 7 8 6|a walk that is not yet at the shore
india-eu-blind|c|passed over|5 4 6 6 6 - 6 5|a ladder to a window
karur-vysya-blind|a|passed over|6 6 6 7 6 8 9 4|a guard at a phone
karur-vysya-blind|c|picked|7 8 8 10 7 - 8 5|the phone's door is a pause sign
"""
GOOD, BAD = ("loved", "praised", "published", "codex+"), ("wrong", "codex-")


def rows():
    for line in SCORES.strip().splitlines():
        story, option, verdict, nums, says = line.split("|")
        axes = {k: None if x == "-" else int(x) for k, x in zip(A.WEIGHTS, nums.split())}
        t = A.total(axes)
        yield {"story": story, "option": option, "verdict": verdict, "axes": axes, "total": t, "decision": A.decide(axes, t), "says": says}


def pairs(R):
    out = []
    for s in dict.fromkeys(r["story"] for r in R):
        two = [r for r in R if r["story"] == s]
        if len(two) == 2 and (won := [r for r in two if r["verdict"] in ("picked", "loved", "wrong")]) and any(r["verdict"] == "passed over" for r in two):      # "wrong" was picked, then rated wrong
            lost = next(r for r in two if r is not won[0])
            out.append((s, won[0]["total"], lost["total"]))
    return out


def by_axis(R):
    """which single axis goes with Archit's choice: {axis: (chosen higher, chosen lower, level or not on both)}"""
    P, out = {s for s, *_ in pairs(R)}, {}
    for k in A.WEIGHTS:
        n = [0, 0, 0]
        for s in P:
            two = [r for r in R if r["story"] == s]
            won, lost = sorted(two, key=lambda r: r["verdict"] == "passed over")
            a, b = won["axes"][k], lost["axes"][k]
            n[2 if None in (a, b) or a == b else 0 if a > b else 1] += 1
        out[k] = n
    return out


def tally(R, first, buy, drop=()):
    def go(r):
        ax = {k: v for k, v in r["axes"].items() if k not in drop}
        got = {k: v for k, v in ax.items() if v is not None}
        t = 100 * sum(A.WEIGHTS[k] * v / 10 for k, v in got.items()) / sum(A.WEIGHTS[k] for k in got)
        return all(got[k] >= first for k in A.FIRST) and t >= buy
    G, B = [r for r in R if r["verdict"] in GOOD], [r for r in R if r["verdict"] in BAD]
    return {"first": first, "buy": buy, "good bought": sum(map(go, G)), "good": len(G), "bad bought": sum(map(go, B)), "bad": len(B), "all bought": sum(map(go, R)), "all": len(R)}


def self_scores():
    """the one score past covers gave themselves: the three-second test, out of 5, written by the maker into poster.json"""
    got = {}
    for f in glob.glob(str(ROOT / "studio/posters/*-cover/poster.json")):
        s = (json.loads(Path(f).read_text()).get("coverTest") or {}).get("score") if isinstance(json.loads(Path(f).read_text()).get("coverTest"), dict) else None
        if s is not None:
            got[Path(f).parent.name.removesuffix("-cover")] = str(s)
    return got


def main():
    R = list(rows())
    P, S = pairs(R), self_scores()
    grid = [tally(R, f, b) for f, b in ((7, 85), (7, 80), (7, 75), (6, 75), (6, 70), (5, 65), (5, 60))]
    axis = by_axis(R)
    first_option = sum(r["verdict"] in ("picked", "loved", "wrong") and r["option"] == "a" for r in R if r["story"] in {s for s, *_ in P})
    agree = sum(w > lost for _, w, lost in P)
    even = sum(w == lost for _, w, lost in P)
    res = {"label": "manual retrospective assessments, not blind, one scorer; no past post holds such scores", "stories": len({r["story"] for r in R}), "ideas": len(R), "rows": R, "limits": grid,
           "pairs": {"stories": len(P), "higher score won": agree, "level": even, "option a chosen": first_option, "by axis": axis, "rows": P},
           "self scores": {"covers": len(S), "gave themselves 5 of 5": sum(v == "5" for v in S.values()), "rated wrong and 5 of 5": [s for s in ("postmarket-2026-12-01", "evening-2026-11-29-2") if S.get(s) == "5"]}}
    out = HERE / "evidence/cover-assessment"
    out.mkdir(parents=True, exist_ok=True)
    (out / "results.json").write_text(json.dumps(res, indent=1, ensure_ascii=False) + "\n")
    c = lambda d: sum(r["decision"] == d for r in R)  # noqa: E731
    fr = [r for r in R if r["verdict"] in GOOD and r["decision"] != "eligible"]
    fa = [r for r in R if r["verdict"] in BAD and r["decision"] in ("eligible", "revise")]
    md = ["# Cover assessment on 35 past stories", "", "Scores: **manual retrospective assessments** by Claude on 31 December 2026, not blind, one scorer. Verdicts: Archit's ratings, taps and blind choice, and Codex's reviews. No model was called.", "",
          f"Ideas {len(R)}: eligible {c('eligible')}, revise {c('revise')}, rethink {c('rethink')}, reject {c('reject')}.", "",
          "| First two axes at least | Total at least | Covers with a good verdict it would buy | Covers with a bad verdict it would buy | Of all ideas |", "| --- | --- | --- | --- | --- |",
          *[f"| {g['first']} | {g['buy']} | {g['good bought']} of {g['good']} | {g['bad bought']} of {g['bad']} | {g['all bought']} of {g['all']} |" for g in grid], "",
          f"Pairs where Archit chose one of two: the higher total was chosen in {agree} of {len(P)}, level in {even}. Option a, the one made from a saved artwork, was chosen in {first_option} of {len(P)}, so every axis below also measures that.", "",
          "| Axis | Chosen cover scored higher | Lower | Level or does not apply |", "| --- | --- | --- | --- |", *[f"| {k} | {n[0]} | {n[1]} | {n[2]} |" for k, n in axis.items()], "",
          f"Self-scores: {res['self scores']['gave themselves 5 of 5']} of {len(S)} past covers gave themselves 5 of 5 on the three-second test.", "",
          "## Wrongly refused at 7 and 85 (good verdict, not eligible)", "", *[f"- {r['story']} {r['option']} ({r['verdict']}): {r['decision']}, {r['total']:g}. {r['says']}" for r in fr], "",
          "## Bad verdict, eligible or only sent to revision", "", *([f"- {r['story']} {r['option']} ({r['verdict']}): {r['decision']}, {r['total']:g}. {r['says']}" for r in fa] or ["none"]), "",
          "## Every idea", "", "| Story | Option | Verdict | " + " | ".join(A.WEIGHTS) + " | Total | Decision | What the picture adds or lacks |", "|" + " --- |" * (len(A.WEIGHTS) + 6),
          *[f"| {r['story']} | {r['option']} | {r['verdict']} | " + " | ".join("n/a" if v is None else str(v) for v in r["axes"].values()) + f" | {r['total']:g} | {r['decision']} | {r['says']} |" for r in R]]
    (out / "results.md").write_text("\n".join(md) + "\n")
    print("\n".join(md[:34 + len(fr) + len(fa)]))


if __name__ == "__main__":
    main()
