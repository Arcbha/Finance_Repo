"""E-334: a brand list owns no figure after it, and a company's own advertisement is no page advert (Pernod, V1 story 2)"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fact_pack as fp  # noqa: E402
import fig_meaning as fm  # noqa: E402

SOURCE = ("# Absolut Vodka-maker Pernod Ricard India confidentially files IPO papers with Sebi\n2026-12-21T13:03:35+05:30\n\n"
          "The Indian subsidiary of French spirits major Pernod Ricard, known for its Absolut Vodka, Jameson whiskey and other popular "
          "alcohol brands, has filed its draft IPO papers confidentially with market regulator Sebi, according to a newspaper "
          "advertisement published by the company. Pernod has operated in India for more than 30 years and employs more than 1,300 "
          "people. It sells 32 brands, including Royal Stag, Blenders Pride, Imperial Blue, 100 Pipers, Chivas Regal, Jameson and "
          "\u200cAbsolut, \u2060and has a production network comprising 20 sites, according to its website.")
FACT = ("Pernod Ricard in India sells 32 brands, including Royal Stag, Blenders Pride, Imperial Blue, 100 Pipers, Chivas Regal, "
        "Jameson and Absolut, and has a production network comprising 20 sites, according to its website.")


def test_the_last_brand_of_a_list_does_not_own_the_next_figure():
    owners = dict(fm.named_clauses(FACT))
    assert "pernod" in owners["and has a production network comprising 20 sites"]
    assert owners["Absolut"] == {"absolut"}                      # the list items keep their own names


def test_a_figure_after_a_list_is_backed_by_the_same_line_in_the_article():
    assert fm.backs(FACT, SOURCE, fp.NOT_FIGURES)
    # a different count is still refused
    assert not fm.backs(FACT.replace("20 sites", "25 sites"), SOURCE, fp.NOT_FIGURES)


def test_a_list_without_a_figure_after_it_changes_nothing():
    owners = dict(fm.named_clauses("Tata Motors sells cars, including Nexon, Punch and Harrier, which rose 12% in sales."))
    assert owners  # reads without error; the clause after the list is not bare, so the list ends there


def test_a_company_advertisement_is_article_text_and_the_page_advert_is_not():
    assert not fp.ALONE.search("Acme Ltd filed its papers with Sebi, according to a newspaper advertisement published by the company.")
    assert fp.ALONE.search("Advertisement")
    assert fp.ALONE.search("Shares rose 5%. Advertisement continues below")


def test_a_true_fact_with_no_figure_takes_the_articles_sentence_with_the_advertisement():
    fact = ("Pernod Ricard India has filed its draft IPO papers confidentially with Sebi, as well as stock exchanges BSE and NSE, "
            "according to a newspaper advertisement published by the company.")
    got = fp.own_words(fact, SOURCE, [])
    assert got.startswith("The Indian subsidiary of French spirits major Pernod Ricard") and "advertisement" in got
