"""what a slide's words may not claim beyond the article, and what the words step checks before the cover call is paid (E-316, E-317)"""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import claims  # noqa: E402
import clear_copy  # noqa: E402
import edition  # noqa: E402

LUPIN = ("# Lupin sells Brazilian arm\n2026-12-20\n\nLupin has agreed to sell its Brazilian subsidiary to Biolab Farma, a wholly owned subsidiary of Biolab & Co. "
         "Lupin and Biolab plan to collaborate to ensure continued access to select Lupin medicines in Brazil.")
BANK = ("# Lender pauses fee rise\n2026-12-20\n\nThe bank said existing borrowers will keep their current interest rate until March. "
        "The bank may keep its branch network unchanged next year. Deposits fell because savers moved money into mutual funds.")


def found(line, article):
    return claims.stronger({"block": "para", "copy": [line]}, [article])


@pytest.mark.parametrize("line, article", [
    ("Brazilian customers keep their supply.", LUPIN),
    ("Access to Lupin medicines in Brazil is guaranteed.", LUPIN),
    ("The branch network stays unchanged next year.", BANK),
    ("Depositors' money is always safe.", BANK),
])
def test_a_promise_the_article_does_not_make_is_refused(line, article):
    assert any("promises more" in x for x in found(line, article))


@pytest.mark.parametrize("line, article", [
    ("Lupin and Biolab plan to ensure continued access to select medicines in Brazil.", LUPIN),
    ("Existing borrowers keep their current interest rate until March.", BANK),
    ("Watch whether the bank keeps its branches.", BANK),
    ("The bank may keep its branch network unchanged next year.", BANK),
])
def test_what_the_article_says_may_be_said(line, article):
    assert not found(line, article)


CASH = ("# Banks short of cash\n2026-12-21\n\nThe RBI kept the repo rate at 6% this month. Banks provide eligible government securities as collateral "
        "and must repay the borrowed funds at the end of the agreed period.")


@pytest.mark.parametrize("line", [
    "The repo rate is unchanged at 6%.",
    "Banks hand over government bonds, which are loans, as a guarantee.",
    "A loan secured by property costs less than one without it.",
])
def test_a_rate_left_alone_and_a_pledge_are_no_promise(line):
    """rehearsal of evening-2026-12-21-v5: the plain words for collateral were refused twice, so the post stopped at its slide words"""
    assert not found(line, CASH)
    assert found("Your deposits are guaranteed.", CASH) and found("Banks keep their funding.", CASH)


def test_so_needs_a_cause_the_article_gives():
    assert any("cause" in x for x in found("The buyer is a wholly owned subsidiary of Biolab & Co, so Lupin agreed to sell its Brazilian subsidiary.", LUPIN))
    assert not found("Savers moved money into mutual funds, so deposits fell.", BANK)
    assert not found("Existing borrowers keep their current interest rate until March, so your monthly payment needs no new budget.", BANK)


def test_a_why_is_the_articles_reason_and_not_the_fact_again():
    page = ("# Prices and oil\n2026-12-21\n\nRetail inflation accelerated to 6.17% in November. Vegetables cost far more than a year ago. The index covers food and fuel. "
            "Elevated oil prices renewed concerns over the import bill on Monday.")
    row = {"id": "F01", "text": "Retail inflation accelerated to 6.17% in November", "status": "OK", "verified_in": ["S01"]}
    r = clear_copy.carry([{**row, "why": "Elevated oil prices renewed concerns over the import bill"}], {"S01": page})[0]
    assert "why" not in r and "oil prices" in r["background"]
    r = clear_copy.carry([{**row, "why": "Retail inflation accelerated in November"}], {"S01": page})[0]
    assert "why" not in r and "background" not in r
    near = page.replace("Vegetables cost far more", "It rose because vegetables cost far more")
    r = clear_copy.carry([{**row, "why": "vegetables cost far more than a year ago"}], {"S01": near})[0]
    assert r["why"].startswith("vegetables")


def test_the_group_may_be_named_in_a_list_as_well():
    who = edition.norm("gold borrowers")
    assert not edition.group_named(who, {"heading": "Loans slow", "dek": "Banks lend less.", "copy": ["Prices fell."]})
    assert edition.group_named(who, {"heading": "Loans slow", "dek": "Banks lend less.", "bullets": ["Gold borrowers get smaller loans"]})
    assert edition.group_named(who, {"heading": "Loans slow", "dek": "Banks lend less.", "copy": ["Gold borrowers get smaller loans"]})


def test_a_deal_keeps_no_date_its_article_does_not_give():
    import fact_pack
    page = "# Lupin sells Brazilian arm\n2026-12-20T11:51:16+05:30\n\nLupin has agreed to sell its Brazilian subsidiary to Biolab Farma for $40 million."
    ask = lambda text, page=page: fact_pack.check([{"id": "F01", "text": text, "sources": ["S01"]}], {"S01": page}, True, True)[0]  # noqa: E731
    r = ask("Lupin agreed to sell its Brazilian subsidiary to Biolab Farma for $40 million (announced 20 December 2026).")
    assert r["status"] == "OK" and r["text"] == "Lupin agreed to sell its Brazilian subsidiary to Biolab Farma for $40 million."
    r = ask("Lupin agreed on 20 December 2026 to sell its Brazilian subsidiary to Biolab Farma for $40 million.")
    assert r["status"] == "OK" and "December" not in r["text"]
    told = page + " The deal was signed on 20 December."
    assert "20 December 2026" in ask("Lupin agreed on 20 December 2026 to sell its Brazilian subsidiary to Biolab Farma for $40 million.", told)["text"]
    price = "# Lupin shares\n2026-12-21T16:00:00+05:30\n\nLupin shares closed at ₹2,100 on Monday."
    assert "21 December 2026" in ask("Lupin shares closed at ₹2,100 on 21 December 2026.", price)["text"]


def test_the_words_step_asks_what_the_dry_run_would_refuse():
    import slide_build
    s = {"type": "clip", "who": "shareholders", "fact": "Lupin sold a unit.", "heading": "Lupin sells a unit", "dek": "A buyer takes it.", "copy": ["Lupin sold it. Buy now."]}
    said = " ".join(slide_build.edition_faults(2, s))
    assert "affected group (shareholders)" in said and "advice or certainty" in said


def test_the_reviewer_is_not_told_a_nearby_line_is_the_cause(monkeypatch):
    import cold_read
    import fact_pack
    page = ("# Prices and oil\n2026-12-21\n\nRetail inflation accelerated to 6.17% in November. Vegetables cost far more than a year ago. The index covers food and fuel. "
            "Elevated oil prices renewed concerns over the import bill on Monday.")
    row = {"id": "F01", "text": "Retail inflation accelerated to 6.17% in November", "status": "OK", "verified_in": ["S01"],
           "why": "Elevated oil prices renewed concerns over the import bill"}
    monkeypatch.setattr(clear_copy, "on", lambda slug: True)
    monkeypatch.setattr(clear_copy, "pack_rows", lambda slug: [row])
    monkeypatch.setattr(fact_pack, "source_texts", lambda slug: {"S01": page})
    assert [x.strip().split(":")[0] for x in cold_read.desk_context("x")["F01"]] == ["background"]


def test_a_true_line_in_other_words_is_no_promise():
    """Lupin's fourth run stopped on the first line, which the article backs (E-318)"""
    page = LUPIN + " Following the divestment, Lupin will continue to serve the Brazilian market through a dedicated local affiliate."
    assert not found("Brazilian customers will still be served through a separate local company after the sale.", page)
    assert not found("After the divestment, Lupin will keep serving the Brazilian market through a dedicated local affiliate.", page)
    assert found("Brazilian customers keep their supply.", page)


VOTE = "# Merger vote\n2026-12-20\n\nShareholders approved the merger with 92% of votes. Investors cheered the plan and the stock rose 4%."


@pytest.mark.parametrize("line, article, wrong", [
    ("Shareholders in Lupin Ltd back a sale of its Brazilian arm.", LUPIN, True),
    ("Investors welcomed the Brazilian sale.", LUPIN, True),
    ("Shareholders backed the merger.", VOTE, False),
    ("Investors cheered the plan.", VOTE, False),
    ("Shareholders rejected the merger.", VOTE, True),
    ("Shareholders give up a business Lupin has owned since 2015.", LUPIN, False),
    ("The bank backs its customers.", BANK, False),
])
def test_the_group_decides_only_what_the_article_says_it_decided(line, article, wrong):
    assert any("decide or react" in x for x in found(line, article)) is wrong


def test_code_settles_an_unbacked_line_without_another_call():
    s = {"block": "para", "copy": ["Lupin has agreed to sell its Brazilian subsidiary. Brazilian customers keep their supply."]}
    assert claims.settle(s, [LUPIN]) and s["copy"] == ["Lupin has agreed to sell its Brazilian subsidiary."]
    s = {"block": "para", "copy": ["Shareholders in Lupin Ltd back a sale of its Brazilian arm to Biolab Farma."]}
    assert claims.settle(s, [LUPIN]) and s["copy"] == ["Shareholders in Lupin Ltd see a sale of its Brazilian arm to Biolab Farma."]
    s = {"block": "para", "copy": ["Biolab Farma is owned by Biolab & Co, so Lupin agreed to sell its Brazilian subsidiary."]}
    assert claims.settle(s, [LUPIN]) and s["copy"] == ["Biolab Farma is owned by Biolab & Co. Lupin agreed to sell its Brazilian subsidiary."]
    s = {"block": "para", "copy": ["Brazilian customers keep their supply."]}
    assert claims.settle(s, [LUPIN], "Lupin has agreed to sell its Brazilian subsidiary") and s["copy"] == ["Lupin has agreed to sell its Brazilian subsidiary."]
    good = {"block": "para", "copy": ["Lupin has agreed to sell its Brazilian subsidiary."]}
    assert claims.settle(good, [LUPIN]) == [] and good["copy"] == ["Lupin has agreed to sell its Brazilian subsidiary."]


def test_what_a_reader_keeps_in_mind_is_no_promise():
    """the old pre-market post of 23 December was refused for "the figure owners keep in mind", in three replays (E-329)"""
    article = "The company will buy back shares at Rs 425 each. The stock closed at Rs 343.75."
    fine = ("The buyback price is higher than the last close, which is the figure owners keep in mind.", "Shareholders keep an eye on the record date.",
            "The buyback keeps the focus on cash.", "Owners keep the buyback price in view.")
    assert not any("promises more" in x for line in fine for x in found(line, article))
    assert any("promises more" in x for x in found("Shareholders keep their dividend in full.", article))


def test_the_readers_own_group_is_named_by_its_noun():
    """six slides each had to print "Indian retail investors" in full (midday-2026-12-20-v3, E-377)"""
    who = edition.norm("Indian retail investors")
    on = lambda text, w=who: edition.group_named(w, {"heading": text, "dek": ""})  # noqa: E731
    assert on("NSE added 1 crore investors") and on("An investor can open two accounts")
    assert not on("Foreign investors sold shares") and not on("Big institutional investors sold") and not on("The market fell")
    assert on("Foreign investors sold while small investors bought")
    assert not on("Exporters gained", edition.norm("Indian importers")) and on("Importers pay more", edition.norm("Indian importers"))
    assert not on("Investors sold", edition.norm("Vedanta Aluminium investors")) and not on("Investors sold", edition.norm("bond investors"))


def test_a_mark_that_was_crossed_is_not_cut_out_of_its_sentence():
    """"registered with NSE crossed as of December 17." was left when the heading's figure went (E-378)"""
    import slide_build
    s = {"heading": "The accounts passed 28 crore", "dek": "One investor, two accounts.", "copy": ["The accounts registered with NSE crossed 28 crore as of December 17."]}
    slide_build.heading_echo(s)
    assert "crossed as of" not in s["copy"][0]
    fell = {"heading": "Gold falls 4% to $3,700", "dek": "", "copy": ["Spot gold fell 4% on Tuesday as the dollar rose."]}
    slide_build.heading_echo(fell)
    assert fell["copy"] == ["Spot gold fell on Tuesday as the dollar rose."]


def test_a_cause_says_which_way_it_went():
    import editorial
    bad = lambda x: bool(editorial.cause_issues([(4, x)]))  # noqa: E731
    assert bad("On 16 December the yield rose. Oil prices and US yields made bonds less attractive.")
    assert bad("Interest rates hurt home buyers.")
    assert not bad("Costlier oil and higher US yields made these bonds less attractive.")
    assert not bad("Rebounding oil prices and US yields weighed on bonds.")
    assert not bad("The Fed raised interest rates by 0.25 points.")
    assert not bad("Their interest rates help show how much it could save.")


def test_a_sum_in_words_is_the_same_sum_with_the_sign():
    slide = lambda fact: {"title": "Banks run over ₹3 trillion short", "dek": "Cash is tight.", "fact": fact, "who": "banks"}  # noqa: E731
    bad = lambda s: [x for x in edition.copy_errors(1, s) if "outside fact" in x]  # noqa: E731
    assert not bad(slide("the deficit widened to more than 3 trillion rupees last week"))
    assert not bad(slide("the deficit widened to Rs 3 trillion"))
    assert bad(slide("the deficit widened to $3 trillion")) and bad(slide("the deficit widened to 4 trillion rupees"))


def test_a_sum_leaves_with_its_currency_or_not_at_all():
    import slide_build
    line = "Certificates worth 6.7 trillion rupees mature before the year ends."
    s = {"heading": "Banks had 6.7 trillion rupees due", "dek": "", "copy": [line]}
    slide_build.heading_echo(s)
    assert "worth rupees" not in s["copy"][0]


def test_a_coming_day_takes_no_year_already_gone():
    import fact_pack
    page = "# Banks\n2026-12-21T14:40:15+05:30\n\nCertificates worth 6.7 trillion rupees are due to mature between December 21 and March 31, a tight period."
    fix = lambda x, p=page: fact_pack.without_wrong_year(x, p)  # noqa: E731
    assert fix("Certificates are due to mature between December 21 and March 31, 2026, a tight period.") == "Certificates are due to mature between December 21 and March 31, a tight period."
    assert fix("Results are due on 24 December 2026.") == "Results are due on 24 December 2026."
    assert fix("The bill due on 31 March 2026 was paid.", page + " It fell due on 31 March 2026.") == "The bill due on 31 March 2026 was paid."
    assert fix("Shares rose on 5 February 2026.") == "Shares rose on 5 February 2026."


def test_the_second_figure_has_the_first_ones_verb():
    """a true "declined 22% over the past month" was dropped from Patanjali's facts (evening-2026-12-19-v2, E-386)"""
    import fig_meaning
    way = lambda x: [f["dir"] for f in fig_meaning.read(x) if f["unit"] == "%"]  # noqa: E731
    assert way("The stock declined around 6% over the past week and 22% over the past month.") == ["-", "-"]
    assert way("Shares rose 6% in a week, and 22% in a month.") == ["+", "+"]
    assert way("Shares fell 6%. About 22% over the month was the average.") == ["-", None]
    assert way("Shares fell 6%, and 22% of holders sold.") == ["-", None]
    assert way("Shares rose 6% but fell 22% in a month.") == ["+", "-"]
    assert way("Shares did not fall 6% in a week and 22% in a month.") == [None, None]


def test_repetition_never_takes_a_figure_its_sentence_needs():
    """Archit 25 Dec 23:23 IST: removing a repeated figure must not delete an essential one (E-387)"""
    import slide_build
    def body(line, heading):
        s = {"heading": heading, "dek": "", "copy": [line]}
        slide_build.heading_echo(s)
        return s["copy"][0]
    for line, heading in (("Certificates of deposit worth 6.7 trillion rupees mature from December 21.", "Banks had 6.7 trillion rupees due"),
                          ("The RBI lent banks nearly 5 trillion rupees over the past two weeks.", "RBI lends 5 trillion rupees"),
                          ("Small investors together held 11.3% of the company in September.", "Small investors own 11.3%"),
                          ("The company must spend at least 75% of the full sum.", "Patanjali Foods must spend 75%"),
                          ("The shares fell more than 5% in the morning session.", "Acme falls 5%"),
                          ("The duty would ease to 17% after both sides sign.", "US duty may fall to 17%"),
                          ("A lender may give up to 85% of the gold's value.", "Loans of 85% are back"),
                          ("The yield moved from 6.85% to 6.91% over the week.", "Yield at 6.85%"),
                          ("The bank set aside 40 crore rupees for bad loans.", "₹40 crore set aside for bad loans")):
        assert body(line, heading) == line, line
    assert body("Spot gold fell 4% on Tuesday as the dollar rose.", "Gold falls 4%") == "Spot gold fell on Tuesday as the dollar rose."
    assert body("The ₹341.5 crore order is due in 16 months.", "Voltamp gets ₹341.5 crore order") == "The order is due in 16 months."
    assert body("An 8% rise in fuel prices hurt airlines this week.", "Fuel rises 8%") == "A rise in fuel prices hurt airlines this week."


NOD = ("# Deal cleared\n2026-12-21\n\nThe Competition Commission of India cleared Acme's purchase of Beta Steel on Monday. The scheme got the nod of 96% of members at a meeting. "
       "The listing of the new unit is subject to approval by the Reserve Bank of India.")


def test_a_true_approval_is_never_weakened_or_reworded():
    """"Regulators approved the purchase" came out as "Regulators saw the purchase" where the article names the regulator (E-388)"""
    for line in ("Regulators approved the purchase of Beta Steel.", "Shareholders approved the scheme with 96% of votes.", "Regulators have approved the purchase."):
        s = {"block": "para", "copy": [line + " Acme makes steel."]}
        assert not any("decide or react" in x for x in found(line, NOD)), line
        claims.settle(s, [NOD])
        assert s["copy"][0].startswith(line)
    own = {"block": "para", "copy": ["Customers approved the new tariff."], "fact": "`F02` | Customers approved the new tariff in a vote | users | S01"}
    claims.settle(own, ["# Tariff\n2026-12-21\n\nThe tariff was put to users on Monday."])
    assert own["copy"] == ["Customers approved the new tariff."]


def test_an_approval_that_is_only_awaited_is_none():
    only = NOD.split("The scheme")[0].replace("cleared Acme's purchase of Beta Steel on Monday", "is reviewing the purchase") + "The purchase is subject to approval by the regulator."
    assert any("decide or react" in x for x in found("Regulators approved the purchase of Beta Steel.", only))
    s = {"block": "para", "copy": ["Acme will buy Beta Steel. Regulators approved the purchase of Beta Steel."]}
    claims.settle(s, [only])
    assert "saw" not in s["copy"][0] and "approved" not in s["copy"][0]
    assert not any("decide or react" in x for x in found("Regulators will approve or refuse the purchase.", only))


def test_lakh_crore_is_one_unit_and_account_twos_lines_keep_their_figures():
    """finding A2-20261225-a-repeated-figure-is-cut-from-sentences-that-need-it, the saved Vedanta line among them (E-387)"""
    import slide_build
    def body(heading, line, dek=""):
        s = {"heading": heading, "dek": dek, "block": "para", "copy": [line]}
        slide_build.heading_echo(s)
        return s["copy"][0]
    for h, x in (("Small investors held 11.3% of Vedanta Aluminium Metal", "Nearly 20 lakh small investors together held 11.3% of Vedanta Aluminium Metal."),
                 ("Banks bid for the ₹1 lakh crore", "The RBI will inject ₹1 lakh crore into the banking system."),
                 ("Tax take rises to ₹1.9 lakh crore", "The government collected ₹1.9 lakh crore in GST during November alone."),
                 ("Sale raises $1.5 billion", "The parent takes $1.5 billion from the sale of its shares.")):
        assert body(h, x, "Nearly 20 lakh small holders shared that stake.") == x
    assert body("Market cap hits ₹6.68 lakh crore", "NSE's market value has climbed to ₹6.68 lakh crore this week alone.") == "NSE's market value has climbed this week alone."
    assert body("Banks need ₹3.06 lakh crore", "Banks were short of ₹3.06 lakh crore on Thursday as taxes were paid.") == "Banks were short on Thursday as taxes were paid."


@pytest.mark.parametrize("line", ["The regulator approved the ₹720 crore IPO.", "The market regulator has approved the IPO, so shares can be sold."])
def test_the_regulator_is_the_body_the_article_names(line):
    """finding A2-20261225-a-regulator-approval-is-reworded-to-saw (E-388)"""
    s = {"block": "para", "copy": [line], "fact": ""}
    claims.settle(s, ["# X\n2026-12-20T10:00:00+05:30\n\nSEBI approved the ₹720 crore IPO of Acme Gold on Thursday. CCI cleared the merger."])
    assert "saw" not in s["copy"][0] and "approved" in s["copy"][0]
    s = {"block": "para", "copy": ["The market regulator has approved the merger."], "fact": ""}
    assert claims.stronger(s, ["# X\n2026-12-20T10:00:00+05:30\n\nThe two banks want to merge."])


def test_a_figure_that_is_the_subject_stays():
    """Account 2 on the saved midday-2026-12-01: "The 27% counts all of the tax" lost its subject (E-389)"""
    import slide_build
    def body(heading, line):
        s = {"heading": heading, "dek": "", "block": "para", "copy": [line]}
        slide_build.heading_echo(s)
        return s["copy"][0]
    for h, x in (("Rents climb 8%", "The 8% covers homes only, not offices or shops."), ("Tax take is 27%", "The 27% counts all of the tax paid this year."),
                 ("Fund returns 12%", "That 12% came mostly from two bank shares."), ("Duty of 17%", "This 17% cuts the price gap with rivals.")):
        assert body(h, x) == x
    assert body("Fuel rises 8%", "The 8% rise hurt airlines more than railways.") == "The rise hurt airlines more than railways."
    assert body("Voltamp gets ₹341.5 crore order", "The ₹341.5 crore export order is due in 16 months.") == "The export order is due in 16 months."


def test_a_bond_is_explained_by_its_own_borrower():
    """"government bonds (loans to a government or company)" on postmarket-2026-12-16-v2 (E-390)"""
    def said(line):
        s = [{"type": "cover"}, {"type": "slide", "copy": [line]}]
        edition.explain(s)
        assert not any("bond" in t for _, t in edition.unexplained(s))
        return s[1]["copy"][0]
    assert "government bonds (loans to a government)" in said("Funds sold government bonds on Tuesday.")
    assert "Corporate bonds (loans to a company)" in said("Corporate bonds were sold on Tuesday.")
    assert "bonds (loans to a government or company)" in said("Funds sold bonds on Tuesday.")


def test_a_count_in_words_and_in_digits_is_one_count():
    """the plan of midday-2026-12-20-v3 stopped between "a crore people in eight months" and "1 crore people in 8 months" (E-391)"""
    pack = {"F01": {"text": "NSE's investor base crossed 14 crore, adding one crore investors in eight months."}}
    for heading in ("NSE adds a crore people in eight months", "NSE adds 1 crore people in 8 months"):
        s = {"cite": "F01", "heading": heading, "copy": ["8 months for a crore people."]}
        claims.set_right(s, pack)
        assert s["heading"] == "NSE adds 1 crore people in eight months"
        assert s["copy"] == ["Eight months for 1 crore people."] and s.get("worked") == ["1"]
    for text in ("NSE adds a crore people in 9 months", "Sales rose 8% in 18 months", "Half a crore people joined"):
        s = {"cite": "F01", "heading": text}
        claims.set_right(s, {"F01": {"text": "Sales rose 8% in eight months."}})
        assert s["heading"] == text
    s = {"cite": "F01", "heading": "Profit doubles in 8 months"}
    claims.set_right(s, {"F01": {"text": "Profit doubled in 8 months, after eight months of losses."}})
    assert s["heading"] == "Profit doubles in 8 months"


def test_a_price_beside_its_move_may_go():
    """the saved postmarket-2026-12-21-v2 stopped at slide words: "up 15.6% at ₹279 on Monday" kept the heading's price (E-392)"""
    import slide_build
    def body(line):
        s = {"heading": "Belrise Industries shares close at ₹279", "dek": "", "block": "para", "copy": [line]}
        slide_build.heading_echo(s)
        return s["copy"][0]
    assert body("The stock ended up 15.6% at ₹279 on Monday, its biggest gain since listing.") == "The stock ended up 15.6% on Monday, its biggest gain since listing."
    for line in ("The company sold new shares at ₹279 to large funds.", "Each holder was paid at ₹279 a share in cash."):
        assert body(line) == line


def test_a_move_without_its_direction_stays_off_the_slides():
    """"shares closed 0.61% at ₹308.40", as the article printed it, left a question no rewording could answer (midday-2026-12-26-v7)"""
    import fact_pack
    page = "# Bank\n2026-12-26T14:40:15+05:30\n\nBank shares closed 0.61% at ₹308.40 per share on NSE on Thursday, December 24. Shares of the rival ended 2% at ₹90."
    ask = lambda text: fact_pack.check([{"id": "F01", "text": text, "sources": ["S01"]}], {"S01": page}, True, True)[0]  # noqa: E731
    row = ask("Bank shares closed 0.61% at ₹308.40 per share on NSE on Thursday, December 24.")
    assert (row["text"], row["status"]) == ("Bank shares closed at ₹308.40 per share on NSE on Thursday, December 24.", "OK")
    for x in ("Shares closed 0.61% lower at ₹308.40.", "Shares fell and closed 0.61% at ₹308.40.", "Shares ended the day up 2% at ₹90.",
              "The stake ended at 12% on Friday.", "The bond traded at 7% on Friday.", "Shares closed −0.61% at ₹308.40."):
        assert fact_pack.without_blind_move(x) == x
    assert fact_pack.without_blind_move("Shares ended the week about 2 per cent at ₹90.") == "Shares ended the week at ₹90."
