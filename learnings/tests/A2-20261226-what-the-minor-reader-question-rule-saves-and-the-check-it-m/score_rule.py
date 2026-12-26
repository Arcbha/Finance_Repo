#!/usr/bin/env python3
"""Score any rule for a minor reader question on 159 real questions of saved paid reviews, labelled by hand.

  python3 score_rule.py                 the code-only reading in minor_words.py
  python3 score_rule.py module:function a function (line, why) -> True when the question may stay open

A serious question let through is an error. A minor one that blocks only costs a look."""
import importlib
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "benchmarks"), "engine"]


def main(name="minor_words:minor"):
    module, function = name.split(":")
    rule = getattr(importlib.import_module(module), function)
    rows = json.loads((HERE / "labelled_questions.json").read_text())
    wrong = 0
    for desk in ("PASS", "FIX"):
        part = [r for r in rows if r["desk"] == desk]
        let = [r for r in part if rule(r["line"], r["why"])]
        bad = [r for r in let if r["label"] != "minor"]
        wrong += len(bad)
        print(f"desk {desk}: {len(part)} questions, {sum(r['label'] == 'minor' for r in part)} minor; let through {len(let)}, of them not minor {len(bad)}")
        for r in bad:
            print(f"   {r['slug']} slide {r['slide']}: {r['line'][:80]} — {r['why'][:140]}")
    return wrong


if __name__ == "__main__":
    main(*sys.argv[1:2])
