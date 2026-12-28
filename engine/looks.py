#!/usr/bin/env python3
"""engine/looks.py — looks that worked, offered again when a story suits them (offline; nothing in production calls it).

A cover is judged on two things that never cancel each other: how good the picture is (`art`) and whether it tells this story (`fit`).
studio/artwork/looks.json keeps the way of making of every picture whose art was rated high, also when its story was the wrong one.
offer() names at most one, only when two confirmed facts, or the first, speak of what the look is for. It lends the how, never the
people, props or words of the old cover."""
import json
import re
from pathlib import Path

LOOKS = Path(__file__).resolve().parents[1] / "studio/artwork/looks.json"


def looks(path=None):
    p = Path(path or LOOKS)
    return json.loads(p.read_text())["looks"] if p.exists() else []


def offer(facts, resting=(), rows=None):
    """facts: the texts of the confirmed facts · resting: ids of looks shown on the last covers → the look or None"""
    best = None
    for row in looks() if rows is None else rows:
        hits = [i for i, t in enumerate(facts) if re.search(rf"\b(?:{row['words']})\b", t, re.I)]
        strength = len(hits) + (2 if 0 in hits else 0)
        if row["id"] not in resting and row["art"] in ("excellent", "good") and strength >= 2 and (best is None or strength > best[0]):
            best = (strength, row)
    return best and best[1]


def line(row):
    return f"A LOOK THAT WORKED (for {row['for']}; use how it is made or leave it, never its old subject): {row['how']}"
