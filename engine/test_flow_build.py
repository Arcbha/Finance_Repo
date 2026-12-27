"""the flow chart reel from code: the filing check, the figures, the words' checks, the desk and the resume (no network, no model)"""
import copy
import json
import re
import shutil
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine"))
import flow_build as fb  # noqa: E402
import flow_filing as ff  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
PACK = json.loads((ROOT / "studio/flowviz/flow-2026-12-23/facts-pack.json").read_text())
FILING = """      Unaudited Consolidated Financial Results for the quarter ended September 30, 2026          Rs. in Crores
   Revenue from Operations           5661.13      5348.64     4965.90       11009.77
   Total Income                      5702.23      5386.84     5011.51       11089.07
   Cost of Materials Consumed        2032.29      1990.10     1984.40        4022.39
   Purchases of stock-in-trade       1274.59      1123.00      957.46        2397.59
   Changes in inventories of finished goods,
   work in progress & stock in trade   (4.90)       22.10      (65.53)         17.20
   Employee Benefits Expense          475.76       450.11      406.70         925.87
   Finance Costs                       26.11        27.00       33.02          53.11
   Depreciation and Amortisation      164.02       160.00      152.70         324.02
   Other Expenses                    1100.17      1050.00     1011.09        2150.17
   Total Expenses                    5068.04      4822.31     4479.84        9890.35
   Profit before Tax                  624.60       560.00      523.10        1184.60
   Total Tax Expense                  154.46       140.00      116.59         294.46
   Net Profit for the period          470.14       420.00      406.51         890.14
"""


def confirmed(text=FILING):
    return ff.confirm(PACK, ["cover letter", text])


def reel(**q):
    got = copy.deepcopy(confirmed()[0])
    if q:
        got["quarters"] = {"Sep 2026": {**got["quarters"]["Sep 2026"], **q}}
    return {"name": "Tata Consumer Products", "symbol": "TATACONSUM", "pack": PACK, "filing": {**got, "url": "https://x/f.pdf", "read": "text"},
            "tried": []}


def test_filing_confirms_both_quarters():
    got, why = confirmed()
    assert why == "" and (got["unit"], got["page"], got["column"]) == ("crore", 1, 1) or got["page"] == 2
    q, ya = got["quarters"]["Sep 2026"], got["quarters"]["Sep 2025"]
    assert (q["revenue"], q["materials"], q["net_profit"]) == (5661.13, 3301.98, 470.14)       # 2032.29 + 1274.59 − 4.90
    assert (ya["revenue"], ya["materials"]) == (4965.9, 2876.33)


@pytest.mark.parametrize("unit,factor", [("lakh", 100), ("million", 10)])
def test_other_units(unit, factor):
    text = re.sub(r"\d+\.\d\d", lambda m: f"{float(m.group()) * factor:,.2f}", FILING)
    got, _ = confirmed(text)
    assert got["unit"] == unit and got["quarters"]["Sep 2026"]["revenue"] == 5661.13


@pytest.mark.parametrize("old,new,line", [("475.76", "575.76", "staff"), ("470.14", "490.14", "net_profit"), ("5068.04", "5168.04", "total_expenses")])
def test_one_figure_that_differs_refuses_the_company(old, new, line):
    got, why = confirmed(FILING.replace(old, new))
    assert got is None and line in why


def test_a_scanned_text_layer_still_reads():
    text = FILING.replace("5661.13", "5,661 .13").replace("1100.17", "1.100.17").replace("475.76", "475 76").replace("Profit before Tax ", "Pro1lt before Tax (3+4)")
    assert confirmed(text)[0]["quarters"]["Sep 2026"]["staff"] == 475.76


def test_figures_left_of_the_label_or_above_it():
    row = lambda line: re.match(r"\s*(.*?)\s{2,}(\S.*\d.*)$", line)  # noqa: E731
    left = "\n".join(f"{m.group(2)}   {m.group(1)}" if (m := row(x)) else x for x in FILING.splitlines())
    above = "\n".join(f"      {m.group(2)}\n  {m.group(1)}" if (m := row(x)) else x for x in FILING.splitlines())
    for text in (left, above):
        assert confirmed(text)[0]["quarters"]["Sep 2026"]["net_profit"] == 470.14


def test_an_operating_profit_the_sources_disagree_on_refuses_the_company():
    """flow-2026-12-23-v2: Trent's one-off of 21 crore is a cost on Screener and a row of its own in the filing, so the headline
    figure was 1,078 in one source and 1,057 in the other"""
    text = FILING.replace("5068.04", "5048.04") + "   Exceptional items                 (20.00)        0.00         0.00          0.00\n"
    got, why = confirmed(text)
    assert got is None and "total_expenses" in why


def test_a_live_reel_that_stops_goes_to_the_planner(stage):
    d, seen, mp = stage
    mp.setattr(fb, "build", lambda slug, note="": (_ for _ in ()).throw(fb.Stop("desk failed")))
    assert fb.main(["run", "flow-2099-01-01"]) == 2 and fb.main(["run", SLUG]) == 1


def test_links_saved_first_then_screener():
    page = """<section id="documents"><a href="https://www.bseindia.com/stockinfo/AnnPdfOpen.aspx?Pname=a.pdf">Financial Results For Quarter 28 Oct</a>
    <a href="https://www.bseindia.com/stockinfo/AnnPdfOpen.aspx?Pname=old.pdf">Financial Results For Quarter 28 Jul</a>
    <a href="https://example.com/x.pdf">Financial Results For Quarter 28 Oct</a>
    <li>Nov 2026 <a href="https://www.bseindia.com/stockinfo/AnnPdfOpen.aspx?Pname=p.pdf">PPT</a></li>
    <li>Aug 2026 <a href="https://www.bseindia.com/stockinfo/AnnPdfOpen.aspx?Pname=q.pdf">PPT</a></li></section>"""
    assert [u[-5:] for u in ff.announced(page, "Sep 2026")] == ["a.pdf"[-5:], "p.pdf"[-5:]]
    assert ff.links("DMART", "Sep 2026", page)[0].startswith("https://www.bseindia.com/xml-data/") and "DMART" in ff.known()
    assert ff.links("NOSUCH", "Sep 2026") == []


def test_figures_must_share_one_column():
    """this quarter's staff cost printed only in the year-ago column is not a confirmation"""
    assert confirmed(FILING.replace("475.76       450.11      406.70", "406.70       450.11      475.76"))[0] is None


def test_goods_the_filing_does_not_show_are_not_drawn():
    got, _ = confirmed(FILING.replace("1274.59", "1374.59"))
    assert got["quarters"]["Sep 2026"]["materials"] is None
    f = {**reel(), "filing": got}
    assert "goods" not in fb.bands(PACK, f["filing"], "A")["out"]


@pytest.mark.parametrize("look", ["A", "B"])
@pytest.mark.parametrize("q", [{}, {"pbt": -300.0, "net_profit": -310.0}, {"pbt": -300.0, "net_profit": -200.0}, {"pbt": 500.0, "net_profit": 380.0}])
def test_bands_balance(look, q):
    b = fb.bands(PACK, reel(**q)["filing"], look)
    assert abs(sum(b["in"].values()) - sum(b["out"].values())) < 0.011
    assert all(v > 0 for v in [*b["in"].values(), *b["out"].values()])
    if look == "A" and q.get("net_profit", 1) < 0:
        assert "loss" in b["in"] and fb.finding(b) == "loss"


def test_title_checks():
    b = fb.bands(PACK, reel()["filing"], "A")
    ok = lambda lines, p="goods": fb.title_problems(lines, "Tata Consumer", ["Tata Consumer"], p, b, 32)  # noqa: E731
    assert not ok(["Tata Consumer spends ₹58", "of every ₹100 on materials"])
    assert ok(["Tata Consumer spends ₹59", "of every ₹100 on materials"])              # not the figure
    assert ok(["Tata Consumer spends ₹58, up", "from ₹57.5, on materials"])            # a second figure
    assert ok(["It spends ₹58 of every", "₹100 on materials"])                         # no company
    assert ok(["Buy Tata Consumer: it spends", "₹58 of every ₹100"])                   # advice
    assert ok(["A third: Tata Consumer", "spends ₹58 of every ₹100"])                  # 58 is not a third
    kept = f"₹{b['out']['profit']}"
    assert ok(["Tata Consumer keeps", f"{kept} of every ₹100"], "profit")              # keeps it as what? (E-549)
    assert not ok(["Tata Consumer keeps", f"{kept} of every ₹100 as profit"], "profit")
    o = fb.bands(PACK, reel()["filing"], "B")
    title = ["Tata Consumer keeps", f"{fb.money(o['out']['operating'], o)} of every ₹100 as profit"]
    assert fb.title_problems(title, "Tata Consumer", [], "operating", o, 40)           # not the profit, the operating profit
    for point in b["out"]:
        assert not fb.title_problems(fb.own_title("Tata Consumer", point, b, 32), "Tata Consumer", [], point, b, 32)


def test_takeaway_direction_is_computed():
    b = fb.bands(PACK, reel()["filing"], "A")
    assert fb.takeaway("goods", b) == "Materials & goods: ₹58 of every ₹100, up from ₹57.5 a year ago"
    assert "down from" in fb.takeaway("running", b)


def test_looks_take_turns(monkeypatch, tmp_path):
    (tmp_path / "studio/flowviz").mkdir(parents=True)
    monkeypatch.setattr(fb, "ROOT", tmp_path)
    fb.wj(tmp_path / "studio/flowviz/topics.json", {"posts": [{"slug": "flow-2026-12-23", "look": "A"}]})
    assert fb.choose_look("flow-2026-12-24", True) == "B" and fb.choose_look("flow-2026-12-24", False) == "A"


def test_a_third_day_of_look_a_goes_to_a_company_look_b_fits(monkeypatch, tmp_path):
    """flow-2026-12-25 was the third look A in a row: Adani Enterprises' staff band is too thin for look B"""
    monkeypatch.setattr(fb, "ROOT", tmp_path)
    monkeypatch.setattr(fb.flow_filing, "known", lambda: {"THIN", "FULL"})
    monkeypatch.setattr(fb.flow_facts, "choose", lambda *a: [{"symbol": "THIN", "name": "Thin"}, {"symbol": "FULL", "name": "Full"}])
    full = reel()["filing"]
    q = full["quarters"][PACK["latest"]]
    thin = {**full, "quarters": {**full["quarters"], PACK["latest"]: {**q, "staff": 0.01 * q["revenue"]}}}
    monkeypatch.setattr(fb.flow_facts, "pack", lambda s: {**PACK, "symbol": s})
    monkeypatch.setattr(fb.flow_filing, "second_source", lambda p: (thin if p["symbol"] == "THIN" else full, ""))
    ledger = tmp_path / "studio/flowviz/topics.json"
    ledger.parent.mkdir(parents=True)

    def picked(slug, *looks):
        fb.wj(ledger, {"posts": [{"slug": f"p{i}", "look": x} for i, x in enumerate(looks)]})
        return fb.facts(slug)["symbol"]
    assert picked("flow-2099-01-01-v1", "B", "A") == "THIN"            # a second A day is fine
    assert picked("flow-2099-01-02-v1", "A", "A") == "FULL"
    monkeypatch.setattr(fb.flow_filing, "second_source", lambda p: (thin, ""))
    assert picked("flow-2099-01-03-v1", "A", "A") == "THIN"            # none fits B: still a reel, never the planner


# ---- the whole run, with the model calls and the video stood in for
SLUG = "flow-2099-01-01-v1"


@pytest.fixture
def stage(monkeypatch):
    d = fb.folder(SLUG)
    shutil.rmtree(d, ignore_errors=True)
    d.mkdir(parents=True)
    fb.wj(d / "filing.json", reel())
    seen = {"words": 0, "desk": 0, "render": 0, "steps": []}
    monkeypatch.setattr(fb, "jobs", lambda *a: None)
    monkeypatch.setattr(fb, "handles", lambda s: True)
    monkeypatch.setattr(fb, "record", lambda slug, step, status, *a, **k: seen["steps"].append((step, status)))
    monkeypatch.setattr(fb, "chart", lambda slug, f, b, p, w: ((d / "flow.json").write_text(json.dumps({**w, "look": b["look"], "by": "flow-build"})),
                                                              (d / "stills").mkdir(exist_ok=True)))

    def say(msg):
        seen["words"] += 1
        fig = re.search(r"The finding: .*?, (₹[\d.]+)", msg).group(1)
        return [json.dumps({"title": [f"Tata Consumer spends {fig}", "of every ₹100"], "about": "Most of every ₹100 pays for materials and goods."}), {}]

    def render(folder):
        seen["render"] += 1
        (folder / "out").mkdir(exist_ok=True)
        (folder / "out" / f"{SLUG}.mp4").write_bytes(b"x")
        (folder / "audit.txt").write_text(seen.get("audit", "PASS · flowviz"))
    monkeypatch.setattr(fb.flowviz, "render", render)
    real = fb.words
    monkeypatch.setattr(fb, "words", lambda *a: real(*a, ask=say))
    yield d, seen, monkeypatch
    shutil.rmtree(d, ignore_errors=True)


def judge(seen, *verdicts):
    import json as j
    from PIL import Image
    todo = list(verdicts)
    real = fb.desk

    def ask(slug, messages):
        seen["desk"] += 1
        v = todo.pop(0)
        if isinstance(v, Exception):
            raise v
        return {"results": [j.dumps(v)], "usage": []}

    def desk(slug, f, b):
        Image.new("RGB", (4, 4), (seen["desk"] * 90, 0, 0)).save(fb.folder(slug) / "stills/frame-0060.png")
        return real(slug, f, b, ask=ask)
    return desk


def test_two_calls_and_a_retry_buys_nothing(stage):
    d, seen, mp = stage
    mp.setattr(fb, "desk", judge(seen, {"verdict": "PASS"}))
    assert fb.main(["run", SLUG]) == 0
    assert (seen["words"], seen["desk"], seen["render"]) == (1, 1, 1)
    assert fb.main(["run", SLUG]) == 0
    assert (seen["words"], seen["desk"], seen["render"]) == (1, 1, 1)


def test_a_crash_before_the_video_keeps_both_answers(stage):
    d, seen, mp = stage
    mp.setattr(fb, "desk", judge(seen, {"verdict": "PASS"}))
    ok = fb.flowviz.render
    mp.setattr(fb.flowviz, "render", lambda f: (_ for _ in ()).throw(OSError("runner gone")))
    assert fb.main(["run", SLUG]) == 1
    mp.setattr(fb.flowviz, "render", ok)
    assert fb.main(["run", SLUG]) == 0 and (seen["words"], seen["desk"]) == (1, 1)


def test_desk_fix_is_one_round(stage):
    d, seen, mp = stage
    fig = re.search(r"₹[\d.]+", fb.takeaway(*(lambda b: (fb.finding(b), b))(fb.figures(SLUG, reel())[0]))).group(0)
    fix = {"verdict": "FIX", "problems": ["unclear"], "title": ["Tata Consumer uses", f"{fig} of every ₹100", "for materials"]}
    mp.setattr(fb, "desk", judge(seen, fix, {"verdict": "FIX", "problems": ["still unclear"], "title": ["x"]}))
    assert fb.main(["run", SLUG]) == 1 and seen["desk"] == 2 and seen["render"] == 0


@pytest.mark.parametrize("lines", [["Tata Consumer Products spends {fig}", "of every ₹100 on this one line"],      # 38 characters, limit 32
                                   ["Tata Consumer spends ₹1", "of every ₹100"]])                               # a figure that is not the finding's
def test_the_desks_headline_is_broken_into_lines_or_replaced_by_code(stage, lines):
    """flow-2026-12-24: the desk's corrected headline was one line too long, and the reel went to the planner"""
    d, seen, mp = stage
    b, point = fb.figures(SLUG, reel())
    fig = fb.money({**b["in"], **b["out"]}[point], b)
    fix = {"verdict": "FIX", "problems": ["unclear"], "title": [x.format(fig=fig) for x in lines]}
    mp.setattr(fb, "desk", judge(seen, fix, {"verdict": "PASS"}))
    assert fb.main(["run", SLUG]) == 0 and seen["desk"] == 2 and seen["render"] == 1
    title = fb.rj(d / "flow.json")["title"]
    assert not fb.title_problems(title, "Tata Consumer", ["Tata Consumer"], point, b, 32) and fig in " ".join(title)


def test_the_codes_own_headline_fits_every_company_and_names_the_band():
    b = {**fb.bands(PACK, reel()["filing"], "B")}
    for c in fb.rj(fb.ROOT / "studio/flowviz/recall.json")["companies"]:
        for point in b["out"]:
            t = fb.plain_title([fb.short(c["name"]), *c["match"]], point, b, 25)
            assert len(t) <= 3 and max(map(len, t)) <= 25, t
    assert "other running costs" in " ".join(fb.own_title("TCS", "running", b, 25))


def test_a_wrong_figure_never_reaches_the_video(stage, capsys):
    d, seen, mp = stage
    mp.setattr(fb, "desk", judge(seen, {"verdict": "PASS", "figures_wrong": ["₹8.4 staff"]}))
    assert fb.main(["run", SLUG]) == 1 and seen["render"] == 0
    assert "₹8.4 staff" in capsys.readouterr().out.splitlines()[-1]


def test_desk_limited_waits(stage, tmp_path):
    d, seen, mp = stage
    mp.setenv("RUNNER_TEMP", str(tmp_path))
    mp.setattr(fb, "desk", judge(seen, fb.Wait("limited", "2026-12-24T08:00:00+00:00")))
    assert fb.main(["run", SLUG]) == 75 and (tmp_path / "controller-waiting").read_text().startswith("2026-12-24T08")


def test_failed_gates_are_not_done(stage):
    d, seen, mp = stage
    seen["audit"] = "FAIL · flowviz · loop ✗"
    mp.setattr(fb, "desk", judge(seen, {"verdict": "PASS"}))
    assert fb.main(["run", SLUG]) == 1


def test_no_company_holds(stage):
    d, seen, mp = stage
    (d / "filing.json").unlink()
    mp.setattr(fb.flow_facts, "choose", lambda today, note="": [{"name": "Titan Company", "symbol": "TITAN"}])
    mp.setattr(fb.flow_facts, "pack", lambda s: None)
    assert fb.build(SLUG)[0] == 2                      # a live reel goes to the planner …
    assert fb.main(["run", SLUG]) == 1                 # … a test version stops


def test_switch():
    assert fb.SLUG.fullmatch("flow-2026-12-24") and not fb.SLUG.fullmatch("premarket-2026-12-24")


@pytest.mark.parametrize("look,q", [("A", {}), ("B", {}), ("A", {"pbt": -300.0, "net_profit": -310.0})])
def test_the_real_chart_fits(look, q, monkeypatch):
    """the browser draws it and every fit rule passes"""
    pytest.importorskip("playwright")
    slug, f = "flow-2099-01-02-v1", reel(**q)
    d = fb.folder(slug)
    shutil.rmtree(d, ignore_errors=True)
    d.mkdir(parents=True)
    monkeypatch.setattr(fb, "record", lambda *a, **k: None)
    try:
        b = fb.bands(PACK, f["filing"], look)
        p = fb.finding(b)
        s = fb.chart(slug, f, b, p, {"title": fb.own_title("Tata Consumer", p, b, 32 if look == "A" else 25), "about": "a"})
        assert not fb.fit_problems(json.loads((d / "stills/layout.json").read_text()), s)
        fb.notes(slug, f, b, p)
        assert "page" in (d / "flow.json").read_text() and len(s["sources"]) == 2
    finally:
        shutil.rmtree(d, ignore_errors=True)


def test_a_test_build_names_its_company_and_its_label_is_never_a_subject(monkeypatch, tmp_path):
    monkeypatch.setattr(fb, "ROOT", tmp_path)
    monkeypatch.setenv("REQ", "r")
    (tmp_path / "studio/schedule/build").mkdir(parents=True)
    req = tmp_path / "studio/schedule/build/r.json"
    fb.wj(req, {"note": "TEST BUILD, not for publishing: after the Adani reel"})
    assert fb.request_note() == ""
    fb.wj(req, {"note": "TEST BUILD, not for publishing", "company": "Asian Paints"})
    assert fb.request_note() == "Asian Paints"
    fb.wj(req, {"note": "do Titan"})
    assert fb.request_note() == "do Titan"


def test_a_band_that_took_in_a_thin_line_says_so_wherever_it_is_named():
    """Vodafone Idea, Sep 2026: "Depreciation & interest ₹10,956 crore" held ₹100 crore of tax and one-offs; the filing says ₹10,856"""
    q = {"revenue": 11884.0, "staff": 608.0, "depreciation": 5505.0, "finance": 5351.0, "total_expenses": 17759.0, "pbt": -5961.0,
         "net_profit": -5975.0, "materials": None}
    b = fb.bands({"latest": "Sep 2026"}, {"quarters": {"Sep 2026": q}}, "A")
    assert (b["crore"]["wear"], b["crore"]["interest"]) == (5505, 5451)
    assert (fb.band_name("wear", b), fb.band_name("interest", b)) == ("Depreciation", "Interest & other")
    assert "interest & other" in fb.own_about("Vodafone Idea", b, "Sep 2026").lower()
    assert fb.shown(b) == 5                                              # four costs and the loss
    thin = fb.bands({"latest": "Sep 2026"}, {"quarters": {"Sep 2026": {**q, "finance": 50.0, "total_expenses": 12458.0, "pbt": -660.0,
                                                                       "net_profit": -674.0}}}, "A")
    assert "interest" not in thin["out"] and fb.band_name("wear", thin) == "Depreciation, interest, etc."


def test_last_years_loss_is_per_100_of_the_same_thing():
    """Vodafone Idea: other income was negative this quarter, so ₹100 is sales alone; last year's loss is per ₹100 of sales too (E-430)"""
    q = {"revenue": 100.0, "staff": 20.0, "depreciation": 40.0, "finance": 40.0, "total_expenses": 150.0, "pbt": -52.0,
         "net_profit": -52.0, "materials": None}
    b = fb.bands({"latest": "Sep 2026"}, {"quarters": {"Sep 2026": q, "Sep 2025": {**q, "pbt": -30.0, "net_profit": -30.0}}}, "A")
    assert b["was"]["loss"] == 30


def test_a_loss_is_compared_in_one_unit():
    b = {"in": {"loss": 50.3}, "out": {}, "was": {"loss": 48.7}, "crore": {"loss": 5975}, "places": 1, "folded": [], "look": "A"}
    assert fb.takeaway("loss", b) == "Loss: ₹50.3 for every ₹100 in, up from ₹48.7 a year ago"
    assert fb.takeaway("loss", {**b, "was": {}}) == "Loss: ₹50.3 for every ₹100 in, or ₹5,975 crore"


def test_every_caption_sentence_states_a_figure():
    """flow-2026-12-25-v2's caption ended "This covers the money that comes in and goes out for the company." """
    b = fb.bands(PACK, reel()["filing"], "A")
    good = fb.own_about("Tata Consumer", b, "Sep 2026")
    assert not fb.about_problems(good, b)
    assert "no figure backs" in fb.about_problems(good + " This covers the money that comes in.", b)[0]


def test_a_poor_text_layer_still_reads():
    """Nykaa, Sep 2026: "TOT AL EXPENSES" hid the total and "61 .63" shifted the year-ago column"""
    import re
    line = next(x for x in FILING.splitlines() if re.search("total expenses", x, re.I))
    bent = FILING.replace(line, re.sub("total expenses", "TOT AL EXPENSES", re.sub(r"\.(\d\d)", r" .\1", line), flags=re.I))
    assert bent != FILING and confirmed(bent)[0] == confirmed()[0]


def test_a_misread_thousands_comma_is_read_as_one():
    """Eternal, Sep 2026: its scanned page reads "1.146" for 1,146; two decimals stay decimals"""
    import flow_filing
    assert flow_filing.numbers("  1.146 1,068 865 (1.053) 61.63 0.140") == [1146, 1068, 865, -1053, 61.63, 0.14]


def test_a_little_known_name_keeps_its_brand_in_the_subtitle():
    import flow_build
    assert flow_build.titled("Eternal (Zomato, Blinkit)") == "Eternal (Zomato)" and flow_build.titled("Nykaa (FSN E-Commerce)") == "Nykaa"
