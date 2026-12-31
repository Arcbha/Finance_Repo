"""what kind of truth a line tells (E-694), a comparison read over the whole slide (E-695). Offline, no model.
The pairs in studio/benchmarks/creative-trial/evidence/generalisation were written from saved articles outside the 50 tuning posts and frozen before these rules were (first set) or were
corrected (second set); those whose article is in the repository run here"""
import hashlib
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))
SETS = ROOT / "studio/benchmarks/creative-trial/evidence/generalisation"
sys.path.append(str(SETS))
import cases  # noqa: E402
import cases2  # noqa: E402
import fact_pack  # noqa: E402
import status_words as Z  # noqa: E402
import story_line as L  # noqa: E402

MISSED = {("menutmp-jio", "forecast")}          # known: "cleared ₹8,800 crore" is a debt level elsewhere in the same article
ALARM = {("postmarket-2026-12-03-link", "deal")}          # known: the true line gives a figure of FY26 without its year


def held(line, src):
    h, d, *r = line
    s = {"heading": h, "dek": d, **({"block": "rows", "rows": r[0]} if r else {})}
    return [x for _, x in L.faults({"slides": [{"type": "cover", "title": "x"}, s, {"type": "end", "line": "Follow"}]}, [src])]


HERE = [c for c in [*cases.CASES, *cases2.CASES] if not c[1].startswith("trial:")]


def test_the_sets_are_the_frozen_ones():
    want = dict(reversed(x.split()) for x in (SETS / "frozen.txt").read_text().splitlines())
    for at, sha in want.items():
        assert hashlib.sha256((SETS / Path(at).name).read_bytes()).hexdigest() == sha


@pytest.mark.parametrize("kind,where,true,damaged", HERE, ids=[f"{c[1]}-{i}" for i, c in enumerate(HERE)])
def test_unseen_stories(kind, where, true, damaged):
    at = ROOT / "news/inbox" / where / "article.md"
    if not at.is_file():
        pytest.skip("article not here")
    src = fact_pack.unglued(re.sub(r"<!--.*?-->", "", at.read_text(), flags=re.S))
    assert bool(held(damaged, src)) == ((where, kind) not in MISSED)
    assert bool(held(true, src)) == ((where, kind) in ALARM)


FRAUD = ("2026-12-29\n\nBanks reported frauds involving ₹48,379 crore in FY26. Among frauds reported since April 2023, those that occurred in FY26 involved ₹8,562 crore. "
         "The government collected ₹1.81 trillion of long-term gains tax. Economists expect inflation to rise to 6.30% in December. The merger is subject to approvals from Sebi and shareholders. "
         "Alpha Mills plans to acquire Beta Yarn. The board approved the merger of Beta Yarn.")


@pytest.mark.parametrize("ok,bad", [
    ("Banks reported frauds of ₹48,379 crore in FY26.", "Frauds of ₹48,379 crore happened in FY26."),
    ("Long-term gains tax brought in ₹1.81 trillion.", "Investors made gains of ₹1.81 trillion."),
    ("Economists see inflation at 6.30%, and it may rise there.", "Inflation rose to 6.30%."),
    ("The merger still needs approval from Sebi.", "Sebi approved the merger."),
    ("Alpha Mills plans to acquire Beta Yarn.", "Alpha Mills has acquired Beta Yarn."),
    ("The board approved the merger.", "Shareholders approved the merger."),
])
def test_each_kind_in_small(ok, bad):
    look = lambda x: Z.faults({"slides": [{"type": "cover", "title": "x"}, {"heading": "H", "dek": x}]}, [FRAUD])  # noqa: E731
    assert look(bad) and not look(ok)


# ------------------------------------------------------------------ the comparison over the whole slide (E-695)
from test_story_line import RATIO as RBI  # noqa: E402


@pytest.mark.parametrize("s", [
    {"heading": "Private insurers set aside more per claim", "dek": "Yet state-run claims exceed premium"},
    {"heading": "H", "copy": ["Private insurers set aside more per claim.", "But state-run insurers' claims exceed premium."]},
    {"heading": "H", "rows": [{"name": "Set aside per claim, private insurers", "value": "₹10 lakh"}, {"name": "State-run claims against premium", "value": "110.3% of premium"}]},
])
def test_two_counts_set_against_each_other_anywhere_on_a_slide_are_held(s):
    assert L.scope([RBI])
    look = lambda s, src: L.joined({"slides": [{"type": "cover", "title": "x"}, s]}, src)  # noqa: E731
    assert look(s, [RBI])
    assert not look(s, ["2026-12-30\n\nRoad signs were changed in March."])          # judged by its own article


def test_a_full_comparison_and_two_plain_statements_pass():
    look = lambda s: L.joined({"slides": [{"type": "cover", "title": "x"}, s]}, [RBI])  # noqa: E731
    assert not look({"heading": "Private insurers set aside more per third-party claim", "dek": "Yet across all motor claims, state-run insurers exceeded premium in FY26."})
    assert not look({"heading": "₹10 lakh is set aside per third-party claim", "dek": "Tribunals decide these cases."})
    assert not look({"heading": "₹10 lakh is set aside per claim", "dek": "The report also covers premium. Claims exceeded premium in FY26."})


def test_a_carried_line_keeps_its_fact_through_a_new_wording():
    s = {"cite": "F10", "carried": [{"text": "The count at March-end: more than 1 million third-party claims.", "cite": "F01"}]}
    assert L.carried(s, "More than 1 million third-party claims were pending: the count at March-end.")["cite"] == "F01"
    assert L.carried(s, "Insurers resolved 57,403 matters in November.") is s
