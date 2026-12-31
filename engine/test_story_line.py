"""Codex's COPY HOLD on the insurance trial (revision 10): E-683 to E-687. Offline, no model; the sentences are the article's own unless a test says otherwise"""
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import deal_words as W  # noqa: E402
import story_line as L  # noqa: E402

RBI = ("# Insurers hold ₹91,927 crore\n2026-12-30T18:38:54+05:30\n\nMore than 1 million claims were pending at the end of March, according to the Reserve Bank of India's (RBI) latest Financial Stability Report. "
       "General insurers have set aside ₹91,927 crore for these cases, known as third-party claims because somebody else asks for the money. ₹20,758 crore of the money is tied to pending claims older than five years. "
       "Pending grievances at state-run insurers were 6,808, down from 7,686 in March. Insurers have set aside an average of ₹15.9 lakh for each death claim. The four state-run insurers carry half of the pending claims and "
       "₹41,373 crore of the reserves, while 20 private insurers account for the remaining ₹50,554 crore. Claims pending for more than five years make up 25.8% of the reserves at state-run companies, compared with 20% at "
       "private insurers. Some cases were cleared in November, when insurers resolved 57,403 matters. Their motor claims rose to 110.3% of premium earned in FY26 from 93.2% in FY22.")
OTHER = "2026-12-29\n\nGarage owners in Pune said they have not been paid for repairs. Insurers paid claims worth ₹500 crore to farmers. Car sales grew 20% in the festive month."


def spec(*slides):
    return {"slides": [{"type": "cover", "title": "₹91,927 crore held for pending road accident claims"}, *slides, {"type": "end", "line": "Follow"}]}


def one(**s):
    return spec({"heading": "H", **s})


# ------------------------------------------------------------------ the reserve check is tied to its own sentence (E-683)
def test_an_unpaid_sentence_about_somebody_else_excuses_no_reserve():
    line = "Families have not received the money."
    assert W.stretched(one(dek=line), [RBI, OTHER])                                                     # two sources, words alone
    assert W.stretched(one(dek=line), [RBI + " Garage owners have not been paid."])                     # one source, another sentence
    assert not W.stretched(one(dek="Garage owners have not been paid for repairs."), [RBI, OTHER])
    assert not W.stretched(one(dek=line), [RBI + " The families have not received anything."])


def test_a_slide_is_held_against_the_article_its_fact_comes_from():
    pack, by = {"F01": {"sources": ["S01"]}, "F02": {"sources": ["S02"]}}, {"S01": RBI, "S02": OTHER}
    line = "Garage owners have not been paid for repairs."
    assert W.stretched(one(dek=line, cite="F01"), [RBI, OTHER], pack=pack, by=by)
    assert not W.stretched(one(dek=line, cite="F02"), [RBI, OTHER], pack=pack, by=by)


def test_a_percentage_that_means_two_things_is_read_by_its_slide():
    share = one(heading="Old claims at private insurers", block="rows", rows=[{"name": "Share of reserves at private insurers", "value": "20%"}])
    assert "five years" in W.stretched(share, [RBI, OTHER])[0][1]
    assert not W.stretched(one(heading="Car sales grew 20% in the festive month"), [RBI, OTHER])


@pytest.mark.parametrize("heading,wrong", [("₹20,758 crore is tied to claims older than five years", False), ("₹20,758 crore is tied to old claims", True)])
def test_these_needs_something_to_point_at(heading, wrong):
    got = W.stretched(one(heading=heading, copy=["These claims hold 25.8% of the reserves at state-run insurers."]), [RBI])
    assert bool(got) == wrong and (not wrong or "nothing above it" in got[0][1])


def test_a_payment_the_article_gives_may_be_told_beside_a_ratio():
    say = lambda x: W.stretched(one(heading="Motor claims reached 110.3% of premium", dek=x), [RBI, OTHER])  # noqa: E731
    assert not say("Insurers paid claims worth ₹500 crore to farmers.")
    assert say("They paid more than the premium.") and say("Insurers paid claims worth ₹900 crore to farmers.")


def test_what_stands_in_a_rows_third_cell_is_read_too():
    assert W.stretched(one(heading="Motor claims reached 110.3% of premium", block="rows", rows=[{"name": "Private", "value": "74%", "change": "Paid less than they earned"}]), [RBI])


# ------------------------------------------------------------------ what a figure is about (E-684)
def test_the_narrow_word_stays_with_the_narrow_figures_and_off_the_wide_one():
    kinds = lambda **s: [k for _, k, _ in L.scoped(one(**s), [RBI])]  # noqa: E731
    assert kinds(heading="A death claim has ₹15.9 lakh set aside") == ["narrow"]
    assert kinds(heading="A death claim has ₹15.9 lakh set aside", dek="It is a third-party claim.") == []
    assert kinds(heading="Motor claims reached 110.3% of premium") == []
    assert kinds(heading="Third-party claims reached 110.3% of premium") == ["wide"]
    assert kinds(heading="Motor claims reached 110.3% of premium", dek="This is all motor insurance, not only third-party claims.") == []
    assert L.scoped(one(heading="A death claim has ₹15.9 lakh set aside"), [OTHER]) == []
    assert L.whole_of(spec({"heading": "Motor claims reached 110.3% of premium"}, {"heading": "₹20,758 crore of third-party claims"}), [RBI])[0][0] == 2


@pytest.mark.parametrize("line,new", [("Insurers reserve ₹4.7 lakh for an injury claim.", "Insurers reserve ₹4.7 lakh for a third-party injury claim."),
                                      ("Four insurers carry half the pending motor claims", "Four insurers carry half the pending third-party motor claims"), ("Claims wait.", "Third-party claims wait.")])
def test_code_puts_the_narrow_word_in(line, new):
    assert L.narrow({"dek": line}, "third-party", "claims")[0][2] == new


def test_a_mended_line_is_taken_back_where_it_opens_a_fault():
    s = one(heading="₹41,373 crore is set aside", dek="They carry half the pending claims.")
    assert L.mend(s, [RBI], None, lambda n: ["too long"] if "third-party" in str(s) else []) == [] and "third-party" not in str(s)
    assert L.mend(s, [RBI], None, lambda n: []) and "third-party" in s["slides"][1]["dek"]


def test_a_share_under_a_headline_that_names_the_condition_is_mended_by_code():
    s = one(heading="₹20,758 crore is tied to claims pending over five years", dek="The third-party totals differ too.", block="rows", rows=[{"name": "Share of reserves at state-run companies", "value": "25.8%"}])
    assert W.stretched(s, [RBI]) and L.mend(s, [RBI], None, lambda n: []) and not W.stretched(s, [RBI])
    assert s["slides"][1]["rows"][0]["name"] == "These claims’ share of reserves at state-run companies"


# ------------------------------------------------------------------ dates, "the last count", resolved is not fewer (E-685)
def test_a_year_needs_evidence_and_a_month_of_another_year_needs_its_year():
    day = L.written(RBI)
    assert L.year_of("March", day, L.sentences([RBI])) == (2026, "counted back from the article's date") and L.year_of("November", day, L.sentences([RBI]))[0] == 2026
    count = "More than 1 million claims were pending at the end of March"
    assert not L.dated(one(dek=count + "."), [RBI]) and not L.dated(one(dek=count + " 2026."), [RBI])
    assert L.dated(one(dek=count + " 2025."), [RBI])
    older = RBI.replace("2026-12-30", "2026-02-10")
    assert "March 2025" in L.dated(one(dek=count + "."), [older])[0][1] and not L.dated(one(dek=count + " 2025."), [older])
    assert L.year_of("March", day, ["The claims are to be settled by March"]) == (None, "")               # to come: no year is guessed


def test_the_last_count_needs_an_article_that_says_so():
    assert L.dated(one(dek="The last full count of pending claims is older."), [RBI])
    assert not L.dated(one(dek="The last full count of pending claims is older."), [RBI + " The latest count of claims is from March."])


@pytest.mark.parametrize("line,wrong", [("Fewer claims are now pending after the drive.", True), ("The drive cut the backlog of tribunal claims.", True), ("Pending motor claims fell in November.", True),
                                        ("Pending grievances at state-run insurers fell from 7,686.", False), ("Insurers resolved 57,403 matters in November.", False), ("Watch whether pending claims fall.", False)])
def test_resolved_in_november_is_not_a_smaller_backlog(line, wrong):
    assert bool(L.fell(one(heading="Insurers resolved 57,403 matters in November", dek=line), [RBI])) == wrong


def test_slide_2_names_the_report():
    bare = one(heading="₹20,758 crore is tied to old claims", dek="The report suggests they stay open longest.")
    assert "Reserve Bank of India" in L.unnamed(bare, [RBI])[0][1] and not L.unnamed(bare, [OTHER])
    L.mend(bare, [RBI], None, lambda n: [])
    assert bare["slides"][1]["dek"].startswith("The Reserve Bank of India’s report suggests") and not L.unnamed(bare, [RBI])


# ------------------------------------------------------------------ the order and the ending (E-686)
FACTS = {"F01": "General insurers have set aside ₹91,927 crore against more than 1 million pending claims.", "F02": "Of the ₹91,927 crore, ₹20,758 crore is tied to claims pending for more than five years.",
         "F04": "An average of ₹15.9 lakh is set aside for each pending death claim.", "F05": "Four state-run insurers carry ₹41,373 crore of the reserves, 20 private insurers ₹50,554 crore.",
         "F06": "Private insurers set aside ₹10 lakh a pending claim, state-run ones ₹8.3 lakh.", "F07": "Motor claims rose to 110.3% of premium in FY26.", "F10": "Insurers resolved 57,403 matters in November."}
PACK = {k: {"text": v} for k, v in FACTS.items()}


def plan(*cites):
    names = ["HOOK", "LOCK-IN", "BODY 1", "BODY 1", "BODY 2", "BODY 2", "CLOSING", "CTA"]
    slides = [{"n": i, "component": names[i - 1], "cite": c, "heading": f"H{c}", "dek": f"What {c} says, in one line. Next comes {c}.", "openLine": f"Next comes {c}.", "pays": "x"} for i, c in enumerate(cites, 1)]
    slides[0]["heading"] = "₹91,927 crore set aside"
    return {"slides": slides, "structure": {"LOCK-IN": {"type": "contrast", "text": slides[1]["dek"]}, "REHOOK 1": "HF06", "CLOSING": "Watch pending claims in the next RBI report."}, "deep": {"dinnerNumber": {"text": "x", "slide": 2}}}


def test_the_saved_plan_goes_from_the_sum_to_its_parts():
    p = plan("F01", "F07", "F06", "F04", "F02", "F05", "F10", "F01")                                    # the order the planner gave on 31 December
    assert L.order(p["slides"], PACK) == [1, 5, 6, 3, 4, 2, 7, 8]
    new = L.reorder(p, [1, 5, 6, 3, 4, 2, 7, 8])
    assert [s["cite"] for s in new["slides"]] == ["F01", "F02", "F05", "F06", "F04", "F07", "F10", "F01"] and [s["n"] for s in new["slides"]] == list(range(1, 9))
    assert [s["component"] for s in new["slides"]] == [s["component"] for s in p["slides"]] and new["deep"]["dinnerNumber"]["slide"] == 6
    assert "Next comes F07" not in new["slides"][5]["dek"] and "Next comes F02" in new["slides"][1]["dek"]          # a line that led to another slide goes, one that still does stays
    assert L.order(new["slides"], PACK) is None


def test_no_other_story_is_reordered():
    assert L.order(plan("F01", "F07", "F06", "F04", "F06", "F04", "F10", "F01")["slides"], PACK) is None                          # nothing splits the sum
    p = plan("F01", "F07", "F06", "F04", "F02", "F05", "F10", "F01")
    p["slides"][0]["heading"] = "State-run insurers face pressure"
    assert L.order(p["slides"], PACK) is None                                                                                     # the cover is no sum
    assert L.order(plan("F01", "F02", "F01", "F04", "F07", "F05", "F10", "F01")["slides"], PACK) is None                          # the cover's fact has a slide of its own


def test_an_order_that_opens_a_fault_is_not_taken(monkeypatch):
    p = plan("F01", "F07", "F06", "F04", "F02", "F05", "F10", "F01")
    monkeypatch.setattr(L, "on", lambda slug: True)
    assert L.settle_order("x", p, PACK, lambda q: ["slide 2: no figure"] if q["slides"][1]["cite"] == "F02" else [])[0] is p
    assert L.settle_order("x", p, PACK, lambda q: [f"slide {next(s['n'] for s in q['slides'] if s['cite'] == 'F04')}: old fault"])[1]             # the same fault under a new number
    monkeypatch.setattr(L, "on", lambda slug: False)
    assert L.settle_order("x", p, PACK, lambda q: []) == (p, "")


def test_the_plans_own_ending_comes_back(monkeypatch):
    monkeypatch.setattr(L, "on", lambda slug: True)
    line = L.closing(plan("F01", "F07", "F06", "F04", "F02", "F05", "F10", "F01"))
    s = {**spec({"heading": "a"}, {"heading": "b"}, {"heading": "Insurers resolved 57,403 matters", "block": "bullets", "bullets": ["one", "two", "Tribunals handle compensation cases."]}), "closing": line}
    assert L.ending("x", s, lambda n: []) and s["slides"][3]["bullets"] == ["one", "two", line]
    assert L.ending("x", s, lambda n: []) == ""                                                                                   # it is there: nothing to do
    s["slides"][3]["bullets"] = ["one"]
    assert L.ending("x", s, lambda n: ["too long"] if line in s["slides"][3]["bullets"] else []) == "" and s["slides"][3]["bullets"] == ["one"]


def test_everything_is_off_with_its_switch(monkeypatch):
    s = one(heading="A death claim has ₹15.9 lakh set aside")
    monkeypatch.setattr(W, "articles", lambda slug: [RBI])
    monkeypatch.setattr(W, "by_source", lambda slug: {})
    monkeypatch.setattr(W, "on", lambda slug: False)
    assert W.stops("x", s, {}) == [] and W.problems("x", s, {}) == {} and W.unclear("x", s["slides"]) == {} and W.mend("x", s, {}, None, lambda n: []) == []
    monkeypatch.setattr(W, "on", lambda slug: True)
    assert any("third-party" in x for x in W.stops("x", s, {}))


# ------------------------------------------------------------------ what earlier pictures showed (E-687)
def test_a_gesture_seen_again_and_a_post_without_a_record_are_both_named(monkeypatch, tmp_path):
    import open_direction as D
    import sameness
    monkeypatch.setattr(sameness, "recent", lambda slug, n: ["p", "q", "r", "blank"])
    monkeypatch.setattr(sameness, "LEDGER", tmp_path / "s.json")
    (tmp_path / "s.json").write_text(json.dumps({"posts": {k: {"phrases": [x]} for k, x in (("p", "two hands loosening tape on a ledger"), ("q", "hand holding a model plane"), ("r", "overhead hands sharing rice"))}}))
    line = D.scenes_line("x")
    assert "hand (3 of 3)" in line and "No record of what blank showed" in line and "ledger (" not in line
