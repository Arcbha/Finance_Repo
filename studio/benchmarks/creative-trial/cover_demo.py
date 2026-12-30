#!/usr/bin/env python3
"""Decision records as the creative call would leave them before a purchase. The saved orders are the engine's own (Yes Bank, 30 December); the ANSWERS ARE WRITTEN BY HAND to exercise
the code (simulated, no model was called). → evidence/cover-assessment/{decisions.json,decisions.md}"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "engine"))
import claims  # noqa: E402
import cover_assess as A  # noqa: E402

BOX = HERE / "parked/studio"
SLUG = "evening-2026-12-30-v2"


def answer(fact, scores, says, adds, alone, own, fits=(), changed="", evidence="", unsettled=True):
    ev = {k: evidence for k in A.WEIGHTS} if isinstance(evidence, str) else evidence
    axes = {}
    for k, s in zip(A.WEIGHTS, scores):
        axes[k] = ["n/a", "n/a", ev.get(k) or "documentary"] if s is None else [*(s if isinstance(s, tuple) else (s, s)), ev.get(k) or ev.get("all", "")]
    return {"fact": fact, "unsettled": unsettled, "says": says, "adds": adds, "alone": alone, "only_here": list(own), "also_fits": list(fits), "changed": changed, "axes": axes}


def order(idea, claim, dek, shows, relations, visible, never):
    return {"idea": idea, "claim": {"lines": claim}, "dek": {"lines": dek}, "art": {"order": {"shows": shows, "relations": relations, "visible": visible, "never": never}}}


def main():
    spec = json.loads((BOX / f"posters/{SLUG}-cover/cover-spec.json").read_text())
    a, c = spec["options"]
    facts = json.loads((BOX / f"carousels/{SLUG}/facts.json").read_text())["facts"]
    sources = {p.stem: p.read_text() for p in (BOX / f"carousels/{SLUG}/sources").glob("*.md")}
    pack = {r["id"]: r for r in claims.keep_condition(facts, sources) if r.get("status") == "OK"}
    keys = {"id": "new", **order("The bank's own door key lies on a tray, held under glass that three locks keep shut: control is agreed by the board, not handed over",
                                 ["Yes Bank stock", "closes *below*", "deal price"], ["The board approved a 62% stake.", "Regulators and shareholders must still agree."],
                                 "One large bank door key for Yes Bank control lies on a tray between two people at a counter. A glass lid covers it, closed by two clasps",
                                 ["two clasps, both closed", "each person's hand rests on the counter on their own side"], ["the key under the lid", "both closed clasps"],
                                 [{"implies": "control has passed", "so": "no hand touches the key and the lid is shut"}])}
    air = {"id": "photo", **order("One long runway, open and empty", ["18 of 97 airports", "have *no* scheduled flights"], ["Built under the UDAN scheme."],
                                  "An airport runway photographed from the threshold, fully lit, no aircraft and no scheduled flights", ["the runway runs from the foot of the frame to the horizon"], ["the empty runway"],
                                  [{"implies": "the airport is closed for good", "so": "lights are on"}])}
    apack = {"F01": {"id": "F01", "status": "OK", "text": "Of the 97 airports developed under UDAN, 18 have no scheduled flights."}}
    fact = "F04"
    hand = "the bar and the fingertips with marigold between them"
    cases = [
        ("Yes Bank a, the maker praises itself", a, pack, answer(fact, [9, 9, 9, 10, 9, 9, 9, 8], "closed below the deal price", "she has not reached the bar", "somebody reaches for a bar", ["a woman reaching up"], evidence=hand)),
        ("Yes Bank a, answered honestly", a, pack, answer(fact, [7, (5, 5), 7, 9, 6, 8, 9, 4], "closed below the deal price", "how little was missing, and that the effort was upward", "somebody just misses a price or bar", ["a level bar"],
                                                         ["any index stopping under a record", "any bid that falls short"], evidence=hand)),
        ("Yes Bank c, as bought", c, pack, answer("F01", [6, 5, 6, 6, 7, None, 6, 6], "the board approved a stake increase to 62%", "most of it is covered, the ends are untied", "a wrapped box", ["the violet silk"], ["any takeover"], evidence={"all": "the silk over most of the box", "reference": "own idea"})),
        ("Yes Bank, control that is agreed and not handed over (a new idea, not drawn)", keys, pack, answer("F01", [(7, 8), (6, 8), (7, 8), (6, 7), 7, None, (6, 7), 5], "the board approved a stake increase to 62%, a proposal",
                                                         "control sits in reach of both and in the hands of neither", "a key two people may not touch yet, a bank control waiting", ["a bank door key for control under a closed lid"],
                                                         changed="the lid got two clasps and both hands stay off the key", evidence={"all": "the key under the lid with both clasps closed", "reference": "own idea"})),
        ("Counterexample: a plain photograph, no metaphor, nothing borrowed", air, apack, answer("F01", [9, 9, None, 9, 8, None, 9, 6], "18 of 97 airports have no scheduled flights", "how complete the thing that is not used is", "an airport with no flights",
                                                         ["the lit airport runway with no aircraft"], evidence={"all": "the lit runway to the horizon, no aircraft", "metaphor": "documentary", "reference": "own idea"}, unsettled=False)),
        ("A score missing", c, pack, answer("F01", [8, 8, 8, "high", 8, None, 8, 8], "x", "y", "z", ["the silk"], evidence={"all": hand, "reference": "own idea"})),
    ]
    rows = [{"case": name, **A.judge(o, ans, p, {ans["fact"]})} for name, o, p, ans in cases]
    out = HERE / "evidence/cover-assessment"
    (out / "decisions.json").write_text(json.dumps({"label": "simulated: answers written by hand, no model called", "records": rows}, indent=1, ensure_ascii=False) + "\n")
    md = ["# Decision records before a purchase", "", "**Simulated**: the Yes Bank orders are the engine's own of 30 December; every answer below was written by hand to exercise the code. No model was called.", "",
          "| Case | It said | Used | Decision | Why it was lowered |", "| --- | --- | --- | --- | --- |"]
    for r in rows:
        t = r.get("totals") or {}
        low = "; ".join(r["notes"]) if r["decision"] == "unscored" else "; ".join(f"{k}: {v['lowered']}" for k, v in r["axes"].items() if v.get("lowered")) or "; ".join(r["notes"]) or "nothing"
        md.append(f"| {r['case']} | {t.get('after', '')} | {t.get('used', '')} | **{r['decision']}** | {low} |")
    for r in rows:
        md += ["", f"## {r['case']}", "", f"- Central fact {r['fact']}: {r.get('fact_text', '')}", f"- What the picture adds: {r['adds']}", f"- Without its words: {r.get('alone', '')}", f"- Fits elsewhere: {', '.join(r.get('also_fits') or []) or 'none named'}"]
    (out / "decisions.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
