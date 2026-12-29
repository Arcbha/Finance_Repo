"""one line a slide → its section. A figure that no single fact ties to its label is never drawn, and the slide stays as planned"""
import pytest

import inner_slides as I

COLOR = {"base": "#FAFBFA", "type": "#14211F", "type_soft": "#50605D", "accent": "#8A4A17"}
TEXTS = ["The Nifty touched a record 26,373 on 5 January 2026.", "The Nifty had sunk to 22,180 by 8 October 2026.",
         "The Nifty stood at 25,526 on 23 December 2026, down 2.3% from 26,130 on the last day of 2025.",
         "Brent crude rose from $62 a barrel in early January to $138 on 7 April 2026.",
         "Uttar Pradesh has added 5,700 km of railway tracks over the past 12 years.", "Switzerland's entire railway network is around 5,500 km."]
FACTS = [{"id": f"F{i:02d}", "status": "OK", "text": t} for i, t in enumerate(TEXTS, 1)] + [{"id": "F99", "status": "DROPPED", "text": "India laid 36,000 km of track."}]
SPEC = {"slug": "none", "slides": [{"type": "cover"}] + [{"type": "clip", "heading": f"Heading {i}", "dek": "A dek.", "picture": {"subject": "x"}} for i in range(2, 8)] + [{"type": "end"}]}
CHART = "CHART | Nifty | 5 January 2026 = 26,373; 8 October 2026 = 22,180; 23 December 2026 = 25,526"


def run(tmp_path, *lines, art=None, facts=FACTS):
    return I.plan("\n".join(lines), SPEC, COLOR, facts, art, tmp_path)


def why(tmp_path, line):
    got = run(tmp_path, line)[2]
    assert got["buys"] and "html" not in got                 # nothing drawn: the planner's slide stays
    return got["why"]




def test_a_scale_starts_at_zero(tmp_path):
    got = run(tmp_path, "SLIDE 2: SCALE | Track added in Uttar Pradesh = 5,700 km; Switzerland's entire network = 5,500 km")[2]
    assert not got["buys"] and "width:936px" in got["html"] and f"width:{936 * 55 / 57:.0f}px" in got["html"]


def test_a_chart_is_dated_and_says_where_it_starts(tmp_path):
    page = run(tmp_path, "- SLIDE 3: " + CHART)[3]["html"]
    assert "The scale starts at 21,000" in page and "8 Oct" in page and "Heading 3" in page and 'id="s3"' in page


def test_one_fact_with_two_figures_needs_the_figure_tied_to_its_date(tmp_path):
    assert "html" in run(tmp_path, "SLIDE 2: SCALE | early January = $62; 7 April 2026 = $138")[2]
    assert "several figures" in why(tmp_path, "SLIDE 2: SCALE | early January = $138; 7 April 2026 = $62")
    assert "several figures" in why(tmp_path, "SLIDE 2: SCALE | Brent crude = $138; early January = $62")


@pytest.mark.parametrize("line, says", [
    ("SCALE | Uttar Pradesh = 5,800 km; Switzerland = 5,500 km", "no confirmed fact"),
    ("SCALE | Switzerland = 5,700 km; Uttar Pradesh = 5,700 km", "does not say"),
    ("SCALE | India = 36,000 km; Switzerland = 5,500 km", "no confirmed fact"),                  # its fact was dropped
    ("SCALE | Uttar Pradesh = 5,700 km; Nifty = 22,180", "different units"),
    ("SCALE | Uttar Pradesh = 5,700 km", "2 to 4"),
    ("SCALE | Uttar Pradesh 5,700 km", "label = figure"),
    ("CHART | Nifty | 5 January 2026 = 26,373; 8 October 2026 = 22,180", "3 to 6"),
    ("CHART | Nifty | 8 October 2026 = 22,180; 5 January 2026 = 26,373; 23 December 2026 = 25,526", "in order"),
    ("CHART | Nifty | 5 January 2026 = 26,373; 8 October 2026 = 22,180; 23 December 2026 = 26,130", "several figures"),
    ("CHART | Sensex | 5 January 2026 = 26,373; 8 October 2026 = 22,180; 23 December 2026 = 25,526", "does not say 'Sensex'"),
    ("CHART | 5 January 2026 = 26,373; 8 October 2026 = 22,180", "subject"),
    ("PAGE | 20% 20%", "no picture"), ("PAGE | top", "no picture")])
def test_refused(tmp_path, line, says):
    assert says in why(tmp_path, "SLIDE 2: " + line)


def test_type_only_three_times_and_no_more(tmp_path):
    got = run(tmp_path, *[f"SLIDE {n}: TYPE ONLY" for n in range(2, 6)])
    assert [got[n]["buys"] for n in range(2, 6)] == [False, False, False, True] and "<img" not in got[2]["html"]


def test_other_lines_change_nothing(tmp_path):
    got = run(tmp_path, "Why this picture tells the news.", "SLIDE 2: the coaster again, smaller", "SLIDE 3: PICTURE | banknotes", "SLIDE 8: TYPE ONLY", "SLIDE 1: TYPE ONLY")
    assert 2 not in got and got[3] == {"job": "PICTURE", "buys": True} and got[8]["why"] == got[1]["why"] == "not an inner slide"


def test_a_page_goes_closer_on_the_covers_picture(tmp_path):
    from PIL import Image
    art = tmp_path / "cover.png"
    Image.new("RGB", (108, 135)).save(art)
    got = run(tmp_path, "SLIDE 2: PAGE | 60% 20% x1.6", "SLIDE 3: PAGE | 10% 10%", "SLIDE 4: PAGE | 50% 50% x5", art=str(art))
    assert "scale(1.6)" in got[2]["html"] and "at most 1" in got[3]["why"] and got[4]["buys"]


def test_a_slide_made_by_hand_is_never_replaced(tmp_path):
    (tmp_path / "build").mkdir()
    (tmp_path / "build/custom-2.html").write_text("mine")
    assert "its own already" in run(tmp_path, "SLIDE 2: TYPE ONLY")[2]["why"]


def test_words_are_escaped(tmp_path):
    fact = [{"id": "F1", "status": "OK", "text": "Alpha <b> 10 km"}, {"id": "F2", "status": "OK", "text": "Beta 5 km"}]
    assert "Alpha &lt;b&gt;" in run(tmp_path, "SLIDE 2: SCALE | Alpha <b> = 10 km; Beta = 5 km", facts=fact)[2]["html"]


def test_the_trials_own_labels_are_drawn(tmp_path):
    """India-EU deal, 28 December 2026: refused only because the label said "where" and its fact did not"""
    facts = [{"id": "F03", "status": "OK", "text": "The EU has agreed to provide Indian businesses more predictable access to 144 service subsectors, including IT."},
             {"id": "F04", "status": "OK", "text": "India has made similar commitments to the EU in 102 service subsectors under the agreement."}]
    line = ("SLIDE 6: SCALE | service subsectors where the EU has agreed more predictable access for Indian businesses = 144; "
            "service subsectors where India has made similar commitments to the EU = 102")
    assert "html" in run(tmp_path, line, facts=facts)[6]


def test_steps_need_a_fact_each_and_the_close_buys_nothing():
    facts = [{"id": "F01", "status": "OK", "text": "The company filed a draft with Sebi for review before a public filing."}]
    T = {"ink": "#111", "accent": "#a33", "soft": "#555"}
    page = I.steps("Company filed a draft; Sebi review; Public filing", facts, T)
    assert page.count("<b ") == 3 and "Public filing" in page
    with pytest.raises(ValueError, match="no confirmed fact"):
        I.steps("Company filed a draft; Sebi approved it", facts, T)
    assert I.read("SLIDE 8: CLOSE | one page") == [(8, "CLOSE", "one page")]
    assert I.plan("SLIDE 8: CLOSE | one page", {"slides": [{}] * 8}, {}, [])[8]["buys"] is False


def test_the_lines_opus_really_wrote_on_28_december():
    """the interior trial: three drawn lines were refused for form alone, though a confirmed fact held each"""
    f = lambda *x: [{"id": f"F{i}", "status": "OK", "text": t} for i, t in enumerate(x)]  # noqa: E731
    gold = f("Retail gold loan growth across banks and NBFCs eased to around 67% in October 2026, compared with 101% in March.")
    assert "around 67%" in I.scale("March = 101%; October 2026 = around 67%", gold, T9, None)
    split = f("Of the upcoming week's total issue amount, ₹420.79 crore is fresh equity issuance and ₹593.71 crore is offers for sale by existing shareholders.")
    I.scale("Offers for sale by existing shareholders = ₹593.71 crore; Fresh equity issuance = ₹420.79 crore", split, T9, None)
    with pytest.raises(ValueError):
        I.scale("Offers for sale by existing shareholders = ₹420.79 crore; Fresh equity issuance = ₹593.71 crore", split, T9, None)
    year = f("IPO fundraising of ₹1.93 lakh crore this calendar year is nearly 10% higher than the previous record of ₹1.76 lakh crore in 2025.")
    I.scale("2025 = ₹1.76 lakh crore; this calendar year = ₹1.93 lakh crore", year, T9, None)
    route = f("The confidential route lets issuers submit draft offer documents to Sebi for review without immediately making them publicly available, before filing an updated draft red herring prospectus.")
    I.steps("Issuer submits a draft offer document to Sebi for review; The draft is not immediately made public; Issuer files an updated draft red herring prospectus", route, T9)
    with pytest.raises(ValueError):
        I.steps("Issuer submits a draft offer document to Sebi for review; The draft is not reviewed", f("Sebi will review the draft offer document the issuer submits."), T9)


T9 = {"ink": "#111", "accent": "#a33", "soft": "#555"}


def test_a_drawing_does_not_list_its_own_words_again(tmp_path):
    rows = [{"name": "Uttar Pradesh", "value": "5,700 km"}, {"name": "Switzerland", "value": "5,500 km"}]
    scale = "SLIDE 2: SCALE | Uttar Pradesh = 5,700 km; Switzerland = 5,500 km"

    def drawn(line, **more):
        spec = {**SPEC, "slides": [dict(s, **more) if i == 1 else s for i, s in enumerate(SPEC["slides"])]}
        return I.plan(line, spec, COLOR, FACTS, None, tmp_path)[2]["html"]
    assert "g-rows" not in drawn(scale, block="rows", rows=rows)
    assert "g-rows" in drawn(scale, block="rows", rows=rows + [{"name": "Tracks in India", "value": "68,000 km"}])   # a fact the bars don't show stays


def test_bars_over_an_empty_picture_are_plain_colour(tmp_path):
    import random

    from PIL import Image
    line = "SLIDE 2: SCALE | Uttar Pradesh = 5,700 km; Switzerland = 5,500 km"
    quiet, busy = tmp_path / "quiet.png", tmp_path / "busy.png"
    Image.new("RGB", (400, 500), "#F9DEE6").save(quiet)
    random.seed(1)
    im = Image.new("L", (40, 50))
    im.putdata([random.randrange(256) for _ in range(2000)])
    im.convert("RGB").resize((400, 500), 0).save(busy)
    assert "url(" not in run(tmp_path, line, art=str(quiet))[2]["html"]
    assert "url(" in run(tmp_path, line, art=str(busy))[2]["html"]


def test_a_row_of_figures_needs_calm_ground_too():
    """the three-IPO rehearsal of 29 December: two rows stood across the picture's room because only sentences were measured"""
    s = {"heading": "One line", "copy": [{"name": "Issue size", "value": "₹429.07 crore"}, {"name": "Price band", "value": "₹252"}]}
    assert len(I.slide_words(s)) == len(I.slide_words({**s, "copy": []})) + 4
