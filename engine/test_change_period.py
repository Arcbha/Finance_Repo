"""over which time a change ran, on slides and on the cover (error-log E-320)"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import claims  # noqa: E402
import cover_build  # noqa: E402
import preflight  # noqa: E402

YTD = "Vedanta Aluminium Metal shares are down 33% year-to-date in 2026, after listing on 15 June 2026 following Vedanta's demerger into four companies."
ROW = {"id": "F01", "text": YTD}


def found(dek, *facts):
    rows = [{"id": f"F{i:02}", "text": t} for i, t in enumerate(facts or (YTD,), 1)]
    return claims.slide({"heading": "Vedanta Aluminium Metal shares fall", "dek": dek}, rows, {r["id"]: r for r in rows})


def test_a_change_over_the_year_is_not_one_since_the_listing():
    for dek in ("Shares are down 33% since listing in June.", "Shareholders who bought at listing on 15 June 2026 are down 33%.",
                "The stock has lost 33% since its market debut.", "Shares are down 33% from its listing price.",
                "The stock is 33% below its debut price.", "The stock fell 33% this week."):
        assert any("its fact counts it this year" in x for x in found(dek)), dek
    assert any("from a year earlier" in x for x in found("Profit rose 86.72% this week.", "Honasa Consumer's profit was up 86.72% year-on-year."))


def test_the_same_period_in_other_words_passes():
    for dek in ("Shares are down 33% this year.", "The stock has lost 33% so far in 2026.", "Shares are down 33%.", "Shares fell 33% year to date."):
        assert not found(dek), dek
    assert not found("Profit rose 86.72% from a year earlier.", "Honasa Consumer's profit was up 86.72% year-on-year.")
    # a record since the listing dates the record, not the change
    assert not found("Belrise rose 15.6%, its best day since listing.", "Belrise Industries shares rose 15.6% on 21 December, the biggest single-day gain since listing.")
    # two figures of one sentence keep their own periods; a fact that names none is not judged
    assert not found("Shares fell 4.19% on Friday and 33% this year.", YTD, "Vedanta Aluminium Metal shares fell 4.19% on Friday, 18 December 2026.")


def test_code_says_the_facts_period_and_nothing_else():
    assert claims.right_span("Shares are down 33% since listing in June.", [YTD]) == "Shares are down 33% this year."
    for was in ("On 15 June 2026, shareholders who bought at listing were down 33%.", "Shareholders who bought at listing on 15 June 2026 were down 33%."):
        assert claims.right_span(was, [YTD]) == "The stock was down 33% this year for shareholders."
    for text in ("Shares are down 33% this year.", "Shares rose 12% since listing in June."):         # no fact gives the 12%
        assert claims.right_span(text, [YTD]) == text
    s = {"heading": "Vedanta Aluminium Metal falls", "dek": "Shares are down 33% since listing.", "lockedCopy": {"dek": "Shares are down 33% since listing."}}
    assert claims.set_right(s, {"F01": ROW}) and s["dek"] == s["lockedCopy"]["dek"] == "Shares are down 33% this year."
    # the plan of 24 December: the group it names and its label said the same, and the group was then missing from the dek
    s = {"heading": "Vedanta Aluminium Metal slips", "kicker": "Since Listing", "who": "shareholders who bought at listing",
         "dek": "On Friday, shareholders who bought at listing on 15 June 2026 were down 33%."}
    assert claims.set_right(s, {"F01": ROW}) and (s["kicker"], s["who"]) == ("This year", "shareholders")
    assert s["dek"] == "On Friday, the stock was down 33% this year for shareholders."
    s = {"heading": "Vedanta Aluminium Metal falls", "bullets": ["Shares are down 33% since listing.", {"text": "x"}, "Listed on 15 June."]}
    assert claims.set_right(s, {"F01": ROW}) and s["bullets"] == ["Shares are down 33% this year.", {"text": "x"}, "Listed on 15 June."]


def test_the_cover_is_put_right_before_a_picture_is_bought(monkeypatch):
    monkeypatch.setattr(cover_build, "fact_rows", lambda slug: {"F01": ROW})
    monkeypatch.setattr(cover_build, "cite_figures", lambda o, slug: ({"33%": "F01"}, []))
    o = {"id": "a", "claim": {"lines": ["Can index buying", "steady the share?"]}, "dek": {"lines": ["Index funds may buy.", "Shares are down 33% since listing in June."]}}
    assert any("counts 33% since listing" in x for x in cover_build.fact_words(o, "x"))
    assert cover_build.right_spans({"options": [o]}, "x") == ["a"] and o["dek"]["lines"][-1] == "Shares are down 33% this year."
    assert not cover_build.fact_words(o, "x") and not cover_build.right_spans({"options": [o]}, "x")


def test_the_sign_off_judges_what_the_writing_stage_judges(tmp_path, monkeypatch):
    """direction, day and period of a figure were read while the words were written, and not at the render or at the sign-off"""
    import fact_pack
    import slide_build
    monkeypatch.setattr(fact_pack, "ROOT", tmp_path)
    d = tmp_path / "studio/carousels/x"
    d.mkdir(parents=True)
    (d / "facts.json").write_text(json.dumps({"facts": [ROW]}))
    monkeypatch.setattr(slide_build, "facts", lambda slug: {"F01": ROW})
    post = lambda dek: {"slides": [{"cite": "F01", "heading": "Vedanta Aluminium Metal", "dek": dek}, {"type": "end"}]}  # noqa: E731
    for dek in ("Shares are up 33% this year.", "On 15 June 2026, shares were down 33%.", "Shares are down 33% since listing."):
        lines = claims.against("x", post(dek))
        assert lines and preflight.financial({"Edition copy": lines}) == lines, dek           # no --force passes over it
    assert not claims.against("x", post("Shares are down 33% this year."))


def test_a_cover_fact_of_two_rows_loses_both_lists_of_values():
    raw = f"F05 | Funds could buy $320 million. | holders | S01 | — | OK · values 01 05 320 5 · F01 | {YTD} | holders | S01 | — | OK · values -33% 01 33% −33%"
    assert "values" not in claims.bare(raw) and "-33%" not in claims.bare(raw) and "year-to-date" in claims.bare(raw)


def test_a_reviewers_line_is_held_to_the_same_period():
    """the review of midday-2026-12-19-v2 offered this very line as its correction"""
    import repair
    s = {"heading": "Vedanta Aluminium Metal falls", "dek": "Shares are down 33% this year.", "fact": YTD}
    assert "since listing" in repair.meaning_problem(s, {"dek": "Shareholders who bought at listing on 15 June 2026 are down 33%."}, [YTD])
    assert not repair.meaning_problem(s, {"dek": "The stock has lost 33% this year."}, [YTD])


def test_the_buyers_company_stays_in_the_sentence():
    said = claims.right_span("Vedanta Aluminium shareholders who bought at listing are down 33%.", [YTD])
    assert said == "The stock is down 33% this year for Vedanta Aluminium shareholders."


def test_the_line_put_right_passes_the_who_rule():
    """code wrote "For shareholders, …", which the render then refused (midday-2026-12-19-v2, E-340)"""
    import edition
    s = {"heading": "Vedanta Aluminium Metal slips", "who": "shareholders who bought at listing", "fact": f"F01 | {YTD}",
         "dek": "On 15 June 2026, shareholders who bought at listing were down 33%."}
    claims.set_right(s, {"F01": ROW})
    assert not [e for e in edition.copy_errors(3, s) if "group" in e]
