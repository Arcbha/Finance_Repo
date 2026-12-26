"""First drafts a newcomer can follow (engine/clear_copy.py, 2026-12-23): the lines are the saved posts' own, the ones the fresh
reader stopped at."""
import json

import pytest

import clear_copy as cc
import editorial_coordinator as ec
import fact_pack
import slide_build

SOURCE = ("# AMD drops 8%\n\nAdvanced Micro Devices plunged 8% on Tuesday. The US limited sales of advanced AI chips to China, and investors sold "
          "chip makers.\n\nThe stock had closed at $210 on Monday.")


def test_carry_keeps_only_what_the_article_says():
    rows = [{"id": "F01", "text": "AMD plunged 8% on 22 Dec 2026", "status": "OK", "verified_in": ["S01"],
             "why": "The US limited sales of advanced AI chips to China", "background": "AMD supplies processors for gaming consoles worldwide",
             "compare": ""}]
    r = cc.carry(rows, {"S01": SOURCE})[0]
    assert r["why"].startswith("The US limited")
    assert "background" not in r and "compare" not in r            # not in the article, and empty


def test_a_cause_with_a_new_figure_is_dropped():
    rows = [{"id": "F01", "text": "AMD plunged 8% on 22 Dec 2026", "status": "OK", "verified_in": ["S01"],
             "why": "The stock had closed at $210 on Monday"}]
    assert "why" not in cc.carry(rows, {"S01": SOURCE})[0]          # slide_build would refuse 210: it is not in the fact


def test_digest_brings_the_cause():
    text = "# Head\n\nOpening line.\n\nFiller with nothing.\n\nIt fell because the US limited chip sales.\n\nIt lost 8%."
    assert "because the US" in cc.digest(text, 2600) and "because the US" not in fact_pack.digest(text)
    assert "Filler" not in cc.digest(text, 2600) and len(cc.digest(text, 40)) <= 45


def slides(*story):
    return [{"heading": "Cover", "dek": "Sub"}, *story, {"heading": "Follow The Rupee Magazine"}]


@pytest.mark.parametrize("slide, says", [
    ({"heading": "SEBI investigates SpiceJet auditors' resignation", "block": "para",
      "copy": ["SEBI is investigating why SpiceJet's auditors resigned."]}, "repeats this slide's own heading"),
    ({"heading": "Indian exporters face US duties", "dek": "Around 53% of exports could pay more.", "block": "para",
      "copy": ["Around 53% of those goods are covered."]}, "a second time on this slide"),
    ({"heading": "AMD shares sink 8%", "dek": "Chip makers fell."}, "no period"),
    ({"heading": "Brent crude climbs", "dek": "Fuel may cost more."}, "“Brent” is never explained"),
    ({"heading": "GTRI warns exporters", "dek": "Duties may rise."}, "“GTRI” is an abbreviation"),
    ({"kicker": "Acko IPO", "heading": "US tariff proposal puts exports at risk", "dek": "Exporters may pay more."}, "another story"),
    ({"heading": "Vedanta buyback", "block": "bullets", "bullets": ["Buyback price."]}, "is a label"),
])
def test_what_the_reader_stopped_at(slide, says):
    assert any(says in p for p in cc.read(slides(slide)).get(2, []))


@pytest.mark.parametrize("slide", [
    {"heading": "AMD shares sink 8% vs previous close", "dek": "Limits on chip sales hit the maker."},
    {"heading": "Brent, the world oil price, climbs", "dek": "Fuel may cost more."},
    {"heading": "GTRI, a trade research group, warns exporters", "dek": "Duties may rise."},
    {"heading": "RBI approves a stake of up to 9.99%", "dek": "The bank has a year."},
])
def test_clear_lines_pass(slide):
    assert cc.read(slides(slide)) == {}


def test_a_line_told_again_on_a_later_slide():
    got = cc.read(slides({"heading": "Board clears plan to purchase shares", "dek": "One."}, {"heading": "Two", "dek": "The board clears a plan to purchase shares."}))
    assert 3 in got and 2 not in got


def test_the_facts_own_cause_and_comparison_are_missed():
    pack = {"F01": {"id": "F01", "text": "AMD plunged 8%", "why": "The US limited sales of advanced chips to China", "compare": "previous close"}}
    s = {"cite": "F01", "heading": "AMD shares plunge 8%", "dek": "Holders lost money."}
    said = " ".join(cc.read(slides(s), pack)[2])
    assert "does not say why" in said and "nothing to size it" in said
    s["dek"] = "It fell from the previous close after the US limited chip sales to China."
    assert cc.read(slides(s), pack) == {}


def test_a_repeated_line_never_buys_a_planner_call():
    assert ec.SOFT.search("clarity: slide 3: says slide 2 again")


def test_answers_must_rest_on_the_slides_fact():
    spec = {"slides": slides({"cite": "F01"})}
    kept, bad = cc.answers({"2": {"answers": {"what": "x", "care": "y", "fact": "F02"}}}, [2], spec)
    assert kept["2"]["fact"] == "F02" and "F02" in bad[2][0]
    assert cc.answers({"2": {"heading": "x"}}, [2], spec) == ({}, {})


def post(tmp_path, monkeypatch, on=True):
    d = tmp_path / "p"
    d.mkdir()
    s = {"type": "clip", "cite": "F01", "slot": "data", "heading": "AMD shares plunge 8% vs previous close", "dek": "Holders of US chip makers lost money."}
    (d / "carousel.json").write_text(json.dumps({"slug": "p", "slides": [{"type": "cover"}, s, {"type": "end"}]}))
    (d / "facts.json").write_text(json.dumps({"facts": [{"id": "F01", "text": "AMD shares plunged 8% vs previous close", "status": "OK",
                                                         "why": "the US limited sales of advanced chips to China"}]}))
    monkeypatch.setattr(slide_build, "folder", lambda slug: d)
    monkeypatch.setattr(slide_build, "open_slides", lambda *a, **k: [2])
    monkeypatch.setattr(slide_build, "check_all", lambda spec, nums, pack, allowed: {2: ["bad"]} if "BAD" in json.dumps(spec["slides"][1]) else {})
    monkeypatch.setattr(slide_build, "briefs", lambda slug: {})
    monkeypatch.setattr(cc, "on", lambda slug: on)
    return d


def run(d, replies):
    asked = []

    def ask(msg):
        asked.append(msg)
        return {"2": replies.pop(0)}, {}
    rc = slide_build.plan("p", ask_fn=ask)
    return rc, asked, json.loads((d / "carousel.json").read_text())["slides"][1]


VAGUE = {"kicker": "AMD sinks", "block": "para", "copy": ["Watch the open."]}
CLEAR = {"kicker": "AMD sinks", "block": "para", "copy": ["The US limited advanced chip sales to China."], "answers": {"what": "a", "care": "b", "fact": "F01"}}


def test_one_fix_round_brings_the_cause(tmp_path, monkeypatch):
    d = post(tmp_path, monkeypatch)
    rc, asked, s = run(d, [VAGUE, CLEAR])
    assert rc == 0 and len(asked) == 2 and s["copy"] == CLEAR["copy"] and "answers" not in s
    assert "limited sales" in asked[0] and "does not say why" in asked[1]
    assert json.loads((d / "copy-answers.json").read_text())["answers"]["2"]["care"] == "b"


def test_a_clear_first_answer_costs_one_call(tmp_path, monkeypatch):
    rc, asked, _ = run(post(tmp_path, monkeypatch), [CLEAR])
    assert rc == 0 and len(asked) == 1


def test_a_worse_second_try_keeps_the_valid_slide(tmp_path, monkeypatch):
    rc, asked, s = run(post(tmp_path, monkeypatch), [VAGUE, {**CLEAR, "copy": ["BAD the US limited chip sales to China."]}])
    assert rc == 0 and len(asked) == 2 and s["copy"] == VAGUE["copy"]     # never blocks: the draft goes on as it was


def test_off_changes_nothing(tmp_path, monkeypatch):
    rc, asked, s = run(post(tmp_path, monkeypatch, on=False), [VAGUE])
    assert rc == 0 and len(asked) == 1 and "answers" not in asked[0] and "limited sales" not in asked[0]


def test_a_figure_told_a_clause_after_its_owner():
    import fig_meaning
    src = "Nvidia was one of the biggest drags on the market, with shares of the artificial intelligence (AI) chipmaker falling 5.3%."
    assert fig_meaning.backs("Nvidia shares fell 5.3% in Tuesday's trade", src)
    assert not fig_meaning.backs("Micron shares fell 5.3% in Tuesday's trade", src + " Broadcom fell 5.3% in Tuesday's trade.")


def test_an_empty_row_cell_never_reaches_the_slide():
    """test 20 (2026-12-23): "change": null in every row printed "None" on three slides"""
    spec = {"slides": [{}, {"block": "rows"}]}
    slide_build.merge(spec, [2], {"2": {"rows": [{"name": "Price", "value": "₹425", "change": None}, {"name": "Size", "value": "None"}],
                                        "copy": [None, "Real words."]}})
    assert spec["slides"][1]["rows"] == [{"name": "Price", "value": "₹425"}, {"name": "Size"}]        # the row check then asks for the value
    assert spec["slides"][1]["copy"] == ["Real words."]


def test_a_table_row_draws_one_rule():
    from pathlib import Path
    css = (Path(cc.__file__).parent / "runtime/grammar.css").read_text()
    row = css.split(".g-rows>div{")[1].split("}")[0]
    assert "border-bottom" in row and "display:contents" not in row


def test_a_drafting_note_is_no_copy():
    s = {"heading": "Two companies unlock ₹6.6 lakh crore", "dek": "Owners choose.", "block": "para", "copy": ["Actual sales could be far smaller, as the slide notes."]}
    assert any("drafting note" in p for p in cc.one(5, s, {}))
    assert not any("drafting note" in p for p in cc.one(5, {**s, "copy": ["Actual sales could be far smaller."]}, {}))


def test_the_desk_reads_the_verified_background_the_writer_was_told_to_use(tmp_path, monkeypatch):
    """postmarket-2026-12-21-v2, test 53 (E-306): three lines of the articles were refused as unverified"""
    import json

    import cold_read
    d = tmp_path / "studio/carousels/postmarket-2026-12-21-v2"
    d.mkdir(parents=True)
    (d / "facts.json").write_text(json.dumps({"facts": [
        {"id": "F06", "status": "OK", "text": "Belrise Industries shares closed up 15.6% at ₹279.", "why": "Investors cheered the company's expansion into aerospace and defence."},
        {"id": "F08", "status": "HOLD", "text": "A held fact.", "why": "Never shown."}]}))
    (d / "notes.md").write_text("| key | fact | who | sources | cmp | status |\n|---|---|---|---|---|---|\n"
                                "| F06 | Belrise Industries shares closed up 15.6% at ₹279. | investors | S06 | — | OK |\n")
    (d / "carousel.json").write_text(json.dumps({"slides": [{"type": "cover"}, {"type": "end"}]}))
    monkeypatch.setattr(cold_read, "ROOT", tmp_path)
    monkeypatch.setattr(cc, "ROOT", tmp_path)
    monkeypatch.setattr(cc, "on", lambda slug: True)
    text = cold_read.desk_pack(d.name).read_text()
    assert "cheered the company's expansion into aerospace and defence" in text and "Never shown" not in text
    monkeypatch.setattr(cc, "on", lambda slug: False)
    assert "cheered" not in cold_read.desk_pack(d.name).read_text()


def test_the_planner_hears_the_rules_its_locked_lines_are_judged_by():
    """first reviews of 24-25 December: 24 of the 35 lines a reader could not follow were the plan's own headings and deks, which no later step
    may change, while "no figure of speech" was told only to the slide-words call"""
    import event_words
    for rule in ("no figure of speech", "after the cover no question", "names who made it", "the level\n  before it", "has introduced it"):
        assert rule in cc.PLAN_RULES, rule
    assert '"Friday, 18 December"' in event_words.rules("midday-2026-12-19-v2", ["Shares closed lower on Fri 18 Dec 2026"])
    # a fact without the date: no date asked for, or the figure check refuses the "18" (Account 2 review, 2026-12-25)
    assert "18 December" not in event_words.rules("midday-2026-12-19-v2", ["Shares closed lower"])
    assert "Each slide that names that day" not in event_words.rules("postmarket-2026-12-21-v2", ["Shares closed lower"])
    assert {"asset quality", "step-down subsidiary", "Overweight"} <= set(cc.terms())


def test_trade_words_readers_stumbled_on_are_asked_for_before_pictures():
    """E-468: words the paid reader did not know, none of them in the list the free check reads"""
    ask = lambda t: cc.unexplained([{"type": "cover"}, {"block": "para", "heading": "A share sale", "copy": [t]}]).get(2, [])  # noqa: E731
    for t in ("The offer closed at a price band of ₹404-425 per share.", "Its cash conversion cycle is 33 days.", "Repo loans ran 14 and 28 days.",
              "PhonePe plans an offer for sale.", "Profit-booking pushed the price over 9% lower.", "Higher real rates may raise savings."):
        assert "never explained" in " ".join(ask(t)), t
    for t in ("IPO buyers will learn the price range, called the price band, later.", "Lead managers handle which people applying get shares.",
              "Its cash conversion cycle, from buying stock to collecting cash, is 33 days.", "Sebi's final observations, its go-ahead, let the sale proceed."):
        assert ask(t) == [], t
