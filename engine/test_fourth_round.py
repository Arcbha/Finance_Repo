"""The stops of batch 3's first builds (1 January 2027)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))


def test_the_cover_may_use_a_trade_word_bare_and_the_next_slide_explains_it():
    """E-720: "explain bonds at first use" on the plan's cover line stopped evening-2027-01-01-v5"""
    import edition
    bare = {"heading": "How far did government bond returns rise?"}
    body, told = {"heading": "Bond prices fell in 2026"}, {"heading": "Bond prices fell", "dek": "A bond is a loan to the government."}
    assert [n for n, _ in edition.unexplained([bare, body, {}])] == [2]
    assert edition.unexplained([bare, told, {}]) == []
    assert edition.unexplained([told, body, {}]) == []                                    # the cover told it: nothing more is asked
    assert edition.unexplained([{"heading": "The Fed raises rates"}, {}, {}]) == [(1, "The Fed")]


def test_the_map_names_the_hook_the_second_answer_wrote():
    """E-720: the second answer wrote the cover's line anew and the map kept the old hook"""
    import editorial_coordinator as ec
    before = {"structure": {"HOOK": "How far did yields rise?"}, "slides": [{"n": 1, "heading": "How far did yields rise?"}, {"n": 2}]}
    new = {"slides": [{"n": 1, "heading": "Government borrowing got costlier"}]}
    assert ec.patch_plan(before, new)["structure"]["HOOK"] == "Government borrowing got costlier"
    assert ec.patch_plan(before, {**new, "structure": {"HOOK": "x"}})["structure"]["HOOK"] == "x"
    assert ec.patch_plan(before, {"slides": [{"n": 2}]})["structure"]["HOOK"] == "How far did yields rise?"


def test_a_cover_dek_keeps_its_news_and_loses_the_textbook_line():
    import cover_build
    spec = {"options": [{"id": "a", "dek": {"lines": ["India cuts import tax on whisky.", "Customs duty is a tax on goods", "brought into a country."]}},
                        {"id": "c", "dek": {"lines": ["Customs duty is a tax on goods."]}}]}
    assert cover_build.undefined(spec) == ["a"]
    assert " ".join(spec["options"][0]["dek"]["lines"]) == "India cuts import tax on whisky."


def test_a_table_one_word_over_says_its_exemptions_shorter():
    """E-721: evening-2027-01-01-v3 stopped at 39 of 38 words"""
    import slide_build
    s = {"type": "clip", "component": "CLOSING", "block": "rows", "heading": "Sebi phases in checks on IPO money",
         "dek": "Watch the start dates to know which rules apply to an offer.", "lockedCopy": {"heading": "x"},
         "rows": [{"name": "Checking how funds are spent", "value": "30 days after publication", "change": "Some exemptions apply"},
                  {"name": "Most SME IPO changes", "value": "90 days after publication"}]}
    over = slide_build.visible_words(s) - slide_build.copy_limit(s)
    assert over == 1 and slide_build.shorter_rows(7, s, lambda: [])
    assert s["rows"][0]["change"] == "With exemptions" and len(s["rows"]) == 2


def test_two_findings_are_a_paragraph():
    """E-723: three answers brought two bullets for evening-2027-01-01-v5, and the post stopped"""
    import slide_build
    two = ["The shortfall was just short of 1% of deposits on December 30.", "Heavy borrowing and uneven cash weighed on bonds."]
    s = {"block": "bullets", "bullets": list(two), "blockFixed": True}
    assert slide_build.fill_list(s, {}, lambda: [], para=True) and s["block"] == "para" and s["copy"] == two and "bullets" not in s
    s = {"block": "bullets", "bullets": list(two)}
    assert slide_build.fill_list(s, {}, lambda: ["still wrong"], para=True) == [] and s == {"block": "bullets", "bullets": two}
    assert slide_build.fill_list(s, {}, lambda: []) == [] and s["block"] == "bullets"                    # post-market's fixed lists


def test_a_starting_rate_is_no_figure_told_twice():
    """E-723: cars went to 40% from 50%, wine to 45% from 50%"""
    import editorial
    cars, wine = (4, ["In-quota duty 40% from 50%"]), (5, ["At $15 or more 45% from 50%"])
    assert editorial.post_repeat_issues([cars, wine]) == []
    assert editorial.post_repeat_issues([cars, (5, ["Car duty falls to 40% from 50%"])])                  # the same change again
    assert editorial.post_repeat_issues([cars, (5, ["The old rate was 50%"])])


def test_a_row_under_its_own_headline_keeps_its_new_rate():
    """E-724: "$15 or more · from 50%" read as if 50% were the new duty"""
    import editorial, slide_build
    head = "Eligible Australian wine from $15 gets 45% duty"
    s = {"block": "rows", "heading": head, "rows": [
        {"name": "$5 to under $15", "value": "70%", "change": "from 75%"}, {"name": "$15 or more", "value": "45%", "change": "from 50%"}]}
    slide_build.heading_echo(s)
    assert s["rows"][1] == {"name": "$15 or more", "value": "45%", "change": "from 50%"}
    assert editorial.copy_issues([head, "$15 or more 45% from 50%"]) == []
    assert editorial.copy_issues([head, "Importers of the wine now pay 45% at the border"])


def test_a_sunset_sky_is_no_sun_disc():
    """E-724: stone steps at sunset stopped a post its reader, desk and freshness reviewer were done with"""
    import sameness
    assert not sameness.is_of("sun disc on a horizon", "stepped stone mound with a summit marker under sunset sky, top band")
    assert sameness.is_of("sun disc on a horizon", "red sun disc behind figures") and sameness.is_of("sun disc on a horizon", "sunburst rays behind headline")


def test_a_trade_deals_name_is_nobodys_phrase():
    import voice
    page = {"p1": voice.words("the india uk trade deal took effect as markets cheered the new pact")}
    assert voice.copied("Agreement: India–UK trade deal", page) == []
    assert voice.copied("markets cheered the new pact", page)


def test_a_palm_sways_for_free():
    """E-725: the palm of evening-2027-01-01-v5 was filmed for money, and the clip wrote letters across the sky"""
    import soft_motion
    assert soft_motion.kind("The palm's big green crown sways slowly a few degrees to the right and eases back.") == ("sway", "palm")
    assert soft_motion.kind("The tiger slowly raises its paw.")[0] is None


def test_a_clip_that_wrote_letters_gives_way_to_the_free_loop(tmp_path, monkeypatch):
    import json, still_cover
    monkeypatch.setattr(still_cover, "free_left", lambda d: True)
    (tmp_path / "poster.json").write_text(json.dumps({"motion": {"action": "The palm sways."}}))
    made = {"engine": "seedance", "model": "seedance-1", "ok": False, "cuts_left": [1, 2], "invents": []}
    (tmp_path / "loop.json").write_text(json.dumps(made))
    assert not still_cover.free_first(tmp_path)
    (tmp_path / "loop.json").write_text(json.dumps({**made, "invents": ["lettering the picture never had: Ruperaant"]}))
    assert still_cover.free_first(tmp_path) and json.loads((tmp_path / "poster.json").read_text())["motion"]["free"]


def test_an_hour_or_a_band_makes_no_two_pictures_the_same():
    """E-726: an oil pump, stone steps and a trolley had all become "stacked cartons in a warehouse" """
    import sameness
    carton = "stacked cartons in a warehouse"
    L = {"elements": {"E1": {"name": carton, "aliases": ["warehouse stacked with cartons and sacks, top band", "warehouse of cartons and sacks at sunset, top band",
                                                         "oil pumpjack against a sunset horizon, top band", "platform trolley carrying a bottle and two sacks, top band"]}},
         "posts": {"a": {"phrases": ["oil pumpjack against a sunset horizon, top band"], "elements": ["E1"]},
                   "b": {"phrases": ["warehouse of cartons and sacks at sunset, top band"], "elements": ["E1"]}}}
    assert sameness.unzone(L) and sameness.unzone(L) == []
    assert "E1" not in L["posts"]["a"]["elements"] and L["posts"]["b"]["elements"] == ["E1"]
    for other in ("stepped stone mound with a summit marker under sunset sky, top band", "bottle and stacked sacks on a flat trolley, top band"):
        assert sameness.match(L, other)[0] != "E1", other
    assert sameness.match(L, "cartons stacked high in a dim warehouse, foot band")[0] == "E1"


def test_lakh_crore_is_a_trillion():
    """E-727: "₹5.5 lakh crore" under the source's "5.5 trillion rupees" stopped evening-2027-01-02-v3 at its plan"""
    import fig_meaning
    assert fig_meaning.read("₹5.5 lakh crore") == fig_meaning.read("₹5.5 trillion")
    assert fig_meaning.read("₹5.5 lakh crore") != fig_meaning.read("₹5.5 crore")


def test_a_closing_line_about_the_next_slide_goes():
    """E-728: a slide ended on a line only the next one explained, and the reader asked what it meant"""
    import edition_plan as ep
    after = {"heading": "Royal Chain's owners keep their shares", "dek": "The jeweller sells only new shares."}
    here = lambda line: {"heading": "The builder's owners sell half", "dek": f"Owners get ₹60 crore. {line}", "openLine": line}  # noqa: E731
    assert ep.ahead(here("The jeweller keeps its owners' shares another way."), after)
    assert ep.ahead(here("Royal Chain keeps every one."), after)
    assert not ep.ahead(here("The builder itself gets none of that money."), after)
    assert not ep.ahead(here("The other ₹60 crore goes to the builder."), after)


def test_a_two_row_table_changes_its_look_while_the_ruled_one_rests(monkeypatch):
    """E-729: the house two-row table stood in two posts of the last five, and a third was refused for it after its reviews"""
    import compose, sameness
    s = {"block": "rows", "rows": [{"name": "Builder", "value": "₹120 crore"}, {"name": "Jeweller", "value": "₹90 crore", "change": "new shares"}]}
    assert "g-rows" in compose.block(s, {}) and "g-rows" in compose.block({**s, "rows": s["rows"] * 2}, {"tiles": True})
    tiles = compose.block(s, {"tiles": True})
    assert "g-tiles" in tiles and "g-rows" not in tiles and tiles.count("<div>") == 2 and "new shares" in tiles
    one = compose.block({"block": "rows", "rows": [{"name": "Revenue from operations, September quarter", "value": "₹142.14 crore", "change": "vs ₹121.72 crore a year earlier"}]}, {})
    assert "g-tiles" in one                                                               # E-731: squeezed to four lines in a table
    for name, rests in (("two-row data list with labels, large rupee values and thin rules", True), ("painted crown held between two hands", False)):
        compose.table_rests.cache_clear()
        monkeypatch.setattr(sameness, "ledger", lambda n=name: {"elements": {"E1": {"name": n}}, "posts": {}})
        monkeypatch.setattr(sameness, "resting", lambda slug: {"E1": ["a", "b"]})
        assert compose.table_rests("x") is rests
    compose.table_rests.cache_clear()


def test_the_footers_declared_ground_reads_with_its_ink():
    """E-730: black "Swipe →" on pink cloth, declared on a dark green near it"""
    import numpy as np
    import autofix, compose
    ink, ground, score = autofix.best_ink(np.tile([150, 110, 110], (50, 1)).astype(float), ["#000000", "#FFFFFF", "#6E5A5A", "#C08A8A"])
    assert score >= 3 and compose.contrast(ink, ground) >= 4.5


def test_a_growth_rate_its_own_figures_deny_goes():
    """E-732: 13.23% was the rise on the quarter before, printed beside last year's figure"""
    import claims, fact_pack as fp
    said = "Syncom revenue from operations rose 13.23% year-on-year to ₹142.14 crore in Q2FY27, compared with ₹121.72 crore in the corresponding quarter."
    assert fp.grown(said)[0] == "Syncom revenue from operations rose to ₹142.14 crore in Q2FY27, compared with ₹121.72 crore in the corresponding quarter."
    for right in ("Net profit rose 60.54% year-on-year to ₹26.65 crore in Q2FY27, against ₹16.60 crore in Q2FY26.", "Profit fell 20% to ₹8 crore from ₹10 crore.",
                  "Sales jumped nearly 17% to ₹142.14 crore from ₹121.72 crore.", "Profit rose 10% to ₹8 crore from ₹10 lakh."):
        assert fp.grown(right) == (right, "")
    src = ["The net profit rose 60.54% year-on-year to ₹26.65 crore during the quarter, against ₹16.60 crore in Q2FY26. The September quarter of FY27 was strong."]
    assert claims.quarter("Net profit rose to ₹26.65 crore in Q2FY27, against ₹16.60 crore in Q2FY26.", src) == []


def test_operating_profit_is_no_company():
    """E-732: "Operating profit also rose …" made "Operating" the company the next sentences were about, and three true facts were dropped"""
    import fig_meaning as fm
    src = ("# Syncom Formulations shares jump 10%.\nSyncom Formulations reported better results. The company's net profit rose to ₹26.65 crore. Operating profit also registered "
           "a strong improvement, increasing 73.53% to ₹31.93 crore from ₹18.40 crore. The improvement came with an expansion in net profit margin to 18.7% from 13.6%. "
           "Syncom Formulations had touched a high of ₹32.60.")
    assert fm.backs("Syncom Formulations operating profit increased 73.53% to ₹31.93 crore from ₹18.40 crore.", src)
    assert fm.backs("Syncom Formulations net profit margin expanded to 18.7% from 13.6%.", src)
    assert not fm.backs("Syncom Formulations operating profit decreased 73.53% to ₹31.93 crore.", src)


def test_a_chain_swings_from_its_hook_for_free():
    """E-733: a bought clip swung hook and cable too; code swings only what hangs"""
    import numpy as np
    import soft_motion as sm
    assert sm.kind("The giant gold chain sways slowly a few degrees to one side from the hook and eases back.") == ("hang", "chain")
    assert sm.kind("The chain snaps and falls.")[0] is None
    mask = np.zeros((sm.H, sm.W), "uint8")
    mask[10:330, 120:150] = 1
    for t, side in ((.25, 1), (.75, -1)):
        dx, dy = sm.bend("hang", mask, np.ones((sm.H, sm.W), np.float32), t, 6)
        assert not dy.any() and abs(dx[10:100, 135]).max() == 0 and dx[300, 135] * side > 4
    assert not sm.bend("hang", mask, np.ones((sm.H, sm.W), np.float32), 0, 6)[0].any()
