"""a price or a move told without its base (E-513). Facts and slides are the saved ones of the two posts it was found on"""
import base_told

BOSCH = {"id": "F01", "text": "Bosch shares opened with a downside gap at ₹3,075 on 24 December 2026 and touched an intraday low of ₹2,955 per share, over 9% below the previous day's close of ₹3,270."}
RUPEE = "The rupee closed at 92.93 per dollar on Thursday, 24 December 2026, down 0.1% from its previous close and 0.7% week-on-week, its sharpest weekly decline since mid-September."
OPEN = {"heading": "Bosch Limited shares open lower at ₹3,075", "dek": "Sellers of Bosch Limited shares faced an intraday low of ₹2,955 per share."}


def test_a_lower_price_without_the_previous_close_is_named_with_its_base():
    said = base_told.missing(OPEN, [BOSCH["text"]])
    assert len(said) == 1 and "₹3,270" in said[0][1], said


def test_it_passes_once_the_base_stands_on_the_slide():
    for body in ("The previous close was ₹3,270.", "That is over 9% below the previous close."):
        assert not base_told.missing({**OPEN, "copy": body}, [BOSCH["text"]])


def test_a_fact_without_a_base_asks_nothing():
    assert not base_told.missing({"heading": "AMD shares sink 8%"}, ["Advanced Micro Devices (AMD) shares plunged 8% on Tue 22 Dec 2026."])


def test_a_daily_move_is_not_answered_by_a_weekly_comparison():
    s = {"heading": "The rupee closed 0.1% lower", "dek": "Importers needed more local currency than a week earlier."}
    assert "its previous close" in base_told.missing(s, [RUPEE])[0][1]


def test_a_move_measured_from_the_open_is_not_told_as_the_day():
    fact = "Nifty 50 closed at 25,660.25, +0.25% vs open of 25,596.20"
    assert base_told.missing({"heading": "Nifty 50 closed +0.25%"}, [fact])
    assert not base_told.missing({"heading": "Nifty 50 closed +0.25% from its open"}, [fact])


def test_a_new_level_beside_its_change_passes():
    fact = "The bond yield ended at 7.2115% on 16 December 2026, about 0.02 percentage points higher than Tuesday's close"
    assert not base_told.missing({"copy": "The yield rose about 0.02 percentage points to 7.2115% on 16 December."}, [fact])


def test_the_covers_move_is_told_with_its_base_on_a_later_slide():
    cover = {"title": "Why did the rupee close 0.1% below its previous close?"}
    two = {"heading": "The rupee closes at 92.93 per dollar", "dek": "Indian importers paying in dollars needed more local currency than a week earlier."}
    assert "its previous close" in base_told.cover([cover, two], [RUPEE])[0]
    assert not base_told.cover([cover, {**two, "copy": "It ended Thursday 0.1% below its previous close."}], [RUPEE])


def test_the_words_stage_asks_for_both_before_a_picture_is_bought():
    import json
    import slide_build as sb
    for slug, n, want in (("midday-2026-12-24-v2", 6, "₹3,270"), ("evening-2026-12-24-v4", 2, "its previous close")):
        spec = json.loads((sb.ROOT / "studio/carousels" / slug / "carousel.json").read_text())
        if n == 6:                                  # both as the words stood before the review, whatever a later repair made of them
            spec["slides"][5].update(heading=OPEN["heading"], dek=OPEN["dek"], copy=["Profit-booking after the record date pushed the price over 9% lower."])
        else:
            spec["slides"][0]["title"] = "Why did the rupee close 0.1% lower?"
            spec["slides"][1]["copy"] = ["A stronger dollar and heavier dollar buying by companies weighed on the rupee this week."]
        got = sb.check_all(spec, [n], sb.facts(slug), sb.layouts()).get(n, [])
        assert any("from where" in x and want in x for x in got), got
