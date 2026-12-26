"""a repair keeps both halves of a comparison and the sentence an "it" leans on (E-457); a cover picture stands clear of its words (E-458)"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import cover_build as cb  # noqa: E402
import repair_round as rr  # noqa: E402
import slide_build  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402

CYCLE = "Its cash conversion cycle, from paying for stock to collecting cash, was 33 days."
PEERS = "Peers averaged 60 days, according to the CareEdge industry report."


def test_one_half_of_a_comparison_never_gives_way():
    s = {"block": "para", "heading": "Acme recovers cash faster than peers", "copy": [f"{CYCLE} {PEERS}"],
         "fact": "F09 | Acme had a cash conversion cycle of 33 days, compared with a peer average of 60 days."}
    assert rr.half_of_comparison(s, CYCLE) and rr.half_of_comparison(s, PEERS)
    assert not rr.half_of_comparison(s, "A shorter cycle means cash returns sooner.")            # no figure: it may go
    assert not rr.half_of_comparison({**s, "copy": [CYCLE]}, CYCLE)                              # nothing beside it to compare with
    assert not rr.half_of_comparison({**s, "fact": "F09 | Acme had a peer average of 60 days."}, CYCLE)   # not this slide's own figure
    assert rr.without_worn(s, [{"what": f"reader: “{CYCLE}” — which year?", "worn": True}]) == []


def test_a_worn_line_without_its_own_figure_still_goes():
    line = "Oil prices and US yields made bonds less attractive."
    s = {"block": "para", "copy": ["On 16 December, India's bond yield rose about 0.02 points to 7.2115%. " + line]}
    assert rr.without_worn(s, [{"what": f"reader: “{line}” — which way?", "worn": True}])


def test_a_sentence_another_one_leans_on_is_not_cut():
    names = "Its shareholders can track the cash conversion cycle, from paying for stock to collecting cash."
    puts = "The CareEdge industry report puts it at 33 days, against a 60-day peer average."
    assert slide_build.leans_back([names, puts], 0)
    assert not slide_build.leans_back([names, puts], 1)
    assert not slide_build.leans_back([CYCLE, PEERS], 0)
    assert not slide_build.leans_back(["The board met.", "It will meet again in May."], 0)       # opens with "It": the company, as a rule


def cover(draw):
    page = Image.new("RGB", (cb.W, cb.H), (200, 220, 240))
    draw(ImageDraw.Draw(page))
    return page


def option():
    return {"id": "a", "label": {"x": 56, "y": 132, "size": 28, "text": "25 December"},
            "claim": {"x": 56, "y": 222, "size": 88, "lines": ["Acme files", "for a sale", "of shares"]},
            "dek": {"x": 56, "y": 560, "size": 44, "lines": ["Buyers wait for the price."]}}


def test_a_subject_under_the_words_moves_down_as_far_as_plain_ground_allows():
    page = cover(lambda d: [d.ellipse((200, 420, 900, 1100), fill=(200, 60, 40)), d.rectangle((300, 700, 800, 760), fill=(20, 20, 20))])
    o = option()
    after, note = cb.make_room(o, page)
    assert note and 108 < o["art"]["shift"] <= cb.SHIFT


def test_a_subject_is_never_shown_a_second_time_at_the_top():
    page = cover(lambda d: d.polygon([(540, 100), (240, 1300), (840, 1300)], fill=(200, 60, 40)))
    assert cb.goes_on(page, 96) and not cb.goes_on(page, 276)
    o = option()
    assert cb.make_room(o, page)[1] is None and "shift" not in (o.get("art") or {})


def test_a_chain_from_the_edge_goes_on():
    page = cover(lambda d: d.rectangle((700, 0, 720, 600), fill=(200, 150, 40)))
    assert cb.goes_on(page, 276)


def test_a_picture_whose_clip_passed_stays_where_it_is(tmp_path):
    page = cover(lambda d: [d.ellipse((200, 420, 900, 1100), fill=(200, 60, 40)), d.rectangle((300, 700, 800, 760), fill=(20, 20, 20))])
    (tmp_path / "poster.html").write_text('<img id="art" src="/x.png">')
    assert not cb.filmed_as_is(tmp_path, "x.png")                    # no clip yet
    (tmp_path / "loop.json").write_text('{"ok": false}')
    assert not cb.filmed_as_is(tmp_path, "x.png")                    # refused: it may move
    (tmp_path / "loop.json").write_text('{"ok": true}')
    assert cb.filmed_as_is(tmp_path, "x.png") and not cb.filmed_as_is(tmp_path, "another.png")
    assert cb.make_room({**option(), "art": {"stays": True}}, page) == (page, None)


LENDING = "The share of lending services nearly doubled, from 9.49% to 18.45%."


def test_a_share_of_nothing_is_held_and_every_named_whole_passes():
    """the reader asked "share of what?" in three looks; the article never says (evening-2026-12-24-v2, E-459)"""
    import fact_pack
    import meaning_words
    for text in (LENDING, "PhonePe's share of lending services nearly doubled to 18.45% in H1FY27 from 9.49%."):
        assert meaning_words.share_of_nothing(text) == "lending services"
        row = fact_pack.check([{"id": "F04", "text": text, "sources": ["S01"]}], {"S01": "PhonePe reported its H1FY27 results. " + LENDING}, single_source=True, dates=True)[0]
        assert row["status"] == "HOLD" and row["reason"] in ("share_of_what", "word_not_in_source")
    for text in ("Lending services' share of PhonePe's revenue nearly doubled to 18.45% from 9.49%.", "Lending services' share of it nearly doubled, from 9.49% to 18.45%.",
                 "The share of the top 50 districts in new NSE registrations declined from 38.7% to 36.6%.", "Its share of UPI payments rose to 48%.",
                 "The share of women investors rose to 24.8%.", "The company's market share rose to 1.9%.", "The share of lending services was unchanged."):
        assert meaning_words.share_of_nothing(text) == ""


def test_a_question_no_wording_can_answer_replaces_the_line_at_once(tmp_path, monkeypatch):
    s = {"block": "para", "heading": "PhonePe grows", "copy": ["Lending's share of the business nearly doubled, to 18.45% from 9.49%."], "fact": "F04"}
    monkeypatch.setattr(rr, "worn", lambda d: {1: []})
    monkeypatch.setattr(rr, "finished_words", lambda d, spec: {})
    monkeypatch.setattr(slide_build, "facts", lambda slug: {})
    asked = lambda fact: rr.replaced_not_explained(tmp_path, {"slides": [{**s, "fact": fact}]},  # noqa: E731
                                                   [rr.finding("copy", f"reader: “{s['copy'][0]}” — share of what?", 1)])
    monkeypatch.setattr(rr, "fact_rows", lambda s, pack: [s["fact"]])
    assert "Do not explain it again" in asked(LENDING)[0]["what"]
    assert "Do not explain" not in asked("Lending services' share of revenue nearly doubled to 18.45% from 9.49%.")[0]["what"]


def test_slide_three_never_gets_the_strip_layout():
    """the cover's object comes back whole there (evening-2026-12-24-v2, E-480)"""
    import slide_fields
    slides = [{"type": "cover", "layout": "full-bleed-caption"}] + [{"block": "para", "picture": {"kind": "literal"}} for _ in range(6)] + [{"type": "end"}]
    for first in ("stack-top-left", "split-vertical", "inset-zoom", "stack-bottom"):
        made = json.loads(json.dumps(slides))
        made[1]["layout"] = first
        slide_fields.fill_layouts("midday-2099-01-05", made)
        assert made[2]["layout"] not in ("statement", first)


def test_a_term_told_beside_itself_is_explained_and_that_level_is_no_lost_figure():
    """evening-2026-12-24-v4 slide 7 was refused six times on these two (E-482)"""
    import edition
    said = lambda t: edition.unexplained([{}, {"block": "para", "heading": "A", "dek": "B", "copy": [t]}])  # noqa: E731
    assert said("The one-year implied yield, the extra cost of fixing a future dollar rate, fell on 24 December.") == []
    assert said("The bond yield, the highest since the start of June, rose again.") and said("The bond yield fell on 24 December.")
    lost = slide_build.LOST_FIGURE.search
    assert not lost("The rate crossed below that level on 24 December 2026.")
    assert lost("The rate crossed below on 24 December.") and lost("Oil crossed above the week") and lost("Shares fell to of their value")


def test_words_that_run_out_at_the_bottom_move_up_together():
    """36 px too low would have bought a second creative call (evening-2026-12-24-v4, E-483)"""
    o = {"id": "c", "label": {"x": 60, "y": 780, "size": 28, "text": "24 December"}, "claim": {"x": 60, "y": 830, "size": 96, "lines": ["Rupee", "slips", "again"]},
         "dek": {"x": 60, "y": 1136, "size": 44, "w": 900, "lines": ["one", "two", "three"]}}
    up = cb.lifted(o)
    assert cb.box(up["dek"], "dek")[1] + cb.box(up["dek"], "dek")[3] == cb.H - cb.FOOT - 6
    assert {o[k]["y"] - up[k]["y"] for k in ("label", "claim", "dek")} == {42}                # the gaps stay
    far = {**o, "label": {**o["label"], "y": 140}, "claim": {**o["claim"], "y": 200}}
    assert cb.lifted(far)["claim"]["y"] == 200 and cb.lifted(far)["dek"]["y"] == 1094         # a block far above stays
    fine = {**o, "dek": {**o["dek"], "y": 1000}}
    assert cb.lifted(fine) == fine


def test_a_ground_is_never_named_after_a_thing():
    """"The lemon field stays still": the clip grew lemons over the headline (midday-2026-12-24-v3, E-484)"""
    import creative_director as cd
    for was, now in (("The lemon field, all the text, and her head stay still", "The plain background, all the text, and her head stay still"),
                     ("the turmeric field and the lower text band", "the plain background and the lower text band"),
                     ("the flat pale blue field", "the plain background"), ("the sea-blue backdrop", "the plain background")):
        assert cd.plain_ground(was) == now
    for real in ("Two oranges roll on the table", "the wheat field sways", "the brick wall stays", "waves cross the sea", "the green phone tilts"):
        assert cd.plain_ground(real) == real


def test_a_drawn_skyline_of_bars_is_no_photo_of_a_street():
    """one merged name stopped a finished post (midday-2026-12-24-v3, E-485); the same look twice is still one element"""
    import sameness
    bars = "skyline of bars along the foot"
    L = {"elements": {"E008": {"name": bars, "aliases": ["glass office towers at dusk", "bar skyline along the foot"], "concepts": []},
                      "E041": {"name": "top-left headline stack over body", "aliases": ["glass office building photo above the headline"], "concepts": []}},
         "posts": {"a": {"phrases": ["glass office towers at dusk"], "elements": ["E008"]}, "b": {"phrases": ["bar skyline along the foot"], "elements": ["E008"]}}}
    sameness.unzone(L)
    towers = L["posts"]["a"]["elements"][0]
    assert towers not in ("E008", "E041") and L["posts"]["b"]["elements"] == ["E008"]
    assert sameness.match(L, "skyline of rising bars along the foot")[0] == "E008"
    assert sameness.match(L, "tall glass office towers at dusk")[0] == towers
    assert sameness.match(L, "tree-lined road beside glass office towers")[0] != "E008"
    assert sameness.unzone(L) == []


def test_a_head_cut_off_moves_the_cut_and_buys_nothing(tmp_path):
    """the clerk's whole head was in the picture (midday-2026-12-19-v3, E-486)"""
    import compose
    says = lambda x: rr.cut_moves([rr.finding("picture", "desk: " + x, 3)])  # noqa: E731
    assert says("Reframe the picture so the clerk's whole head shows; the top edge currently cuts off his forehead.") == -1
    assert says("The lower edge cuts off the feet; show the whole figure.") == 1
    for other in ("Redo or recrop the picture so the cut-off black shapes above the ribbon disappear, keeping dancer and tanker.",
                  "Replace the tail-fluke picture with the cover's hands and liquid-filled phone in a new pose, shown uncropped.",
                  "Redraw the picture to show the cover's winged car in a new pose beside the signing hand. Remove the cropped orange sliver.",
                  "The picture shows a crop field under a full moon.", "Show who gets the full amount."):
        assert says(other) == 0
    Image.new("RGB", (1080, 1350)).save(tmp_path / "a.png")
    assert compose.nudged(tmp_path / "a.png", 1080 / 517, 45, -30) == 26              # 155 px up of the 833 cut away
    assert compose.nudged(tmp_path / "a.png", 1080 / 517, 5, -30) == 0 and compose.nudged(tmp_path / "a.png", 0.8, 45, -30) == 45


def test_an_amount_a_slide_never_prints_is_not_told_twice(tmp_path):
    """120 and 60 crore were read as 180 told twice (midday-2026-12-25-v4, E-487)"""
    import cold_read
    sellers = {"type": "photo", "heading": "Its sellers", "rows": [{"name": "A", "value": "up to ₹120 crore"}, {"name": "B", "value": "₹1,060.50 crore"}]}
    offer = {"type": "photo", "heading": "Two kinds of shares", "rows": [{"name": "Offer for sale", "value": "up to ₹180 crore"}]}
    (tmp_path / "carousel.json").write_text(json.dumps({"slides": [{"type": "cover"}, sellers, offer]}))
    told = lambda figure: cold_read.told_twice({"repeats": [{"slides": [2, 3], "figure": figure, "why": "again"}]}, tmp_path)  # noqa: E731
    assert told("up to ₹180 crore") == [] and told("₹1,060.5 crore") == []
    assert told("₹800") and told("sellers are paid") and told("₹180 crore / offer")      # on neither slide, or an idea: still counted
    offer["dek"] = "₹120 crore goes to one holder."
    (tmp_path / "carousel.json").write_text(json.dumps({"slides": [{"type": "cover"}, sellers, offer]}))
    assert told("₹120 crore")


def test_a_slide_picture_is_ordered_in_the_shape_it_is_shown(tmp_path, monkeypatch):
    """three pictures of a whole phone were bought 4:5 and cut at both ends by a wide band (evening-2026-12-24-v2, E-488)"""
    import seedream
    import slide_build as sb
    monkeypatch.setattr(sb, "folder", lambda slug: tmp_path)
    at = tmp_path / "assets/seedream"
    at.mkdir(parents=True)
    s = {"art": "A phone held upright, soft light, 4:5 vertical. No text."}
    name, words, size = sb.order("x-1", 3, s, [])
    assert (name, size) == ("x-1-s3", "2048x1152") and "4:5" not in words and "held upright, soft light. No text." in words and size in seedream.SIZES
    (at / "x-1-s3.png").write_bytes(b"x")                                       # the same words, already bought 4:5: that picture is used
    monkeypatch.setattr(seedream, "verified_metadata", lambda p: {"request_sha256": seedream.request_digest(
        sb.ROOT, seedream.FLASH, "1280x1600", s["art"], []), "model": seedream.FLASH} if p.exists() else None)
    assert sb.order("x-1", 3, s, []) == ("x-1-s3", s["art"], "1280x1600")
    name, words, size = sb.order("x-1", 3, {"art": s["art"] + " This replaces a picture that was refused: cut off"}, [])
    assert name != "x-1-s3" and size == "2048x1152"                             # another request: wide, under its own name


def test_a_dek_sentence_about_what_did_not_happen_is_left_out():
    """refused by the render after eight pictures (evening-2026-12-24-v4, E-490)"""
    import cover_build as cb
    o = {"id": "c", "claim": {"lines": ["Why did the", "rupee close", "0.1% *lower*?"]},
         "dek": {"lines": ["Traders point to companies", "buying dollars for", "royalties and dividends.", "Cheaper crude did not", "stop the slip."]}}
    assert cb.only_what_happened({"options": [o]}) == ["c"] and cb.told_negatives(o) == []
    assert o["dek"]["lines"] == ["Traders point to companies", "buying dollars for", "royalties and dividends."]
    o["dek"]["lines"] = ["Traders point to dollar", "buying. Cheaper crude did not stop it."]
    assert cb.only_what_happened({"options": [o]}) == ["c"] and o["dek"]["lines"] == ["Traders point to dollar", "buying."]
    for dek in (["Crude did not help.", "It fell for a second day this week."], ["The board did not meet."]):       # nothing left that stands alone
        o["dek"]["lines"] = list(dek)
        assert cb.only_what_happened({"options": [o]}) == [] and len(cb.told_negatives(o)) == 1


def test_a_small_amount_of_money_is_a_figure():
    """a ₹3 dividend was held as a fact without a figure (midday-2026-12-26-v2, E-491)"""
    import fact_pack
    src = ("# Record dates next week : Indian Oil and RVNL\n2026-12-25T21:15:13+05:30\n\nIndian Oil dividend record dateThe oil and gas PSU has announced ₹3 per equity share "
           "interim dividend for financial year 2026-27. It has fixed Wednesday, December 30, as the record date. RVNL has 3 plants.")
    say = lambda t: fact_pack.check([{"id": "F01", "text": t, "sources": ["S01"]}], {"S01": src}, single_source=True, dates=True)[0]["status"]  # noqa: E731
    assert say("Indian Oil Corporation has announced a ₹3 per equity share interim dividend for financial year 2026-27.") == "OK"
    assert say("Indian Oil Corporation has announced a ₹5 per equity share interim dividend for financial year 2026-27.") == "DROPPED"
    assert fact_pack.norm_figs("3 banks") == set() and fact_pack.norm_figs("₹3 a share") == {("3", "")}


def test_a_shared_or_plain_first_word_is_no_short_name():
    """'Indian Oil Corporation' was read as 'Indian Railway' cut short (midday-2026-12-26-v2, E-491)"""
    import carousel
    said = lambda names, line: carousel.short_names(names, [(4, line)], "")  # noqa: E731
    both = ["Indian Oil Corporation", "Indian Railway Catering and Tourism Corporation"]
    assert not said(both, "Indian Oil Corporation closes at ₹146.70") and not said(both, "Indian investors get ₹3 a share")
    assert not said(["Bajaj Finance", "Bajaj Finserv"], "Bajaj Finserv rose 2%") and said(["Bajaj Finance", "Bajaj Finserv"], "Bajaj rose 2%")
    assert said(["Belrise Industries"], "Belrise rose 2%")


def test_a_day_early_next_year_keeps_its_weekday():
    """"Friday, January 1" was refused as a Thursday, the weekday of the year that was ending (midday-2026-12-26-v2, E-492)"""
    import meaning_words as mw
    fact = "The railway PSU has fixed Friday, January 1, as the record date, for the financial year 2026-27, after its board meets on Monday, December 28, 2026."
    said = lambda t: [x for x in mw.swapped(t, [fact], slide=True) if " was a " in x]  # noqa: E731
    assert not said("Friday, January 1 is the record date.") and not said("The board meets on Monday, December 28.")
    assert said("Thursday, December 28 is the record date.") and said("Monday, January 1 is the record date.")


def test_a_gap_below_the_last_close_is_a_fall():
    """"Bosch shares open lower" was refused for the word "rally" elsewhere in its article (midday-2026-12-24-v2, E-493)"""
    import meaning_words as mw
    after = " It is under selling pressure after the sharp rally on the record date."
    down = "Bosch shares opened with a downside gap at ₹3,075 and touched ₹2,955, over 9% below the previous day's close of ₹3,270." + after
    assert not mw.swapped("Bosch shares open lower at ₹3,075", [down], slide=True, head=True)
    assert mw.swapped("Bosch shares open lower at ₹3,075", ["Bosch shares opened at ₹3,075 in a rally."], slide=True, head=True)
    assert mw.swapped("Bosch shares rose at the open to ₹3,075", ["Bosch shares opened at ₹3,075, over 9% below the previous day's close."], slide=True, head=True)


def test_another_company_of_the_same_house_is_no_short_name():
    """"Tata Steel rose" in a post on Tata Motors was sent back as "write 'Tata Motors'" (E-494)"""
    import carousel
    said = lambda line: carousel.short_names(["Tata Motors"], [(4, line)], "")  # noqa: E731
    assert not said("Tata Steel rose 2%") and not said("Shares of Tata Consumer Products fell")
    for line in ("Tata rose 2%", "Tata Shares fell 2%", "On Friday Tata Q3 sales fell", "Tata. Steel prices fell"):
        assert said(line), line


def test_a_yield_told_in_brackets_is_explained():
    """"The yield (the return at the current price) on government bonds rose" was refused three times (postmarket-2026-12-17-v2, E-495)"""
    import edition
    import editorial
    head = "India's benchmark bond yield rises to 7.2355%"

    def left(dek):
        slide = {"type": "clip", "kicker": "Bond yield up", "heading": head, "dek": dek}
        return editorial.jargon_issues([(5, "Bond yield up"), (5, head), (5, dek), (8, "Follow")]), [t.lower() for _, t in edition.unexplained([{}, slide])]
    assert left("The yield (the return at the current price) on government bonds rose in morning trade.") == ([], [])
    for dek in ("The yield (7.2355% on Thursday) on government bonds rose.", "The yield (the most since May 5) rose."):
        said, terms = left(dek)
        assert said and terms, dek
    assert left("The yield, or return, ended Wednesday at 7.2115%.")[1] == ["bond"]            # nothing says who borrows: bonds stay to be told


def test_a_sentence_stands_without_its_onlookers():
    """"Shareholders can see lending services brought in 18.45% of that revenue": why do shareholders look on? (evening-2026-12-24-v2, E-496)"""
    import claims
    line = "Shareholders can see lending services brought in 18.45% of that revenue."

    def after(dek, other="Its shareholders are selling existing shares."):
        spec = {"slides": [{"type": "cover"}, {"type": "clip", "who": "shareholders", "dek": other}, {"type": "clip", "who": "shareholders", "dek": "", "copy": [dek]}, {"type": "end"}]}
        claims.onlookers(spec)
        return spec["slides"][2]["copy"][0], spec["slides"][2].get("whoTold")
    assert after(line) == ("Lending services brought in 18.45% of that revenue.", True)
    assert after(line, "It sells existing shares.") == (line, None)                         # nobody else names them: the group stays
    for x in ("Shareholders saw the stock drop 4.19% on Friday.", "Shareholders can see a block deal, one large share sale agreed in advance.",
              "Shareholders can sell once the lock-in is over."):
        assert after(x)[0] == x


def test_a_group_no_other_slide_names_keeps_its_place():
    import claims
    spec = {"slides": [{"type": "cover"}, {"type": "clip", "who": "shareholders", "dek": "Shareholders can see profit rose 5%.", "copy": []}, {"type": "end"}]}
    assert claims.onlookers(spec) == {} and spec["slides"][1]["dek"].startswith("Shareholders")


def test_the_forward_premium_and_its_coinages_have_one_plain_meaning():
    """"The one-year dollar booking rate dipped below 4%" was asked about twice (evening-2026-12-24-v4, E-498)"""
    import clear_copy
    import repair_round
    asked = repair_round.in_plain_words("reader: “The one-year dollar booking rate dipped below 4%”: 'Dollar booking rate' is jargon")
    assert "price of dollars bought later" in asked
    told = lambda dek: clear_copy.unexplained([{"type": "cover"}, {"type": "clip", "heading": "Dollar cover got cheaper", "dek": dek}])
    assert told("Indian companies booking dollars paid less.")
    assert not told("The forward premium, the extra cost of fixing today the price of dollars bought later, dipped below 4%.")


def test_a_table_row_the_review_wrote_as_text_is_a_row(tmp_path):
    """the review's rows came as '{"name": …}' text and were refused with "a row lost its name" (midday-2026-12-26-v2, E-499)"""
    import json
    import repair
    import repair_round
    slide = {"type": "clip", "block": "rows", "rows": [{"name": "Share face value", "value": "₹2 per share", "change": "a 100% payout"}]}
    row = {"name": "Share face value", "value": "₹2 per share", "change": "100% of face value"}
    (tmp_path / "cold-read.json").write_text(json.dumps({"desk": {"fixes": [{"slide": 2, "set": {"body": [json.dumps(row)]}}]}}))
    got = repair_round.finished_words(tmp_path, {"slug": "x", "slides": [{"type": "cover"}, slide, {"type": "end"}]})
    assert got == {2: {"rows": [row]}}
    clean, why = repair.check_patch(slide, got[2], [])
    assert not why and clean["rows"][0]["change"] == "100% of face value"
    assert repair_round.as_row("{not a row") == "{not a row" and repair_round.as_row("A plain line.") == "A plain line."


def test_the_follow_slide_names_the_month_not_the_day():
    import repair_round
    s = {"line": "Follow The Rupee Magazine for the next dividend decision."}
    assert repair_round.on_follow_slide(s, "Owners can watch the 28 December meeting.") == "Owners can watch the December meeting."
    assert repair_round.on_follow_slide(s, "The board meets on 28 December 2026.") == "The board meets in December."
    assert repair_round.on_follow_slide(s, "Owners still await a decision.") == "Owners still await a decision."
