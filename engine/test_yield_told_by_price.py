"""E-402: a yield is explained by what it does to the bond's price, in the words two reviews of one slide wrote (postmarket-2026-12-16-v2)."""
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import edition  # noqa: E402
import editorial  # noqa: E402
import repair_round  # noqa: E402


def slide(dek):
    return [{"type": "cover", "heading": "Markets fall"}, {"heading": "Bondholders lose value as yields rise", "dek": dek, "block": "para"}, {"type": "end"}]


def faults(dek):
    s = slide(dek)
    return [t for _, t in edition.unexplained(s) if "ield" in t] + editorial.jargon_issues([(1, "Markets fall"), (2, s[1]["heading"]), (2, dek), (3, "Follow")])


@pytest.mark.parametrize("dek", ["This bond is a loan to India's government. Its price falls when yields rise.", "A bond is a loan. Bond prices fall when yields rise.",
                                 "This bond is a loan to India's government, repaid in 2036. Higher yields mean lower prices."])
def test_what_a_yield_does_to_the_price_explains_it(dek):
    assert faults(dek) == []


def test_a_move_alone_explains_nothing():
    assert faults("A bond is a loan. Its yield rose 0.02 percentage points.") and faults("A bond is a loan. Prices fell as traders sold.")


def test_a_point_the_desk_asked_for_is_not_dropped_again(tmp_path):
    line = "Oil and US bond yields rebounded, ending recent bond gains."
    look = lambda *p: (tmp_path / "steps.jsonl").write_text(json.dumps({"step": "review", "problems": list(p)}) + "\n")  # noqa: E731
    look("desk: slide 4: Add that oil and US bond yields rose, and explain what 2036 means.")
    assert repair_round.asked_before(tmp_path, 4, line) and not repair_round.asked_before(tmp_path, 5, line)
    look("desk: slide 4: Shorten the bond line about yields.", "slide 4: ‘Oil and US bond yields’ — say that it is unclear")
    assert not repair_round.asked_before(tmp_path, 4, line)
