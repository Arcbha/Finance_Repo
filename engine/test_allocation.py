"""engine/allocation.py: every slide its own story before any copy or picture (audit of 22 and 23 December; cases R01, R02, R08, R09)."""
import allocation as al
import early_checks as ck
import editorial_coordinator as ec

HEAD = "| id | fact | who | src | sup | status |\n|---|---|---|---|---|---|\n"
# the verified facts of premarket-2026-12-23, as its notes.md holds them
DEC23 = HEAD + """| F01 | Vedanta Aluminium Metal's board approved a ₹3,400 crore share buyback at ₹425 per share on Tue 22 Dec 2026. | x | S07 | — | OK |
| F03 | Vedanta Aluminium fixed Tue 29 Dec 2026 as the record date for its ₹3,400 crore share buyback. | x | S07 | — | OK |
| F05 | Vedanta Aluminium shares closed 0.39% lower at ₹343.75 per share on Tue 22 Dec 2026. | x | S06 | S07 | OK |
| F09 | Harsha Upadhyay of Kotak Mahindra Mutual Fund held 3.59 million shares in Sagar Defence. | x | S04 | — | OK |
| F11 | AMD shares plunged 8% on Tue 22 Dec 2026 amid the semiconductor selloff. | x | S01 | — | OK |
| F12 | Brent crude climbed above $91 a barrel on Tue 22 Dec 2026, extending gains on Middle East tensions. | x | S03 | — | OK |
| F14 | Nifty 50 closed at 25,465.20 on Tue 22 Dec 2026, down 97.35 points or 0.38%. | x | S09 | — | OK |
| F90 | GIFT Nifty was at 25,478.00, -0.04% vs previous close of 25,488.00 | x | Groww market data | — | OK |
"""


def plan(*cites):
    return {"slides": [{"n": i, "cite": c} for i, c in enumerate(cites, 1)]}


def test_r01_the_same_brent_fact_on_two_body_slides_is_refused():
    as_built = plan("F14", "F12", "F11", "F14", "F01", "F05", "F12", None)
    said = al.check(as_built, DEC23)
    assert any(x.startswith("slide 7: main fact F12 is already slide 2's") and "F09" in x for x in said)
    assert al.check(plan("F14", "F12", "F11", "F14", "F01", "F09", "F03", None), DEC23) == []      # a second development of a told story


def test_r02_a_chip_line_on_the_oil_slide_is_refused():
    facts = ("South Korea's Kospi declined 2.2% as chip stocks came under pressure.", "Brent crude climbed above $91 a barrel on Middle East tensions.")
    slides = [{"title": "Chip selloff reaches Asia"}, {"heading": "Kospi falls 2.2%", "fact": facts[0], "block": "para", "copy": ["Asian chip makers slipped."]},
              {"heading": "Brent crude puts India's import bill in focus", "fact": facts[1], "block": "bullets",
               "bullets": ["Brent crude holds above $91", "Chip shares across Asia", "Middle East tensions lift crude", "Watch paint and airline costs"]}, {}]
    said = al.strangers(slides)
    assert list(said) == [3] and len(said[3]) == 1 and "Chip shares across Asia" in said[3][0]


# R09
def test_r09_too_few_stories_shorten_the_post_instead_of_padding_it():
    assert al.slides(DEC23) == (8, 5)                                   # five stories and one second development fill six body slides
    lines = DEC23.splitlines(keepends=True)
    four = "".join(x for x in lines if not x.startswith("| F09"))
    assert al.slides(four) == (7, 4)
    three = "".join(x for x in lines if not x.startswith(("| F09", "| F11")))
    assert al.slides(three) == (6, 3)


def test_a_market_wrap_is_two_stories_and_one_company_is_one():
    notes = HEAD + ("| F01 | Kospi declined 2.2% as chip stocks came under pressure. | x | S12 | — | OK |\n"
                    "| F02 | Brent crude climbed above $91 a barrel. | x | S12 | — | OK |\n"
                    "| F03 | Vedanta Aluminium approved a buyback. | x | S13 | — | OK |\n| F04 | Vedanta Aluminium closed lower. | x | S14 | — | OK |\n")
    assert al.stories(notes) == [["F01"], ["F02"], ["F03", "F04"]]


def test_the_support_facts_are_the_same_storys_and_open_to_the_words():
    slides = [{}, *({"cite": c, "fact": ec.fact_with_values(ec.fact_text(DEC23, c))} for c in ("F12", "F01")), {}]
    al.record(slides, DEC23)
    assert slides[1]["allocation"]["support"] == [] and slides[2]["allocation"]["support"] == ["F03", "F05"]
    assert len(al.support(slides[2])) == 2 and "29 Dec 2026" in al.support(slides[2])[0]
    assert "₹343.75" in slides[2]["fact"]


def test_two_slides_of_one_story_share_out_its_facts():
    """premarket-2026-12-23: the buyback and the share price slide were handed the same two facts, an open door to printing one line twice"""
    notes = DEC23 + "| F02 | Vedanta Aluminium's buyback covers up to 8 crore equity shares. | x | S06 | S07 | OK |\n"
    slides = [{}, {"cite": "F01"}, {"cite": "F05"}, {}]
    al.record(slides, notes)
    got = [s["allocation"]["support"] for s in slides[1:3]]
    assert sorted(got) == [["F02"], ["F03"]]


def test_three_wall_street_closes_are_one_story():
    """test 21: Nasdaq, S&P 500 and Dow filled three of four story slides"""
    row = "| {} | {} on Thu 17 Dec 2026. | x | S04 | M01 | OK |\n"
    notes = HEAD + "".join(row.format(f"F{i:02}", t) for i, t in enumerate((
        "Nasdaq Composite closed at 24,420.18", "S&P 500 closed at 7,196.60", "Dow Jones Industrial Average closed at 48,973.79",
        "Sensex closed at 83,586.55", "Nifty IT fell 1.2%"), 1))
    assert al.stories(notes) == [["F01", "F02", "F03"], ["F04"], ["F05"]]


def test_the_size_is_saved_for_pre_market_only(tmp_path, monkeypatch):
    import reserve_stories as rs
    monkeypatch.setattr(rs, "ROOT", tmp_path)
    for slug in ("premarket-2026-12-23", "postmarket-2026-12-23"):
        (tmp_path / "studio/carousels" / slug).mkdir(parents=True)
        al.settle(slug, "".join(x for x in DEC23.splitlines(keepends=True) if not x.startswith("| F09")))
    assert rs.slides_of("premarket-2026-12-23") == 7 and rs.slides_of("postmarket-2026-12-23") is None


def test_the_plan_prompt_says_whose_story_each_fact_is():
    assert "[F01, F03, F05]" in ck.plan_text(DEC23)
