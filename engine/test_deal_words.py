"""A deal that is not done yet is told as not done, in every line (switch 38_deal_words, E-662), and what the trial of 30 December taught on type and repairs (E-663 to E-665). Offline."""
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "engine")]
import art_direction as A  # noqa: E402
import claims  # noqa: E402
import deal_words as W  # noqa: E402
import repair_round  # noqa: E402

TEXT = ("# Zen Group to own 62% stake in Acme Bank\n\nAcme Bank said its board had approved a proposal that would see Zen Group increase its stake in the lender from 24.9% to 62% through a ₹53,180 crore "
        "capital infusion. Zen Bank will invest up to $5.7 billion in fresh equity capital. This includes fresh equity of up to ₹53,180 crore. "
        "The latest transaction will require regulatory and shareholder approvals.")
ROWS = [{"id": "F01", "status": "OK", "sources": ["S01"], "cited": ["S01"], "text": "Acme Bank's board approved a proposal for Zen Group to raise its stake from 24.9% to 62% through a ₹53,180 crore capital infusion."},
        {"id": "F02", "status": "OK", "sources": ["S01"], "cited": ["S01"], "text": "Zen Bank will invest up to $5.7 billion in Acme Bank fresh equity capital."},
        {"id": "F03", "status": "OK", "sources": ["S01"], "cited": ["S01"], "text": "Zen Bank will make an open offer to eligible public shareholders of Acme Bank for up to 26% of its share capital."},
        {"id": "F04", "status": "OK", "sources": ["S01"], "cited": ["S01"], "text": "Acme Bank's board can have up to 15 directors and those nominated by Zen Bank will comprise the majority of the directors."},
        {"id": "F05", "status": "OK", "sources": ["S01"], "cited": ["S01"], "text": "Acme Bank's stock closed at ₹21.71, lower than the transaction price of ₹22.1 per share."}]


@pytest.fixture
def pack():
    got = {r["id"]: r for r in claims.keep_condition(json.loads(json.dumps(ROWS)), {"S01": TEXT})}
    assert W.pending(got)
    return got


@pytest.fixture
def on(monkeypatch):
    monkeypatch.setattr(W, "on", lambda slug: True)
    monkeypatch.setattr(W, "articles", lambda slug: [TEXT])


def post(*slides):
    return {"slug": "x", "slides": [{"type": "cover", "dek": "Acme Bank stock closed at ₹21.71, under ₹22.1."}, *slides, {"type": "end", "dek": "More on banks."}]}


def test_one_disclaimer_excuses_no_other_line(pack):
    spec = post({"heading": "The deal still needs regulatory and shareholder approvals", "dek": "Zen Bank will buy new Acme Bank shares."},
                {"heading": "Acme Bank will have a Zen Bank majority of directors"})
    assert [n for n, _ in W.sure(spec, pack)] == [2, 3]


def test_a_line_is_softened_only_where_it_is_about_the_deal(pack):
    spec = post({"heading": "Acme Bank shareholders get a chance to sell in an open offer", "dek": "Zen Bank will offer to buy shares from eligible public shareholders."},
                {"heading": "Acme Bank is set to receive Zen Bank capital", "dek": "You’ll see the next step. Markets will open on Friday."})
    assert W.sure(spec, pack, change=True) == []
    a, b = spec["slides"][1:3]
    assert a == {"heading": "Acme Bank shareholders could get a chance to sell in an open offer", "dek": "Zen Bank would offer to buy shares from eligible public shareholders."}
    assert b == {"heading": "Acme Bank would receive Zen Bank capital", "dek": "You’ll see the next step. Markets will open on Friday."}


def test_a_settled_deal_keeps_its_will():
    done = {r["id"]: r for r in ROWS}
    assert W.sure(post({"heading": "Acme Bank will have a Zen Bank majority of directors"}), done) == []


def test_a_ceiling_keeps_up_to():
    spec = post({"rows": [{"name": "Fresh money", "value": "₹53,180 crore"}]}, {"dek": "It may bring up to ₹53,180 crore, not ₹9,000 crore."})
    assert [(n, x.strip()) for n, x in W.ceilings(spec, [TEXT])] == [(2, "₹53,180 crore")]
    W.ceilings(spec, [TEXT], change=True)
    assert spec["slides"][1]["rows"][0]["value"] == "Up to ₹53,180 crore" and W.ceilings(spec, [TEXT]) == []


def test_what_is_told_twice_is_named_and_stops_nothing(pack, on):
    spec = post({"rows": [{"name": "New money", "value": "Up to ₹53,180 crore"}]}, {"bullets": ["Closed at ₹21.71.", "Deal price ₹22.1."]},
                {"copy": ["Up to $5.7 billion is planned."]}, {"block": "para", "dek": "Zen Bank appointees will hold most seats, including executive positions.", "copy": ["Zen Bank nominees are set to be the majority, including executive roles."]},
                {"block": "para", "dek": "Food prices rose 9.04% on a year earlier in towns.", "copy": ["Food prices rose 6.74% on a year earlier in villages."]})
    said = W.unclear("x", spec["slides"])
    assert "cover has printed" in said[3][0] and "another currency" in said[4][0] and "one point in two lines" in said[5][0] and 2 not in said and [x[:12] for x in said[6]] == ["ends without"]          # no second line in two wordings; that it ends on nothing is another matter (E-696)
    assert 3 not in W.problems("x", spec, pack) and not any("slide 3" in x for x in W.stops("x", spec, pack))


def test_the_render_stops_a_sure_line_and_a_cover_is_mended_where_it_stands(pack, on):
    spec = post({"heading": "Zen Bank will choose most Acme Bank directors"})
    assert any("tells the deal as settled" in x for x in W.stops("x", spec, pack))
    opt = {"id": "a", "claim": {"lines": ["Acme Bank stock closes", "*below* deal price"]}, "dek": {"lines": ["Zen Bank will buy new shares", "of Acme Bank at ₹22.1 each."]}}
    assert W.cover("x", opt, pack) and opt["dek"]["lines"][0] == "Zen Bank would buy new shares" and opt["claim"]["lines"][1] == "*below* deal price"


def test_a_repair_cannot_bring_the_sure_line_back(pack, on):
    s = {"type": "cover", "cite": "F05", "dek": "x"}
    now = {"claim": ["Acme Bank stock"], "dek": ["Acme Bank stock is under ₹22.1."]}
    assert "settled" in repair_round.cover_against(s, now, {"dek": ["Zen Bank will buy new Acme Bank shares."]}, pack, "x")
    assert not repair_round.cover_against(s, now, {"dek": ["Zen Bank would buy new Acme Bank shares."]}, pack, "x")


ORDER = {"shows": "Five empty chairs line its upper side. Three are violet and stand together; two are aqua.", "crop": "five chairs are whole",
         "relations": ["Three of the five visible chairs are violet", "Two of the five visible chairs are aqua"], "visible": ["a table"]}


def test_a_split_nobody_gave_cannot_be_counted():
    o = json.loads(json.dumps(ORDER))
    assert W.counted(o, "Those nominated will comprise the majority of the directors.")
    text = json.dumps(o).lower()
    assert "five" not in text and "three" not in text and "most of the chairs are violet" in text and "out of the frame" in text
    same = json.loads(json.dumps(ORDER))
    assert W.counted(same, "Three of the five directors are nominees.") == "" and same == ORDER
    gates = {"relations": ["The gap is one finger wide"], "shows": "One gate"}
    assert W.counted(gates, "x") == ""


def test_off_changes_nothing(pack):
    spec = post({"heading": "Zen Bank will choose most Acme Bank directors"})
    was = json.dumps(spec)
    assert not W.on("x") and W.ask("x") == "" and W.mend("x", spec, pack) == [] and W.problems("x", spec, pack) == {} and W.stops("x", spec, pack) == []
    assert W.cover("x", {"dek": {"lines": ["Zen Bank will buy"]}}, pack) == [] and json.dumps(spec) == was


# ------------------------------------------------------------------ repairs from the saved answers
def test_a_picture_is_ordered_again_from_the_saved_creative_answer(tmp_path, monkeypatch):
    monkeypatch.setattr(A, "ROOT", tmp_path)
    monkeypatch.setattr(A, "on", lambda *a: True)
    d = tmp_path / "studio/carousels/x"
    d.mkdir(parents=True)
    spec = {"slides": [{}, {}, {"pictureOrder": {"relations": []}, "art": "old", "seedreamAssets": ["a.png"]}]}
    monkeypatch.setattr(A, "prepare", lambda slug, s, nums=None: s["slides"][2].update(pictureOrder={"relations": ["The right post is shorter"]}, art="new"))
    assert not A.order_again("x", spec, 3)
    (d / "picture-orders.json").write_text("{}")
    assert A.order_again("x", spec, 3)
    assert spec["slides"][2] == {"pictureOrder": {"relations": ["The right post is shorter"]}, "art": "new", "seedreamAssets": ["a.png"]}
    monkeypatch.setattr(A, "prepare", lambda *a, **k: None)          # an answer that gives no order leaves the slide as it was
    was = json.dumps(spec)
    assert not A.order_again("x", spec, 3) and json.dumps(spec) == was


def test_a_lost_picture_whose_cut_moves_is_not_bought(tmp_path, monkeypatch):
    (tmp_path / "build").mkdir()
    page = lambda at: (tmp_path / "build/slides.html").write_text(f'<section id="s2"><img></section><section id="s3"><img style="object-position: 50% {at}%;"></section>')  # noqa: E731
    page(43)
    (tmp_path / "carousel.json").write_text(json.dumps({"slides": [{}, {"pictureOrder": {}}, {"pictureOrder": {"relations": ["x"]}}]}))
    monkeypatch.setattr(repair_round, "compose_slides", lambda slug, nums: page(0) and "")
    assert repair_round.recut(tmp_path, "x", {3: []}) == [3]
    page(43)
    monkeypatch.setattr(repair_round, "compose_slides", lambda slug, nums: page(44) and "")
    assert repair_round.recut(tmp_path, "x", {3: []}) == []


def test_short_list_lines_take_the_room_before_the_dek_shrinks():
    pw = pytest.importorskip("playwright.sync_api")
    import compose
    from assets import launch
    html = ('<style>p{font-size:28px;line-height:1.38}.cz-col{height:600px;display:flex;flex-direction:column;overflow:hidden;width:900px}.cz-picbox{flex:1 1 auto;min-height:240px}'
            '.g-dek{font-size:30px;flex:0 0 auto}.g-bul>p{padding:18px 0}.cz-text{flex:0 0 auto}</style><section class="cz"><div class="cz-col"><div class="cz-text"><p class="g-dek">'
            'A line under the headline</p><div class="g-bul g-body"><p>One</p><p>Two</p><p>Three</p></div></div><div class="cz-picbox"></div></div></section>')
    size = "s => parseFloat(getComputedStyle(document.querySelector(s)).fontSize)"
    with pw.sync_playwright() as p:
        b = launch(p)
        g = b.new_page()
        for opened, least in ((True, 29), (False, 0)):
            g.set_content(html)
            g.evaluate(compose.FIT_JS, opened)
            assert g.evaluate(size, ".g-dek") >= 28 or not opened
            assert (g.evaluate(size, ".g-bul>p") >= least) and (opened or g.evaluate(size, ".g-bul>p") <= 28)
        b.close()


def test_asking_what_is_wrong_changes_nothing(pack, on):
    """own_checks once mended while it judged: preflight then saw no change and saved none (rehearsal of 31 December)"""
    import slide_build
    spec = post({"heading": "Zen Bank will choose most Acme Bank directors", "dek": "x", "cite": "F04"})
    was = json.dumps(spec)
    assert any("settled" in x for x in slide_build.own_checks(spec, [2], pack, slide_build.layouts())[2]) and json.dumps(spec) == was


def test_mending_leaves_the_cover_to_its_own_lines(pack, on):
    spec = post({"heading": "Zen Bank will choose most Acme Bank directors", "rows": [{"name": "New money", "value": "₹53,180 crore"}]})
    spec["slides"][0]["dek"] = "Zen Bank will buy new Acme Bank shares."
    assert len(W.mend("x", spec, pack)) == 1
    assert spec["slides"][0]["dek"] == "Zen Bank will buy new Acme Bank shares." and spec["slides"][1]["rows"][0]["value"] == "Up to ₹53,180 crore"


# ------------------------------------------------------------------ what a figure stands on, and where a fact comes from (E-667, E-668)
MORE = (TEXT + " “The transaction is expected to increase Acme Bank’s pro forma net worth from ₹53,268 crore to ₹1.2 trillion,” Acme Bank said. However, Zen Bank’s stake could rise to 71.42% if the entire "
        "26% of the shares are tendered in the open offer. Acme Bank's deposits rose 9% last year.")


def test_a_fact_is_added_word_for_word_and_a_stake_nobody_explains_is_held(pack):
    rows = list(pack.values())
    was = json.dumps(rows)
    new = W.supported(rows, {"S01": MORE})[len(json.loads(was)):]
    assert json.dumps(rows[:len(json.loads(was))]) == was                             # no saved fact is widened
    got = {r["reason"]: r for r in new}
    assert set(got) == {"deal_term", "unexplained_stake", "worked_out"}               # last year's deposits are no term of the deal
    assert got["deal_term"]["quote"] in MORE and "₹1.2 trillion (₹1.2 lakh crore)" in got["deal_term"]["text"]
    assert got["unexplained_stake"]["status"] == "HELD" and "71.42%" in got["unexplained_stake"]["text"]
    assert "₹0.39 (39 paise), or 1.8%" in got["worked_out"]["text"] and got["worked_out"]["worked_from"] == "F05"
    assert W.supported(rows, {"S01": MORE.replace("71.42%", "88%")})[-1]["status"] == "OK"        # 62 and 26 are 88


def test_nothing_is_added_to_a_settled_deal():
    rows = json.loads(json.dumps(ROWS))
    assert W.supported(rows, {"S01": MORE}) == ROWS


def test_pro_forma_stays_and_net_worth_is_after_all_liabilities(on, pack, monkeypatch):
    monkeypatch.setattr(W, "articles", lambda slug: [MORE])
    spec = post({"block": "para", "heading": "New money", "copy": ["Net worth, assets minus debts, would rise from ₹53,268 crore to ₹1.2 lakh crore."]})
    assert [n for n, _ in W.footing(spec, [MORE])] == [2, 2]
    W.mend("x", spec, pack)
    assert "assets minus liabilities" in spec["slides"][1]["copy"][0]
    assert "pro forma" in " ".join(W.problems("x", spec, pack)[2]) and any("pro forma" in x for x in W.stops("x", spec, pack))
    spec["slides"][1]["copy"] = ["Pro forma net worth would rise from ₹53,268 crore, as if the deal were done."]
    assert not W.footing(spec, [MORE])


@pytest.mark.parametrize("line,right", [("Shareholders could sell up to 26% of the bank.", "Shareholders could together sell up to 26% of the bank."),
                                        ("Shareholders could together sell up to 26% of the bank.", None), ("The offer covers up to 26% of the bank.", None), ("Holders may sell their shares.", None)])
def test_the_offer_is_capped_and_not_each_holder(line, right):
    spec = post({"block": "para", "heading": "An open offer", "copy": [line]})
    assert bool(W.footing(spec, [MORE])) == bool(right)
    W.footing(spec, [MORE], change=True)
    assert spec["slides"][1]["copy"][0] == (right or line)


# ---- the insurance trial (E-675)
CLAIMS = ("Their average rises with the age of the claim, which the report said suggests that \"larger, contested claims remain unresolved the longest\". The report said reserves rose to ₹91,927 crore.")


def test_what_the_report_only_suggests_is_told_so(on, monkeypatch):
    monkeypatch.setattr(W, "articles", lambda slug: [CLAIMS])
    line = "The report says larger, disputed claims stay open longest. More follows."
    spec = post({"block": "rows", "heading": "Old claims", "dek": line, "rows": [{"name": "All", "value": "₹91,927 crore"}]})
    assert W.surer(spec, [CLAIMS]) and any("suggested" in x for x in W.stops("x", spec, {})) and "suggests" in " ".join(W.problems("x", spec, {})[2])
    W.mend("x", spec, {})
    assert spec["slides"][1]["dek"] == "The report suggests larger, disputed claims stay open longest. More follows." and not W.stops("x", spec, {})
    for fine in ("The report says reserves rose to ₹91,927 crore.", "The report suggests larger, contested claims remain unresolved the longest.", "Larger claims are paid by four insurers."):
        assert not W.surer(post({"block": "para", "heading": "x", "copy": [fine]}), [CLAIMS])


def test_a_measure_the_heading_gave_is_not_told_in_every_row(on, monkeypatch):
    monkeypatch.setattr(W, "articles", lambda slug: [])
    rows = [{"name": "Four state-run insurers: share of pending motor claims", "value": "half"}, {"name": "20 private insurers: share of pending motor claims", "value": "the other half"}]
    spec = post({"block": "rows", "heading": "Four state-run insurers carry half the pending motor claims", "rows": rows})
    W.mend("x", spec, {})
    assert [r["name"] for r in spec["slides"][1]["rows"]] == ["Four state-run insurers", "20 private insurers"]
    assert not W.one_measure({"heading": "Four insurers carry half", "rows": [{"name": f"{x}: share of pending motor claims"} for x in "AB"]})            # the heading does not say it
    assert not W.one_measure({"heading": "Pending motor claims", "rows": [{"name": "A: pending claims"}, {"name": "B: motor claims"}]})                    # two measures


def test_a_difference_without_its_figure_goes_to_the_writer(on):
    rows = [{"name": "State-run insurers", "value": "Paid more than premium"}, {"name": "Private insurers", "value": "about 74%"}]
    got = W.unclear("x", [{"type": "cover"}, {"heading": "Claims reached 110.3% of premium", "dek": "Private insurers lead on another measure.", "block": "rows", "rows": rows}, {"type": "end"}])
    assert len(got[2]) == 2 and "what" in got[2][0] and "figure" in got[2][1]
    assert not W.unclear("x", [{"type": "cover"}, {"heading": "Two halves", "dek": "Their totals also differ by ₹9,181 crore.", "block": "rows", "rows": [{"name": "A", "value": "yes"}, {"name": "B", "value": "no"}]}, {"type": "end"}])


# ---- E-724: proposed, approved by some, completed: one cast, three states
STATES = {"pending": "The latest transaction will require regulatory and shareholder approvals.",
          "half": "The Reserve Bank of India approved the transaction on Monday. It still needs shareholder approval before completion.",
          "done": "The transaction was completed on Monday after all approvals were received, and Zen Group now owns 62% of Acme Bank."}
LINES = [("Zen Bank will buy new Acme Bank shares", "pending half"), ("Zen Group owns 62% of Acme Bank", "pending half"), ("Zen Group now controls Acme Bank", "pending half"), ("Zen Group buys a 62% stake in Acme Bank", "pending half"),
         ("Acme Bank has a new Japanese owner", "pending half"), ("Zen Group took its Acme Bank stake to 62%", "pending half"), ("Zen Group completes its purchase of Acme Bank shares", "pending half"),
         ("Regulators have cleared Zen Group's 62% stake in Acme Bank", "pending"), ("Shareholders have approved Zen Group's 62% stake in Acme Bank", "pending half"), ("Zen Group seals the Acme Bank deal", "pending half"),
         ("Zen Group would own 62% of Acme Bank", ""), ("Acme Bank backs a proposed 62% stake", ""), ("Acme Bank's board approved Zen Group's plan to own 62%", ""), ("Zen Group owns 24.9% of Acme Bank", ""),
         ("Acme Bank stock closed below the Zen Group deal price", ""), ("Zen Group wants to control Acme Bank", "")]


@pytest.mark.parametrize("line,held", LINES)
@pytest.mark.parametrize("state", STATES)
def test_one_cast_three_states(line, held, state):
    import status_words
    text = TEXT[:TEXT.index("The latest transaction")] + STATES[state]
    got = {r["id"]: r for r in claims.keep_condition(json.loads(json.dumps(ROWS)), {"S01": text})}
    assert bool(W.pending(got)) == (state != "done")
    spec = post({"heading": line})
    assert bool(W.sure(spec, got) or status_words.faults({"slides": [{}, spec["slides"][1]]}, [text], got, {"S01": text})) == (state in held.split()), line


@pytest.mark.parametrize("was,now", [("While Zen Bank owns over 50%, it gets all the seats.", "If Zen Bank owned over 50%, it would get all the seats."), ("While Zen Bank owns 24.9%, others own more.", "While Zen Bank owns 24.9%, others own more.")])
def test_a_condition_is_told_as_one(was, now):
    assert W.soften(was) == now
