"""Whose figure it is, read from one list of an article's names. The sentences are shortened from saved articles; the wrong names are made up
for the test."""
import pytest

import fact_pack
import fig_meaning as fm

BAJAJ = ("# Small-cap stock Bajaj Healthcare share price soars after ace investor Vijay Kedia picks 3% stake\n2026-12-16\n\n"
         "Bajaj Healthcare shares rose on Tuesday. Vijay Kedia and Kedia Securities acquired a combined 2.9% stake in the company through bulk deals. "
         "Together, the purchases amounted to 9.79 lakh shares, and the combined transaction value was approximately ₹38.5 crore.\n\n"
         "Bajaj Healthcare reported its results in November. Operating income rose. The EBITDA margin expanded to 18.2%. "
         "Profit after tax (PAT) increased 26.9% year-on-year to ₹14.1 crore.")
OTHER = "# Markets\n\nThe profit of most lenders rose, and further gains are likely as operating costs fall."
SHUKRA = ("# Multibagger stock sets board meeting date\n\nShukra Medtech will hold a board meeting on December 23. Further, the board will also "
          "consider a dividend of ₹0.50 per share.")
BELRISE = ("# This small-cap auto stock surged since listing\n\nBelrise Industries shares hit a record. Belrise shares have tripled. Analyst Gaurav Sharma of Globe Capital "
           "likes Belrise.\n\nThe reaction followed the company's announcement that it had agreed to acquire AE Group, a Spanish aerostructures "
           "manufacturer, from European platform CAPZA for approximately ₹900 crore.")
ARC = ("# Prasaditya ARC files IPO papers with Sebi to raise ₹500 crore\n\nPrasaditya ARC has filed its papers with market regulator Sebi to raise "
       "up to ₹500 crore.\n\nDisclaimer: The views are those of the SEBI-registered Research Analyst and not of the paper.")
HOUSE = "# Lenders report\n\nHDFC Bank posted a profit of ₹18,000 crore. HDFC Life posted a profit of ₹500 crore."
GOLD = ("# Gold price forecast: can it recover?\n\nKitco News spoke to an expert. The metal is out of favour. After a long rally, gold has declined "
        "around 14% this year.")


def backs(fact, article):
    return fm.backs(fact, article, fact_pack.NOT_FIGURES, (article, OTHER))


@pytest.mark.parametrize("fact,article", [
    ("Bajaj Healthcare's profit after tax increased 26.9% year-on-year to ₹14.1 crore.", BAJAJ),
    ("Vijay Kedia and Kedia Securities acquired a combined 2.9% stake in Bajaj Healthcare for approximately ₹38.5 crore.", BAJAJ),
    ("Shukra Medtech's board will consider a dividend of ₹0.50 per share.", SHUKRA),
    ("Belrise Industries agreed to acquire AE Group, a Spanish aerostructures manufacturer, for approximately ₹900 crore.", BELRISE),
    ("Prasaditya ARC filed papers with Sebi to raise up to ₹500 crore.", ARC),
    ("HDFC Bank posted a profit of ₹18,000 crore.", HOUSE), ("HDFC Life posted a profit of ₹500 crore.", HOUSE),
    ("Gold has declined around 14% in 2026.", GOLD)])
def test_a_true_fact_finds_its_owner(fact, article):
    assert backs(fact, article)


@pytest.mark.parametrize("fact,article", [
    ("SEBI-registered Research Analyst filed papers with Sebi to raise up to ₹500 crore.", ARC),
    ("HDFC Life posted a profit of ₹18,000 crore.", HOUSE), ("HDFC Bank posted a profit of ₹500 crore.", HOUSE),
    ("Kitco News has declined around 14% in 2026.", GOLD),
    ("Bajaj Healthcare's profit after tax increased 29.6% year-on-year to ₹14.1 crore.", BAJAJ)])
def test_another_name_or_figure_is_refused(fact, article):
    assert not backs(fact, article)
