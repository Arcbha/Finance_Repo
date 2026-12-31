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
    assert not any("“third-party”" in x for x in L.mend(s, [RBI], None, lambda n: ["too long"] if "third-party" in str(s) else [])) and "third-party" not in str(s)
    assert L.mend(s, [RBI], None, lambda n: []) and "third-party" in s["slides"][1]["dek"]


def test_a_share_under_a_headline_that_names_the_condition_is_mended_by_code():
    s = one(heading="₹20,758 crore is tied to claims pending over five years", dek="The third-party totals differ too.", block="rows", rows=[{"name": "Share of reserves at state-run companies", "value": "25.8%"}])
    assert W.stretched(s, [RBI]) and L.mend(s, [RBI], None, lambda n: []) and not W.stretched(s, [RBI])
    assert s["slides"][1]["rows"][0]["name"] == "These claims’ share of reserves at state-run companies"


# ------------------------------------------------------------------ dates, "the last count", resolved is not fewer (E-685)
def test_a_year_needs_evidence_and_a_month_of_another_year_needs_its_year():
    day, near = L.written(RBI), lambda m: [(x, L.written(RBI)) for x in L.sentences([RBI]) if m in x]
    assert L.year_of("March", near("March")) == (2026, "inferred") and L.year_of("November", near("November")) == (2026, "inferred")
    count = "More than 1 million claims were pending at the end of March"
    assert not L.dated(one(dek=count + "."), [RBI]) and not L.dated(one(dek=count + " 2026."), [RBI])
    assert L.dated(one(dek=count + " 2025."), [RBI])
    older = RBI.replace("2026-12-30", "2026-02-10")
    assert "March 2025" in L.dated(one(dek=count + "."), [older])[0][1] and not L.dated(one(dek=count + " 2025."), [older])
    assert L.year_of("March", [("The claims are to be settled by March", day)]) == (None, "")               # to come: no year is guessed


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


# ------------------------------------------------------------------ year, measure, comparator and source stay with the figure (E-688)
RATIO = RBI.replace("from 93.2% in FY22.", "from 93.2% in FY22, while the ratio at private general insurers remained at about 74%.")
CLEAN = {"heading": "State-run insurers' motor claims reached 110.3% of premium in FY26", "dek": "The Reserve Bank of India's report counts all motor claims here, not only third-party ones.", "block": "rows",
         "rows": [{"name": "State-run insurers, FY22", "value": "93.2%"}, {"name": "Private insurers, FY22 and FY26", "value": "about 74%"}]}
THIRD = {"heading": "₹20,758 crore is set aside for third-party claims"}


def slide(**k):
    return spec({**json.loads(json.dumps(CLEAN)), **k}, dict(THIRD))


def why(s, src=RATIO):
    return " | ".join(x for n, x in L.faults(s, [src]) if n == 2)


def test_the_periods_an_article_gives():
    assert L.periods(L.sentences([RATIO])[-1]) == {"110.3%": {"FY26"}, "93.2%": {"FY22"}, "74%": {"FY22", "FY26"}}


def test_a_clean_slide_passes_and_each_loss_is_held():
    assert why(slide()) == ""
    assert "110.3% is the figure for FY26" in why(slide(heading="State-run insurers' motor claims reached 110.3% of premium"))                       # C of revision 11: FY22 the only year left
    assert "74% is the figure for FY22 and FY26" in why(slide(rows=[CLEAN["rows"][0], {"name": "Private insurers", "value": "around 74%", "change": "ratio stayed there"}]))         # B
    assert "93.2% is the figure for FY22" in why(slide(rows=[{"name": "State-run insurers", "value": "93.2%"}, CLEAN["rows"][1]]))
    assert "share of premium" in why(slide(heading="State-run insurers' motor claims reached 110.3% in FY26"))
    assert "name it here" in why(slide(dek="This counts all motor claims, not only third-party ones."))
    assert "say so in a few words" in why(slide(dek="The Reserve Bank of India's report gives the ratio."))


def test_the_year_of_one_figure_is_no_year_for_another():
    s = slide(heading="Motor claims reached 110.3% of premium", dek="It was 93.2% in FY22, in the Reserve Bank of India's report on all motor claims.", rows=[])
    assert "110.3% is the figure for FY26" not in why(slide()) and "110.3%" in why(slide(heading=s["slides"][1]["heading"]))
    assert "110.3%" in why(s)


def test_code_puts_back_what_was_lost_and_takes_back_what_does_not_fit():
    lost = lambda: slide(heading="State-run insurers' motor claims reached 110.3% of premium", dek="Claims alone exceeded premium there.", rows=[CLEAN["rows"][0], {"name": "Private insurers", "value": "around 74%"}])  # noqa: E731
    s = lost()
    assert L.mend(s, [RATIO], None, lambda n: []) and why(s) == ""
    assert s["slides"][1]["heading"].endswith("of premium in FY26") and s["slides"][1]["rows"][1]["name"] == "Private insurers, FY22 and FY26"
    s = lost()
    assert L.mend(s, [RATIO], None, lambda n: ["too long"] if s != lost() else []) == [] and s == lost() and "110.3%" in why(s)       # no room: the slide stays held, never quietly passed


def test_what_the_writer_leaves_open_holds_the_post(monkeypatch):
    s = slide(heading="State-run insurers' motor claims reached 110.3% of premium")
    monkeypatch.setattr(W, "on", lambda slug: True)
    monkeypatch.setattr(W, "articles", lambda slug: [RATIO])
    monkeypatch.setattr(W, "by_source", lambda slug: {})
    assert any("FY26" in x for x in W.stops("x", s, {})) and any("FY26" in x for x in W.problems("x", s, {})[2])


# ------------------------------------------------------------------ a date belongs to its own fact (E-689)
A = "2026-12-30T18:00\n\nMore than 1 million road claims were pending before tribunals at the end of March. A circular of March 2024 set the format."
B = "2026-02-10T09:00\n\nFarm insurers settled crop claims worth ₹900 crore in November."
TWO, BY = {"F01": {"text": "More than 1 million road claims were pending before tribunals at the end of March.", "sources": ["S01"]}, "F02": {"text": "Farm insurers settled crop claims worth ₹900 crore in November.", "sources": ["S02"]}}, {"S01": A, "S02": B}


@pytest.mark.parametrize("sources", [[A, B], [B, A]])
def test_the_order_of_the_sources_changes_no_year(sources):
    say = lambda cite, dek: L.dated(one(cite=cite, dek=dek), sources, TWO, BY)  # noqa: E731
    assert say("F02", "Farm insurers settled crop claims worth ₹900 crore in November 2025.") == []                       # February's article: the November before it
    assert "speaks of November 2025" in say("F02", "Farm insurers settled crop claims worth ₹900 crore in November 2026.")[0][1]
    assert "print the year" in say("F02", "Farm insurers settled crop claims worth ₹900 crore in November.")[0][1]
    assert say("F01", "More than 1 million road claims were pending before tribunals at the end of March.") == []


def test_the_same_month_of_another_matter_proves_nothing():
    line = "More than 1 million road claims were pending before tribunals at the end of March 2024."
    assert "speaks of March 2026 (counted back" in L.dated(one(cite="F01", dek=line), [A, B], TWO, BY)[0][1]
    how = lambda dek, cite="F01": [(y, h) for *_, y, h, _ in L.months_told(one(cite=cite, dek=dek), [A, B], TWO, BY)]  # noqa: E731
    assert how(line.replace("2024", "2026")) == [(2026, "inferred")]
    assert how("The circular of March 2024 set the format.") == [(2024, "printed")]
    assert how("Lawyers met in March 2024.") == [(2024, "elsewhere")] and "of another matter only" in L.dated(one(cite="F01", dek="Lawyers met in March 2024."), [A, B], TWO, BY)[0][1]


CIRCULAR = {**TWO, "F03": {"text": "More than 1 million road claims were pending at the end of March. The ratio was 93.2% in FY25. A circular of March 2024 set the format.", "sources": ["S01"]}}


def test_a_year_is_not_borrowed_from_another_matter_in_the_same_fact():
    for sources in ([A, B], [B, A]):
        how = lambda dek: [(y, h) for *_, y, h, _ in L.months_told(one(cite="F03", dek=dek), sources, CIRCULAR, BY)]  # noqa: E731,B023
        assert how("More than 1 million road claims were pending at the end of March.") == [(2026, "inferred")]
        bad = L.dated(one(cite="F03", dek="More than 1 million road claims were pending in March 2025. The ratio was 93.2% in FY25."), sources, CIRCULAR, BY)
        assert bad and "speaks of March 2026" in bad[0][1]                                                                              # FY25 stands beside it, of another figure
    assert how("Investors reached four crore in March 2021, when FY21 ended.") == [(2021, "inferred")]


@pytest.mark.parametrize("sources", [[A, B], [B, A]])
def test_a_copied_line_keeps_the_fact_it_stood_on(sources):
    line = "The count at March-end: more than 1 million third-party claims."
    s = one(cite="F02", dek="Farm insurers settled crop claims worth ₹900 crore in November.", copy=["Watch pending claims.", line])
    how = lambda: {m: (y, h) for _, _, m, _, y, h, _ in L.months_told(s, sources, TWO, BY)}  # noqa: E731
    assert how()["March"] == (None, "") and how()["November"] == (2025, "inferred")                                                    # as in revision 12: nothing on this slide speaks of March
    s["slides"][1]["carried"] = [{"text": line, "cite": "F01", "fact": "", "slide": 1}]
    assert how()["March"] == (2026, "inferred") and how()["November"] == (2025, "inferred")
    s["slides"][1]["copy"][1] = "The count at March-end 2025: more than 1 million third-party claims."
    s["slides"][1]["carried"][0]["text"] = s["slides"][1]["copy"][1]
    assert any("March" in x for _, x in L.dated(s, sources, TWO, BY))


def test_the_cover_is_traced_and_held_too():
    s = one(cite="F01", dek="Nothing.")
    s["slides"][0].update(cite="F01", title="Claims wait", sub="More than 1 million road claims were pending at March-end.")
    assert [(n, y, h) for n, *_, y, h, _ in L.months_told(s, [A, B], TWO, BY)] == [(1, 2026, "inferred")]
    s["slides"][0]["sub"] = "More than 1 million road claims were pending in March 2025."
    assert L.dated(s, [A, B], TWO, BY)[0][0] == 1


def test_a_year_nobody_gives_is_refused():
    assert "a guess" in L.dated(one(cite="F01", dek="Lawyers met in June 2026."), [A, B], TWO, BY)[0][1]
    undated = {"S01": A.split("\n\n", 1)[1].replace(" A circular of March 2024 set the format.", "")}
    assert "a guess" in L.dated(one(cite="F01", dek="More than 1 million road claims were pending before tribunals at the end of March 2026."), list(undated.values()), TWO, undated)[0][1]


# ------------------------------------------------------------------ whose figure it is (E-688)
def test_a_figure_stays_with_its_own_group():
    said = L.sentences(["State-run insurers are weak. Their motor claims rose to 110.3% of premium from 93.2%, while the ratio at private insurers remained at about 74%. "
                        "Private insurers set aside ₹10 lakh against ₹8.3 lakh for state-run companies.", "More than 1 million death and injury claims are open. It is ₹15.9 lakh for a death claim and ₹4.7 lakh for an injury claim."])
    assert L.owners(said, L.PAIRS[0]) == {"110.3%": 0, "93.2%": 0, "74%": 1, "₹10lakh": 1, "₹8.3lakh": 0}
    assert L.owners(said, L.PAIRS[1]) == {"₹15.9lakh": 0, "₹4.7lakh": 1}
    src = RATIO.replace("Their motor claims", "The finances of state-run insurers are weak. Their motor claims")
    bad = slide(rows=[{"name": "Private insurers, FY22", "value": "93.2%"}, {"name": "State-run insurers, FY22 and FY26", "value": "about 74%"}])
    assert why(bad, src).count("other group") == 2 and why(slide(), src) == ""


# ------------------------------------------------------------------ the last two slides (E-690)
def closing_post(**end):
    s = spec({"heading": "a"}, {"heading": "b"}, {"heading": "Insurers resolved 57,403 tribunal matters in November", "block": "bullets", "bullets": ["Watch pending claims in the next RBI report.", "A fall would mean fewer are waiting."]})
    s["slides"][0]["dek"] = "More than 1 million road accident death and injury claims were pending at March-end."
    s["slides"][-1].update({"type": "end", "line": "Follow The Rupee Magazine to check later counts.", "dek": "We'll see whether pending motor cases go down.", **end})
    s["closing"], s["insight"] = "Watch pending claims in the next RBI report.", {"line": "Private insurers keep more per claim, yet state-run insurers' claims exceed premium."}
    return s


def test_the_ending_gives_the_count_and_the_finding(monkeypatch):
    monkeypatch.setattr(L, "on", lambda slug: True)
    monkeypatch.setattr(L, "articles", lambda slug: [RATIO])
    ok = lambda n: []  # noqa: E731
    s = closing_post()
    s["insight"]["line"] = MIXED.replace("keep more per claim", "set aside more for each pending third-party claim").split(", yet")[0] + "."
    assert len(L.baseline("x", s, ok, ok)) == 2
    assert s["slides"][-2]["bullets"][-1].startswith("The count at March-end: more than 1 million") and s["slides"][-1]["dek"] == s["slides"][-1]["cta"] == s["insight"]["line"]
    assert s["slides"][-2]["carried"][0]["text"] == s["slides"][-2]["bullets"][-1] and s["slides"][-2]["carried"][0]["slide"] == 1
    s = closing_post()                                              # the plan's finding mixes two counts: one supported part of the sum stands there instead
    s["slides"][1]["heading"] = "₹20,758 crore is tied to claims pending over five years"
    notes = L.baseline("x", s, ok, ok)
    assert any("is not used" in x for x in notes) and s["slides"][-1]["dek"] == "The part to follow: third-party claims pending for more than five years."
    s = closing_post()                                              # and with no such part, nothing is put in its place
    L.baseline("x", s, ok, ok)
    assert s["slides"][-1]["dek"].startswith("We'll see")
    s = closing_post(dek="Nothing here says it again.")
    s["slides"][0]["dek"] = "No count stands here."
    was = json.dumps(s)
    assert L.baseline("x", s, ok, ok) == [] and json.dumps(s) == was
    s = closing_post()
    was = json.dumps(s)
    assert not [x for x in L.baseline("x", s, lambda n: ["too long"] if json.dumps(s) != was else [], lambda n: ["too long"] if json.dumps(s) != was else []) if "is not used" not in x] and json.dumps(s) == was
    monkeypatch.setattr(L, "on", lambda slug: False)
    assert L.baseline("x", s, ok, ok) == []


# ------------------------------------------------------------------ a takeaway against both its facts (E-693)
MIXED = "Private insurers keep more per claim, yet state-run insurers' claims exceed premium."


def test_a_takeaway_that_joins_two_counts_is_held():
    say = lambda x: " | ".join(w for _, w in L.joined({}, [RATIO], x))  # noqa: E731
    assert "reads as profit" in say(MIXED) and "third-party" in say(MIXED) and "year" in say(MIXED)
    bare = "Private insurers set aside more per claim, yet state-run insurers' claims exceed premium."
    assert "reads as profit" not in say(bare) and "count different things" in say(bare)
    assert "year" in say("Private insurers set aside more per third-party claim, yet across all motor claims state-run insurers exceeded premium.")
    assert say("Private insurers set aside more per third-party claim, yet across all motor claims state-run insurers exceeded premium in FY26.") == ""
    assert say("Private insurers set aside more for each pending third-party claim.") == "" and say("State-run insurers' motor claims reached 110.3% of premium in FY26.") == ""
    s = slide()
    s["slides"][-1].update({"type": "end", "line": "Follow us", "dek": MIXED, "cta": MIXED})
    assert any(n == len(s["slides"]) and "count different things" in x for n, x in L.faults(s, [RATIO]))                                # the end card too


# ------------------------------------------------------------------ a small table beside a tall picture (E-691)
def test_a_small_table_stands_beside_a_tall_picture():
    import open_pages as P
    rows = lambda *r: {"heading": "₹20,758 crore is tied to old claims", "dek": "It is a part of the sum.", "block": "rows", "rows": [{"name": a, "value": b, **({"change": c} if c else {})} for a, b, c in r]}  # noqa: E731
    make = lambda s: P.make("rail", 2, [{"type": "cover", "title": "x"}, s, {}, {}, {}], {}, L.Path("."), "assets/x.png")  # noqa: E731
    assert "page's width" in str(make(rows(("a", "1%", "up"), ("b", "2%", "")))[1]) and "page's width" in str(make(rows(*[("a", "1%", "")] * 4))[1])
    assert "page's width" not in str(make(rows(("State-run insurers", "25.8%", ""), ("Private insurers", "20%", "")))[1])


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


# ------------------------------------------------------------------ a ratio belongs to its group and its year (E-701)
@pytest.mark.parametrize("ok,x", [
    (0, "Private insurers' claims exceeded premium in FY26."), (0, "Private insurers' claims exceeded premium in FY22."), (0, "Private insurers' claims exceeded premium."),
    (1, "State-run insurers' claims exceeded premium in FY26."), (0, "State-run insurers' claims exceeded premium in FY22."), (0, "Insurers' motor claims exceeded premium in FY26."),
    (1, "Private insurers' claims stayed below premium in FY26."), (0, "State-run insurers' claims stayed below premium in FY26."),
    (1, "State-run insurers' claims exceeded premium in FY26, while private insurers stayed below premium in FY26."),
    (0, "State-run insurers' claims stayed below premium in FY26, while private insurers exceeded premium in FY26."),
    (1, "State-run insurers' claims ratio rose between FY22 and FY26."), (0, "State-run insurers' claims ratio fell between FY22 and FY26."), (0, "Private insurers' claims ratio rose between FY22 and FY26."),
])
def test_one_groups_ratio_never_hides_the_others(ok, x):
    head, body = RATIO.split("\n\n")[0], RATIO.split("\n\n")[-1]
    turned = body.split(". ")
    for src in (RATIO, head + "\n\n" + ". ".join(y.rstrip(".") for y in reversed(turned)) + ".", RATIO.replace("Their motor claims", "Private insurers are smaller. State-run insurers' motor claims")):
        got = L.misread({"slides": [{"type": "cover", "title": "x"}, {"heading": "H", "dek": x}]}, [src])
        assert bool(got) != bool(ok), (x, L.by_group(L.sentences([src]), L.PAIRS[0]))


def test_two_groups_in_another_trade_are_read_the_same_way():
    src = "2026-12-01\n\nAt public sector insurers health claims were 104% of premium in FY26. At private insurers health claims were 88% of premium in FY26."
    say = lambda x: L.misread({"slides": [{"type": "cover", "title": "x"}, {"heading": "H", "dek": x}]}, [src])  # noqa: E731
    assert say("Private insurers' health claims exceeded premium in FY26.") and not say("Public sector insurers' health claims exceeded premium in FY26.") and not say("Private insurers' health claims stayed below premium in FY26.")


def test_a_rows_last_cell_has_a_year_of_its_own():
    row = lambda name, v, c: L.misread({"slides": [{"type": "cover", "title": "x"}, {"heading": "H", "rows": [{"name": name, "value": v, "change": c}]}]}, [RATIO])  # noqa: E731
    assert not row("State-run insurers, FY26", "Claims exceeded premium", "93.2% in FY22") and row("Private insurers, FY26", "Claims exceeded premium", "93.2% in FY22") and row("State-run insurers", "Claims exceeded premium", "FY22")
