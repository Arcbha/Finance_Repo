"""what stopped stories 3, 4 and 5 of the five fresh builds of 27 December 2026 (E-598 to E-601)"""
import creative_director
import cover_build
import fact_pack
import poster
import sameness
import slide_build

GLUED = """# Dividend payers: 3 stocks that never missed a payout - Alpha, Beta Technologies, Gamma

Alpha, Beta Technologies and Gamma never missed a dividend. The share price trend of each is below. BetaTech and Gamma pay twice.

AlphaAlpha shares closed 0.88% lower at ₹2472 per share on Thursday. The IT stock has declined 25.5% in one year.

BetaTech dividend, share price trendShares of BetaTech closed 2.27% lower at ₹1392 per share. The IT services stock has declined 16.89% in one year.
"""


def state(text):
    return fact_pack.check([{"id": "F01", "text": text, "sources": ["S01"]}], {"S01": fact_pack.unglued(GLUED)}, single_source=True, dates=True)[0]["status"]


def test_a_sub_heading_lets_go_of_the_sentence_behind_it():
    text = fact_pack.unglued(GLUED)
    assert "Alpha. Alpha shares closed" in text and "trend. Shares of BetaTech" in text
    assert fact_pack.unglued("SpiceJet and HCLTech rose. Spice and Jet are words, HCLTech and SpiceJet are names.").count(". ") == 1


def test_the_figures_behind_a_sub_heading_are_the_company_s():
    assert state("Alpha shares closed 0.88% lower at ₹2472 per share, down 25.5% in one year.") == "OK"
    assert state("Beta Technologies shares closed 2.27% lower at ₹1392 per share, down 16.89% in one year.") == "OK"
    for wrong in ("Alpha shares closed 2.27% lower at ₹1392 per share.", "Beta Technologies shares closed 0.88% lower at ₹2472 per share.",
                  "Gamma shares closed 0.88% lower at ₹2472 per share."):
        assert state(wrong) != "OK", wrong


def test_a_slide_is_put_together_from_answers_that_each_failed():
    s = {"block": "para", "heading": "Markets expect a January hike", "dek": "x", "copy": ["y"]}
    said = [{"dek": "The central bank sets interest rates.", "copy": ["A quarter-point hike means 0.25 points. New borrowing can then cost more."]},
            {"dek": "Higher rates cost companies more.", "copy": ["Watch whether the bank delivers the increase."]}]
    faults = lambda: ["0.25 is not in the facts"] if "0.25" in s["copy"][0] else ["explain the bank"] if "central" not in s["dek"] else []  # noqa: E731
    assert slide_build.from_answers(s, said, faults, lambda: [])
    assert s["dek"] == "The central bank sets interest rates." and s["copy"] == ["Watch whether the bank delivers the increase."]


def test_a_sentence_never_loses_what_it_points_at_or_its_limit():
    ways = slide_build.whole_parts("Shares fell. It was the third fall. The company did not say why.")
    assert "It was the third fall. The company did not say why." not in ways
    assert all("did not say why" in w for w in ways)


def test_nothing_changes_when_no_mix_passes():
    s = {"block": "para", "heading": "H", "dek": "One.", "copy": ["Two."], "lockedCopy": {"dek": "One."}}
    assert not slide_build.from_answers(s, [{"dek": "Three.", "copy": ["Four."]}], lambda: ["no"], lambda: [])
    assert s["dek"] == "One." and s["copy"] == ["Two."]


def test_the_free_check_measures_the_headline_as_the_paid_gate_does():
    o = {"id": "c", "label": {"text": "27 December", "x": 60, "y": 150, "size": 28, "w": 352},
         "claim": {"lines": ["SpiceJet", "*seeks* up to", "₹55 billion"], "x": 60, "y": 216, "w": 960, "size": 140, "ink": "type", "emph": "accent"}}
    color = {"base": "#FFFFFF", "type": "#111111", "type_soft": "#444444", "accent": "#7A0F4B"}
    if not (left := cover_build.preflight({"options": [o]}, color)):
        import pytest
        pytest.skip("no browser")
    assert any("claim sets" in x and "over 32%" in x for x in left)
    cover_build.preflight({"options": [o]}, color, fit=True)
    assert o["claim"]["size"] * 3.21 <= 1350 * 0.32
    assert "0.32" in open(poster.__file__).read()


def test_the_cover_director_is_told_what_the_review_refuses(monkeypatch):
    monkeypatch.setattr(sameness, "resting", lambda slug: {"E1": ["a", "b"], "E2": ["a", "b"]})
    monkeypatch.setattr(sameness, "ledger", lambda: {"elements": {"E1": {"name": "date plate over a headline at the foot"}, "E2": {"name": "follow slide with logo"}}})
    told = creative_director.resting_words("any")
    assert "date plate over a headline at the foot" in told and "follow slide" not in told
