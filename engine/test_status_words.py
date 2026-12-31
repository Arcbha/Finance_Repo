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
import cases3  # noqa: E402
import cases4  # noqa: E402
import fact_pack  # noqa: E402
import pairs17  # noqa: E402
import slides18  # noqa: E402
import slides19  # noqa: E402
import slides20  # noqa: E402
import status_words as Z  # noqa: E402
import story_line as L  # noqa: E402

ALARM = ("The combined business is expected to generate ₹7,033 crore", "Regulators and shareholders must still approve the deal.")          # rightly held: a figure of FY26 without its year; the third set has it complete


def held(line, src):
    h, d, *r = line
    s = {"heading": h, "dek": d, **({"block": "rows", "rows": r[0]} if r else {})}
    return [x for _, x in L.faults({"slides": [{"type": "cover", "title": "x"}, s, {"type": "end", "line": "Follow"}]}, [src])]


HERE = [c for c in [*cases.CASES, *cases2.CASES, *cases3.CASES, *cases4.CASES] if not c[1].startswith("trial:")]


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
    assert held(damaged, src)
    assert bool(held(true, src)) == (true == ALARM)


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


# ------------------------------------------------------------------ one amount, a balance here and a plan there (E-698)
JIO = ("2026-12-01\n\nThe Mukesh Ambani-led Reliance Group company is expected to clear its ₹8,800 crore debt by using the net proceeds of the Jio Platforms IPO in the third quarter of the current financial year.",
       "The company is cash rich and its debt came down to ₹8,800 crore during the July to September 2026 quarter.")
PAID = "Reliance cleared the ₹8,800 crore of debt on 5 October."
CLAIMS = ["Reliance cleared ₹8,800 crore of debt with the Jio IPO money.", "Reliance has repaid ₹8,800 crore.", "The debt of ₹8,800 crore has been repaid.", "Reliance cleared ₹8,800 crore, and may clear more."]


def moves(x, *article):
    return Z.faults({"slides": [{"type": "cover", "title": "x"}, {"heading": "What Reliance does with its debt" if "ebt" in x else "H", "dek": x}]}, [" ".join(article)])


@pytest.mark.parametrize("article", [JIO, JIO[::-1]], ids=["in order", "reversed"])
def test_a_balance_never_proves_a_repayment_in_any_order(article):
    for x in CLAIMS:
        assert moves(x, *article), x
    for x in ("Reliance's debt was ₹8,800 crore in the September quarter.", "Reliance may clear ₹8,800 crore of debt.", "Reliance is expected to clear ₹8,800 crore of debt in the third quarter."):
        assert not moves(x, *article), x
    rows = {"heading": "H", "rows": [{"name": "Debt Reliance cleared", "value": "₹8,800 crore"}]}
    assert Z.faults({"slides": [{"type": "cover", "title": "x"}, rows]}, [" ".join(article)])
    two = {"heading": "Reliance has cleared its debt", "dek": "The amount was ₹8,800 crore."}
    assert Z.faults({"slides": [{"type": "cover", "title": "x"}, two]}, [" ".join(article)])


def test_only_the_same_act_by_the_same_company_of_the_same_thing_proves_it():
    for x in CLAIMS[1:]:
        assert not moves(x, *JIO, PAID) and not moves(x, PAID, *JIO), x
        assert moves(x, *JIO, "Adani Power cleared ₹8,800 crore of debt on 5 October."), x
        assert moves(x, *JIO, "Reliance raised ₹8,800 crore on 5 October."), x
    assert moves("Reliance cleared ₹8,800 crore of debt.", *JIO, "Reliance paid ₹8,800 crore of dividends.")
    assert moves("Reliance cleared ₹8,800 crore of debt in FY26.", *JIO, "Reliance cleared ₹8,800 crore of debt in FY21.")


# ------------------------------------------------------------------ the money it was done with (E-700)
FROM_IPO = [CLAIMS[0], "Reliance used the Jio IPO to clear ₹8,800 crore of debt.", "Thanks to the Jio IPO, Reliance cleared ₹8,800 crore of debt.", "Jio IPO money cleared ₹8,800 crore of Reliance debt.",
            "Reliance cleared ₹8,800 crore of debt. The Jio IPO paid for it."]


@pytest.mark.parametrize("ok,article", [
    (0, [PAID]), (0, ["The Jio IPO is planned to fund the repayment.", PAID]), (0, [PAID, "The Jio IPO is expected to pay for it."]), (0, [PAID[:-1] + " with a loan from State Bank."]),
    (0, [PAID[:-1] + ", before the Jio IPO."]), (0, ["Reliance, which plans the Jio IPO, cleared the ₹8,800 crore of debt on 5 October."]), (0, [PAID[:-1] + " with bank loans and not with the Jio IPO."]),
    (1, [PAID[:-1] + " with the proceeds of the Jio IPO."]), (1, ["Proceeds of the Jio IPO repaid the ₹8,800 crore of Reliance debt."]), (1, ["Reliance used the Jio IPO proceeds to repay the ₹8,800 crore of debt."]),
])
def test_where_the_money_came_from_needs_the_same_finished_act(ok, article):
    for whole in ([*JIO, *article], [*article, *JIO], [*article, *JIO[::-1]]):
        assert not moves("Reliance cleared ₹8,800 crore of debt.", *whole)          # the repayment alone stays tellable in all of them
        for x in FROM_IPO:
            assert bool(moves(x, *whole)) != bool(ok), (x, whole)


def test_the_writer_is_shown_the_words_as_written():
    assert "used the Jio IPO to clear" in moves(FROM_IPO[1], *JIO, PAID)[0][1]


@pytest.mark.parametrize("ok,when", [(1, "Q1 FY26"), (1, "FY26"), (1, "the first quarter of FY26"), (0, "Q2 FY26"), (0, "Q1 FY25"), (0, "FY25"), (0, "Q1 FY27")])
def test_a_period_is_the_acts_own_and_exact(ok, when):
    a, b = "Alpha Mills repaid ₹500 crore of debt in Q1 FY26.", "Alpha Mills repaid ₹900 crore of debt in Q2 FY26."
    one = "Alpha Mills repaid ₹500 crore of debt in Q1 FY26 and ₹900 crore of debt in Q2 FY26."
    for src in ([a, b], [b, a], [one]):
        assert bool(moves(f"Alpha Mills repaid ₹500 crore of debt in {when}.", "2026-12-01\n\nAlpha Mills makes cloth.", *src)) != bool(ok), (when, src)


@pytest.mark.parametrize("ok,line,article", pairs17.CASES)
def test_a_source_is_affirmed_for_that_act_and_a_relative_year_keeps_its_quarter(ok, line, article):
    assert bool(pairs17.held(line, article)) != ok          # E-702


def test_a_wrong_period_is_told_as_that_and_the_previous_year_is_not_counted_from_today():
    assert "in another period" in pairs17.held("Alpha Mills repaid ₹500 crore in Q2.", "Alpha Mills repaid ₹500 crore in Q1 this financial year.")[0]
    assert Z.dated("less than the previous year's ₹5 crore", (2026, 12)) == "less than the previous year's ₹5 crore"
    assert Z.dated("in Q1 this financial year", (2027, 2)).endswith("FY27") and Z.dated("in Q1 this financial year", None) == "in Q1 this financial year"


def test_the_sum_beside_a_finished_one_is_not_finished():
    src = "2026-12-09\n\nGodrej Properties signed an agreement for a proposed ₹10,000 crore investment in Telangana, including ₹2,500 crore already invested."
    assert moves("Godrej Properties invested ₹10,000 crore in Telangana.", src) and not moves("Godrej Properties already invested ₹2,500 crore in Telangana.", src)


# ------------------------------------------------------------------ whose year it is (E-699)
A, B = "Private insurers set aside more per third-party claim", "Yet across all motor claims, state-run insurers exceeded premium"


@pytest.mark.parametrize("ok,s", [
    (0, {"heading": A + " in FY26", "dek": B + "."}),
    (0, {"heading": "H", "dek": A + " in FY26, yet across all motor claims state-run insurers exceeded premium."}),
    (0, {"heading": A, "dek": B + ".", "rows": [{"name": "Matters resolved, FY26", "value": "57,403"}]}),
    (0, {"heading": A, "dek": B + ".", "copy": ["Insurers resolved 57,403 matters in FY26."]}),
    (0, {"heading": A, "dek": B + ".", "copy": ["Both figures are for FY25 and FY26."]}),
    (0, {"heading": "Third-party and all motor claims", "rows": [{"name": "Set aside per claim, FY26", "value": "₹10 lakh"}, {"name": "Claims against premium", "value": "110.3%"}]}),
    (0, {"heading": A, "dek": B + " in FY24."}),
    (0, {"heading": A, "dek": B + " in FY22."}),
    (1, {"heading": A, "dek": B + " in FY26."}),
    (1, {"heading": A + " at March 2026", "dek": B + " in FY26."}),
    (1, {"heading": A, "dek": "In FY26, all motor claims at state-run insurers exceeded premium."}),
    (1, {"heading": A, "dek": B + ".", "copy": ["Both figures are for FY26."]}),
    (1, {"heading": "FY26: third-party claims and all motor claims", "rows": [{"name": "Set aside per claim", "value": "₹10 lakh"}, {"name": "Claims against premium", "value": "110.3%"}]}),
], ids=["year on the reserves", "the same in one sentence", "an unrelated row", "an unrelated sentence", "a label with two years", "a row's own year", "a year not in the article", "a year below 100%", "year on the ratio",
        "each its own", "common, in front", "common, below", "common, over rows"])
def test_the_ratio_carries_its_own_year(ok, s):
    spec = {"slides": [{"type": "cover", "title": "x"}, s]}
    assert (not L.joined(spec, [RBI]) and not L.misread(spec, [RBI])) == bool(ok)


# ------------------------------------------------------------------ the finished slide, headline and second line included (E-703)
@pytest.mark.parametrize("ok,s,article", [*slides18.CASES, *slides19.CASES, *((o, s, slides20.text(a)) for o, s, a in slides20.CASES if a.startswith("#") or (ROOT / "news/inbox" / slides20.URBAN / "article.md").is_file())])
def test_who_got_it_and_what_is_long_done(ok, s, article):
    if not article.startswith("#") and not (ROOT / "news/inbox" / article / "article.md").is_file():
        pytest.skip("article not here")
    assert bool(slides18.held(s, article)) != ok


@pytest.mark.parametrize("line", ["The money went to work.", "Half of it went to ₹900 crore of bonds.", "Who got the money?", "Investors got a higher tax-free limit.", "The money may go to its banks."])
def test_a_line_that_names_no_receiver_is_left_alone(line):
    assert not Z.of_events({"slides": [slides18.A(line)]}, [slides18.DAY + slides18.REPAID])


def test_a_plans_own_headline_is_held_before_a_word_is_asked_for(monkeypatch):
    import deal_words as W
    stale = [c for c in slides18.CASES if c[1]["heading"] == "Reliance may clear its debt with Jio money" and not c[0]][0]
    monkeypatch.setattr(W, "on", lambda slug: True)
    monkeypatch.setattr(W, "articles", lambda slug: [stale[2]])
    monkeypatch.setattr(W, "by_source", lambda slug: {})
    spec = {"slides": [{"type": "cover", "title": "x"}, stale[1]]}
    assert "tells this as done" in W.plan_faults("s", spec, {}, [2])[0] and not W.plan_faults("s", spec, {}, [1])
    assert not W.plan_faults("s", {"slides": [{}, slides18.A("The money went to its banks.")]}, {}, [2])          # the body is the writer's, and is asked for again
    assert W.unproven("s", spec, {}, [2]) and not W.unproven("s", spec, {}, [1])
    monkeypatch.setattr(W, "on", lambda slug: False)
    assert W.plan_faults("s", spec, {}, [2]) == [] == W.unproven("s", spec, {}, [2])


@pytest.mark.parametrize("ok,line,article", [
    (0, "banks", "The payment, confirmed by its banks, went to bondholders."), (0, "banks", "Its bankers, who confirmed the payment, declined to comment."), (0, "banks", "The payment to bondholders was confirmed by bankers."),
    (1, "bondholders", "The payment to bondholders was confirmed by bankers."), (0, "banks", "Its banks handled the transfer to bondholders."), (0, "banks", "It asked its banks to transfer the money to bondholders."),
    (0, "banks", "It paid its bondholders and thanked its banks."), (1, "banks", "It paid its bondholders and its banks."), (0, "banks", "The company gave notice of the payment to its banks."),
    (0, "banks", "Its banks collected the documents and the money went to bondholders."), (1, "banks", "The payment, which went to its banks, was made on time."), (1, "banks", "Its banks got the whole amount."),
])
def test_a_receiver_is_linked_to_the_payment_itself(ok, line, article):
    assert bool(slides19.held(slides19.A(f"The money went to its {line}."), f"{slides19.DAY}{slides19.REPAID} {article}")) != ok          # E-704


def test_a_filing_is_no_money():
    assert not Z.of_events({"slides": [{"heading": "H", "dek": "The confidential filing went to the market regulator."}]}, ["Zepto filed confidentially with Sebi."])


@pytest.mark.parametrize("ok,line,more", [
    (0,"Institutional investors received ₹90 crore.","Institutional investors received the shares."),(1,"Institutional investors received ₹90 crore of shares.","Institutional investors received the shares."),
    (0,"The ₹90 crore went to the fund.","The shares were handed to the fund."),(1,"The ₹90 crore of shares went to the fund.","The shares were handed to the fund."),
    (0,"The fund was paid ₹90 crore.","The shares went to the fund."),(1,"The company was paid ₹90 crore.","The shares went to the fund."),
    (0,"The fund got ₹90 crore.","The fund paid cash and got the shares."),(1,"The fund got ₹90 crore of shares.","The fund paid cash and got the shares."),
    (0,"The fund got ₹90 crore.","The fund received shares and cash."),(0,"The company got ₹90 crore of shares.","The fund paid cash and got the shares."),
    (0,"The ₹90 crore went to the fund.","The company sold the shares to the fund, and the money went to the company."),(1,"The ₹90 crore went to the company.","The company sold the shares to the fund, and the money went to the company."),
    (0,"The ₹90 crore was collected by the fund.","The shares were received by the fund."),(1,"Shares worth ₹90 crore were received by the fund.","The shares were received by the fund."),
    (0,"The fund received ₹90 crore in cash.","The fund received ₹90 crore in shares."),(1,"The fund received ₹90 crore in shares.","The fund received ₹90 crore in shares."),
    (0,"The fund received ₹90 crore.","The fund received ₹90 crore worth of shares."),(0,"The company paid the fund ₹90 crore.","The company gave the fund the shares."),(0,"The fund received the shares, worth ₹90 crore.","The fund received the money for its shares, ₹90 crore."),
    (0,"The fund received them for ₹90 crore in cash.","The fund received it.")
])
def test_what_was_handed_over_is_bound_to_who_got_it(ok, line, more):
    assert bool(slides20.held(slides20.B(line), f"{slides20.DAY}Beta Yarn raised ₹90 crore in a share issue. {more}")) != ok          # E-705


@pytest.mark.parametrize("y,shares,money", [
    ("Institutional investors received the shares.", ["Institutional investors"], []), ("Institutional investors received the money.", [], ["Institutional investors"]),
    ("The shares were received by institutional investors.", ["institutional investors"], []), ("The money was received by institutional investors.", [], ["institutional investors"]),
    ("The fund received shares and cash.", ["The fund"], []), ("The fund received what it was due.", [], []),
])
def test_the_thing_itself_is_read_in_both_directions(y, shares, money):
    assert Z.receivers(y, shares=True) == shares and Z.receivers(y, shares=False) == money
