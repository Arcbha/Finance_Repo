"""E-418: the plan of evening-2026-12-24-v2 (PhonePe) filed a group of people under companies, and "IPO" read as that company cut short."""
import json

import pytest

import edition_plan
from carousel import short_names

GROUP = "IPO investors and retail investors tracking PhonePe’s fintech business"


@pytest.fixture
def post(tmp_path, monkeypatch):
    def make(subject, *facts):
        d = tmp_path / "studio/carousels/evening-2099-01-05"
        d.mkdir(parents=True, exist_ok=True)
        (d / "subject.json").write_text(json.dumps({"subject": subject}))
        (d / "notes.md").write_text("## Facts\n| key | fact | who |\n|---|---|---|\n" + "".join(f"| F0{n} | {x} | investors |\n" for n, x in enumerate(facts, 1)))
        monkeypatch.setattr(edition_plan, "subject", lambda slug: {"subject": subject})
        monkeypatch.setattr(edition_plan, "flow", lambda: type("F", (), {"ROOT": tmp_path}))
        return "evening-2099-01-05"
    return make


def test_a_group_is_moved_and_ipo_is_no_short_name():
    deep = {"companies": [GROUP]}
    assert short_names(deep["companies"], [(5, "PhonePe’s IPO funds sellers")], "")          # the refusal two paid calls could not answer
    edition_plan.ours_only(deep)
    assert deep == {"companies": [], "group": GROUP} and not short_names(deep["companies"], [(5, "PhonePe’s IPO funds sellers")], "")


def test_company_names_stay():
    deep = {"companies": ["Bharat Traders Ltd", "Muthoot Finance Ltd", "HDFC Bank", "State Bank of India"]}
    edition_plan.ours_only(deep)
    assert len(deep["companies"]) == 4 and "group" not in deep


def test_a_post_on_one_company_names_that_one(post):
    slug = post("How IPO-bound PhonePe became profitable", "PhonePe reported a ₹201 crore net profit.")
    assert not edition_plan.too_few(slug, {"companies": ["PhonePe Ltd"]})
    assert not edition_plan.too_few(slug, {"companies": [], "group": GROUP})
    assert edition_plan.too_few(slug, {"companies": []})


def test_a_sector_post_still_names_the_companies_its_facts_give(post):
    slug = post("Gold loan lenders cut limits", "Muthoot Finance Ltd lends less.", "Manappuram Finance Ltd fell 3%.")
    assert edition_plan.too_few(slug, {"companies": ["Muthoot Finance"]}) and edition_plan.too_few(slug, {"companies": [], "group": "gold borrowers"})
    assert not edition_plan.too_few(slug, {"companies": ["Muthoot Finance", "Manappuram Finance"]})
