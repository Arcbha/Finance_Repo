"""midday, evening and post-market on the controller (engine/edition_flow.py). Offline: every fetch and model call is a fake."""
import json
import re
import subprocess
from datetime import datetime
from pathlib import Path
from types import SimpleNamespace

import pytest

import edition_flow as ef
import market_gate
import morning
import produce

REPO = Path(__file__).resolve().parents[1]
DAY = "2026-12-21"
MID, EVE, POST, PRE = (f"{e}-{DAY}" for e in ("midday", "evening", "postmarket", "premarket"))


@pytest.fixture
def root(tmp_path, monkeypatch):
    """a repository with only the switch in it, every edition on"""
    import menu_one
    for mod in (ef, menu_one, market_gate):
        monkeypatch.setattr(mod, "ROOT", tmp_path)
    monkeypatch.setattr(morning, "OUT", tmp_path / "news/morning")
    monkeypatch.setattr(menu_one, "exclusions", lambda day, edition: [])
    monkeypatch.setattr(menu_one, "request", lambda: {})
    ef.write(tmp_path / "studio/model-routing.json", {"controller": {"editions": list(ef.EDITIONS)}})
    return tmp_path


def menu(root, slug=MID, **over):
    cands = [{"id": "c1", "lens": "stock", "subject": "Belrise Industries block deal", "title": "Belrise falls", "angle": "Who sold.",
              "figures": ["12%"], "sources": [{"url": "https://a/1"}]},
             {"id": "c2", "lens": "sector", "subject": "Cement prices rise in the south", "title": "Cement", "angle": "Who gains.",
              "figures": [], "sources": [{"url": "https://a/2"}]}]
    data = {"status": "ready", "top": "c1", "candidates": cands, **over}
    ef.write(ef.menu_path(slug), data)
    return data


# ---------------------------------------------------------------- the switch

def test_every_edition_is_off_in_the_repository():
    for slug in (MID, EVE, POST, PRE, "zomato-results"):
        assert not ef.on(slug) and ef.stages(PRE, produce.STAGES) is produce.STAGES
    assert not produce.controller_on(MID) and not produce.controller_on(POST)


def test_one_edition_goes_live_alone(root):
    ef.write(root / "studio/model-routing.json", {"controller": {"editions": ["midday"], "trial_slugs": [POST]}})
    assert ef.on(MID) and ef.on(MID + "-2") and ef.on(POST)
    assert not ef.on(EVE) and not ef.on(PRE) and not ef.on("postmarket-2026-12-22")


def test_switching_on_turns_on_every_structured_step(root):
    import creative_director
    import editorial_coordinator
    import post_budget
    import provider_ready
    assert produce.controller_on(MID)
    assert all(post_budget.phase_on(p, MID) for p in ef.PHASES)
    assert creative_director.trial(MID) and editorial_coordinator.enabled(MID) and provider_ready.hold(MID)


# ---------------------------------------------------------------- the stages

def test_same_stages_in_the_same_order():
    for slug in (MID, EVE, POST):
        got = ef.stages(slug, produce.STAGES)
        assert [(s.name, s.model, s.paid) for s in got] == [(s.name, s.model, s.paid) for s in produce.STAGES]
    changed = {slug: {a.name for a, b in zip(ef.stages(slug, produce.STAGES), produce.STAGES) if a != b} for slug in (MID, POST)}
    assert changed == {MID: {"market", "selection", "facts", "slides", "art", "done"}, POST: {"market", "facts"}}


def test_every_command_names_a_real_script_and_command():
    for slug in (MID, POST):
        for st in ef.stages(slug, produce.STAGES):
            line = " ".join(st.cmd)
            assert all((REPO / x).is_file() for x in re.findall(r"engine/\w+\.py", line)), line
            for cmd in re.findall(r"edition_flow\.py (\S+)", line):
                assert f'"{cmd}"' in (REPO / "engine/edition_flow.py").read_text()


def runner(d, slug, log, park=None):
    stages = ef.stages(slug, produce.STAGES)

    def run(argv):
        st = next(s for s in stages if [produce.fill(x, slug) for x in s.cmd] == argv)
        log.append(st.name)
        if st.name == park:
            return SimpleNamespace(returncode=75, stdout="waiting for the pick", stderr="")
        for o in st.outputs:
            p = (d / produce.fill(o, slug)).resolve()
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(json.dumps({"stage": st.name}))
        return SimpleNamespace(returncode=0, stdout="ok", stderr="")
    return run


def test_resume_after_the_cover_pick_pays_for_nothing_twice(tmp_path, monkeypatch):
    import step_result
    monkeypatch.setattr(step_result, "record", lambda *a: None)
    d = tmp_path / "studio/carousels" / EVE
    d.mkdir(parents=True)
    log = []
    produce.run(EVE, runner(d, EVE, log, park="pick"), d)
    assert log[-1] == "pick" and "subject.json" in {p.name for p in d.iterdir()}
    log.clear()
    produce.run(EVE, runner(d, EVE, log), d)
    paid = {s.name for s in produce.STAGES if s.model != "none"}
    assert not {"facts", "plan", "slides", "creative", "options"} & set(log)
    assert [x for x in log if x in paid][0] == "art" and log[-1] == "done"


def controller_branch(tmp_path, slug, picked):
    """the controller part of planner_studio_run.sh with a controller that fails → the planners it would start, and rc"""
    text = (REPO / "engine/planner_studio_run.sh").read_text()
    a = text.index('  elif python3 engine/produce.py run "${SLUG:-}"')
    part = "park_controller() { false; }\nif false; then :\n" + text[a:text.index('elif [ "$words" = 1 ]', a)]
    (tmp_path / "engine").mkdir()
    (tmp_path / "engine/produce.py").write_text("print('render  failed  contrast')\nraise SystemExit(1)\n")
    ef.write(tmp_path / "studio/model-routing.json", {"controller": {"editions": ["evening"]}})
    (tmp_path / "studio/carousels" / slug).mkdir(parents=True)
    if picked:
        (tmp_path / "studio/carousels" / slug / ".cover-pick").write_text("a")
    script = f'SLUG={slug}; tmp={tmp_path}; rc=1; order="sol claude-sonnet"; cargs=\n{part}\necho "END order=$order rc=$rc"'
    out = subprocess.run(["bash", "-c", script], cwd=tmp_path, capture_output=True, text=True)
    assert out.returncode == 0, out.stderr
    return out.stdout.strip().splitlines()[-1]


@pytest.mark.parametrize("slug,picked", [(EVE, True), (EVE, False), (PRE, True), (PRE, False)])
def test_a_controller_failure_never_starts_a_planner(tmp_path, slug, picked):
    assert controller_branch(tmp_path, slug, picked) == "END order= rc=1"
    assert "CONTROLLER STOPPED: render failed contrast." in (tmp_path / "result.txt").read_text()


# ---------------------------------------------------------------- market

def chart(o=100.0, c=101.0, day=DAY, live=None):
    def fetch(url):
        sym = {"%5ENSEI": "^NSEI", "%5EBSESN": "^BSESN", "%5ENSEBANK": "^NSEBANK"}[re.search(r"chart/([^?]+)", url)[1]]
        at = int(datetime.fromisoformat(f"{day}T09:15:00+05:30").timestamp())
        end = int(datetime.fromisoformat(f"{day}T15:30:00+05:30").timestamp())
        return json.dumps({"chart": {"result": [{"meta": {"symbol": sym, "regularMarketTime": end, "regularMarketPrice": live},
                                                 "timestamp": [at], "indicators": {"quote": [{"open": [o], "close": [c]}]}}]}})
    return fetch


def test_post_market_after_midnight_reads_its_own_session_once(root, monkeypatch):
    seen = []

    def gate(kind, slug, now=None):
        seen.append(now)
        market_gate.record(slug, {"ok": True, "session": DAY, "closes": {}})
        return 0
    monkeypatch.setattr(market_gate, "gate", gate)
    now = datetime.fromisoformat("2026-12-22T00:40:00+05:30")
    assert ef.market(POST, now, chart()) == 0
    assert seen[0].date().isoformat() == DAY
    assert ef.moves(POST)["Nifty 50"] == {"open": "100.00", "value": "101.00", "pct": "+1.00%"}
    assert ef.market(POST, now, lambda url: pytest.fail("read twice")) == 0 and len(seen) == 1


def test_a_null_close_uses_the_final_price_and_a_missing_one_stops(root, monkeypatch):
    from datetime import date
    day = date.fromisoformat(DAY)
    assert ef.session("Sensex", day, chart(c=None, live=99.0))["value"] == "99.00"
    with pytest.raises(ValueError):
        ef.session("Sensex", day, chart(c=None))
    monkeypatch.setattr(market_gate, "gate", lambda *a: 0)
    assert ef.market(POST, datetime.fromisoformat(f"{DAY}T16:10:00+05:30"), chart(c=None)) == 1


@pytest.mark.parametrize("slug,now,session,live,closed", [
    (MID, "2026-12-21T12:30:00+05:30", "2026-12-18", True, False), (EVE, "2026-12-21T19:30:00+05:30", "2026-12-21", False, False),
    (MID, "2026-12-23T22:00:00+05:30", "2026-12-18", True, False)])          # built days later, a midday post still knows no close (E-170)
def test_a_deep_dive_waits_for_no_close(root, slug, now, session, live, closed):
    assert ef.market(slug, datetime.fromisoformat(now), lambda url: pytest.fail("no fetch")) == 0
    g = ef.read(ef.folder(slug) / "market-gate.json")
    assert (g["session"], g["market_open"], g["closed_day"]) == (session, live, closed)


def test_a_sunday_deep_dive_says_the_day_is_closed(root):
    slug = "midday-2026-12-20"
    ef.market(slug, datetime.fromisoformat("2026-12-20T12:30:00+05:30"))
    g = ef.read(ef.folder(slug) / "market-gate.json")
    assert g["closed_day"] and not g["market_open"] and g["session"] == "2026-12-18"


def test_closes_become_one_fact_and_slide_two(root):
    import editorial
    d = ef.folder(POST)
    ef.write(d / "session.json", {n: {"open": "25,000.00".replace(",", ""), "value": "25100.00"} for n in ef.INDICES})
    ef.write(d / "facts.json", {"facts": [{"id": "F01", "text": "x"}]})
    (d / "notes.md").write_text("| Key | Fact |\n|---|---|\n| F01 | x | w | s | — | OK |\n\nend\n")
    assert ef.closes(POST) == 0 and ef.closes(POST) == 0          # twice: one row
    assert (d / "notes.md").read_text().count("| F91 |") == 1
    assert [f["id"] for f in ef.read(d / "facts.json")["facts"]] == ["F01", "F91"]
    slides = [{}, {"heading": "h", "bullets": ["x"]}, {}]
    assert ef.close_rows(POST, slides)
    assert slides[1]["copy"][0] == "Nifty 50 25,100.00 +0.40% vs open" and "bullets" not in slides[1]
    import carousel
    rows = [x for x in slides[1]["copy"] if x not in slides[1]["labels"]]           # what the audit's "Plain English" reads
    assert carousel.english_problems({**slides[1], "slot": "data", "type": "statement"}, rows) == []
    assert editorial.market_issues(POST, slides[1], slides[1]["copy"]) == []


def test_the_words_call_leaves_the_index_rows_alone():
    import slide_build
    mine = {"block": "rows", "rows": [{"name": "Nifty 50"}], "copy": ["Nifty 50 25,100.00"], "lockedFields": ["block", "rows", "copy"]}
    spec = {"slides": [{}, dict(mine), {}]}
    slide_build.merge(spec, [2], {"2": {"block": "para", "rows": [{"name": "Oil"}], "copy": ["Oil fell"]}})
    assert {k: spec["slides"][1][k] for k in mine} == mine


def test_post_market_reads_the_sessions_stories_not_the_mornings(tmp_path, monkeypatch):
    import fact_pack
    monkeypatch.setattr(fact_pack, "ROOT", tmp_path)
    for name, url in (("candidates", "https://am/1"), ("post-candidates", "https://pm/1")):
        ef.write(tmp_path / f"news/morning/{DAY}/{name}.json", {"candidates": [{"headline": "h", "links": [url]}]})
    assert "https://am/1" not in str(fact_pack.candidate_urls(POST, 3)) and "https://pm/1" in str(fact_pack.candidate_urls(POST, 3))
    assert "https://am/1" in str(fact_pack.candidate_urls(PRE, 3))


# ---------------------------------------------------------------- the subject and its facts

def test_the_menus_top_pick_with_the_rest_in_reserve(root):
    menu(root)
    assert ef.subject(MID) == 0
    s = ef.read(ef.folder(MID) / "subject.json")
    assert s["id"] == "c1" and not s["editor"] and [r["id"] for r in s["reserve"]] == ["c2"]
    assert ef.read(ef.menu_path(MID))["status"] == "building"


def test_a_test_build_leaves_the_menu_alone(root, monkeypatch):
    monkeypatch.setenv("RM_CONTROLLER_TEST", "1")
    data = menu(root)
    redo = MID + "-v2"
    assert ef.parse(redo) == ef.parse(MID) and ef.subject(redo) == 0 and ef.built(redo) == 0
    assert ef.read(ef.menu_path(MID)) == data and ef.read(ef.folder(redo) / "subject.json")["id"] == "c1"


def test_the_editors_pick_and_link_have_no_understudy(root, monkeypatch):
    import menu_one
    menu(root, chosen="c2", by="editor")
    ef.subject(MID)
    s = ef.read(ef.folder(MID) / "subject.json")
    assert s["id"] == "c2" and s["editor"] and s["reserve"] == []
    monkeypatch.setattr(menu_one, "request", lambda: {"note": "Editor's story link: https://x.com/a. Keep it short"})
    ef.subject(MID)
    s = ef.read(ef.folder(MID) / "subject.json")
    assert s["urls"] == ["https://x.com/a"] and s["editor"] and not s["reserve"]


def test_no_menu_skipped_or_all_repeats_stops_before_any_spend(root, monkeypatch):
    import menu_one
    assert ef.subject(MID) == 1
    menu(root, status="skipped")
    assert ef.subject(MID) == 1
    menu(root)
    monkeypatch.setattr(menu_one, "exclusions", lambda d, e: [{"subject": "Belrise Industries block deal"}, {"subject": "Cement prices rise south"}])
    assert ef.subject(MID) == 1


@pytest.fixture
def packs(root, monkeypatch):
    """trial_facts with an answer per call; returns the calls it got"""
    import trial_facts
    calls, answers = [], []

    def run(slug, fresh=False, urls=None, brief="", need=4):
        calls.append({"urls": urls, "brief": brief, "need": need})
        return answers.pop(0)
    monkeypatch.setattr(trial_facts, "run", run)
    monkeypatch.setattr(ef, "ticker_for", lambda name, fetch=None: "BELRISE")
    return SimpleNamespace(calls=calls, answers=answers)


def test_facts_come_from_one_call_about_the_subject(root, packs):
    menu(root)
    ef.write(root / f"news/morning/{DAY}/post-candidates.json", {"candidates": [
        {"headline": "Belrise Industries shares slide", "links": ["https://b/1"]}, {"headline": "Rupee ends flat", "links": ["https://b/2"]}]})
    ef.subject(MID)
    packs.answers.append("FACTS DONE")
    assert ef.facts(MID) == 0
    assert packs.calls == [{"urls": ["https://a/1", "https://b/1"], "brief": packs.calls[0]["brief"], "need": ef.MIN_FACTS}]
    assert "Belrise Industries block deal" in packs.calls[0]["brief"]
    assert ef.read(ef.folder(MID) / "subject.json")["ticker"] == "BELRISE"


def test_a_long_subject_line_does_not_pull_in_strangers(root):
    from datetime import date
    sub = {"subject": "IPO lock-in expiry wall: $103 bn of pre-listing shares in 142 companies; NSE equity alone", "title": "IPO lock-ins open by March"}
    ef.write(root / f"news/morning/{DAY}/candidates.json", {"candidates": [
        {"headline": "NSE SME stock with split history jumps", "summary": "The shares rose; equity investors", "links": ["https://no"]},
        {"headline": "Lab-grown diamond maker plans IPO in March", "links": ["https://no-either"]},
        {"headline": "IPO expiry dates every holder should know", "links": ["https://yes"]}]})
    assert ef.related(sub, date.fromisoformat(DAY), []) == ["https://yes"]


def test_a_dated_event_counts_for_a_deep_dive_only():
    import fact_pack
    texts = {"S01": "Shares fell. The company will report December quarter results on February 5, 2027. It makes frames."}
    good = {"id": "F01", "text": "Belrise reports December quarter results on 5 February 2027", "sources": ["S01"]}
    wrong = {**good, "text": "Belrise reports December quarter results on 6 February 2027"}
    other = {**good, "text": "Lender sells its whole stake on 5 February 2027"}
    assert [r["status"] for r in fact_pack.check([good, wrong, other], texts, True, dates=True)] == ["OK", "HOLD", "HOLD"]
    assert fact_pack.check([good], texts, True)[0]["status"] == "HOLD"


def test_a_brand_new_post_without_a_folder_can_start(tmp_path, monkeypatch):
    monkeypatch.setattr(produce, "ROOT", tmp_path)
    ef.write(tmp_path / f"news/morning/{DAY}/candidates.json", {"candidates": []})
    produce.adopt(PRE)


def test_a_thin_subject_gives_way_once(root, packs):
    menu(root)
    ef.subject(MID)
    packs.answers += ["too few", "FACTS DONE"]
    assert ef.facts(MID) == 0 and len(packs.calls) == 2
    assert ef.read(ef.folder(MID) / "subject.json")["id"] == "c2"
    packs.answers += ["too few"]
    assert ef.facts(MID) == 3 and len(packs.calls) == 3          # nothing left in reserve


def test_the_editors_thin_pick_is_never_swapped(root, packs):
    menu(root, chosen="c1", by="editor")
    ef.subject(MID)
    packs.answers += ["too few"]
    assert ef.facts(MID) == 3 and ef.read(ef.folder(MID) / "subject.json")["id"] == "c1"


def test_a_famous_business_is_built_like_any_other(root, packs):
    data = menu(root)
    data["candidates"][0]["subject"] = "Reliance Industries splits Jio"
    ef.write(ef.menu_path(MID), data)
    ef.subject(MID)
    packs.answers.append("FACTS DONE")
    assert ef.facts(MID) == 0 and len(packs.calls) == 1          # its leader's photo is fetched before the art (leaders.record)


def test_ticker_is_found_never_guessed():
    quotes = json.dumps({"quotes": [{"symbol": "BEL.NS", "longname": "Bharat Electronics Limited"},
                                    {"symbol": "BELRISE.NS", "longname": "Belrise Industries Limited"}]})
    assert ef.ticker_for("Belrise Industries (auto parts)", lambda u: quotes) == "BELRISE"
    assert ef.ticker_for("Zen Technologies", lambda u: quotes) == ""
    assert ef.ticker_in(["shares of X (NSE: M&M) rose"]) == "M&M" and ef.ticker_in(["the NSE said"]) == ""


def test_shelf_and_tidy(root):
    d = ef.folder(MID)
    (root / "bookmarks/marble").mkdir(parents=True)
    (root / "bookmarks/marble-2").mkdir()
    ef.write(d / "carousel.json", {"slides": [{"type": "cover"}, {"kicker": "The twist"}, {"kicker": "Belrise Industries"}]})
    ef.write(root / f"studio/posters/{MID}-cover/poster.json", {"coverTest": {"artwork": {"chose": "bm-marble-2", "why": "the stone"}}})
    (root / "studio/shapes.json").write_text((REPO / "studio/shapes.json").read_text())
    assert ef.shelf(MID) == 0 and ef.tidy(MID) == 0
    spec = ef.read(d / "carousel.json")
    assert spec["artShelf"] == {"bookmark": "marble-2", "why": "the stone"}
    assert "kicker" not in spec["slides"][1] and spec["slides"][2]["kicker"] == "Belrise Industries"


def test_a_deep_dive_is_one_story_and_never_counted_as_a_roundup(tmp_path, monkeypatch):
    """PR 439's reserve stories need five different stories; a deep dive has one (found when 439 and 444 were tested together)"""
    import fact_pack
    import post_budget
    import reserve_stories
    import trial_facts
    monkeypatch.setattr(trial_facts, "ROOT", tmp_path)
    (tmp_path / "studio/carousels" / "midday-2099-01-05").mkdir(parents=True)
    monkeypatch.setattr(post_budget, "phase_on", lambda *a: True)
    monkeypatch.setattr(fact_pack, "sources", lambda *a, **k: None)
    monkeypatch.setattr(fact_pack, "draft", lambda *a, **k: [{"id": f"F{n:02}", "text": "x", "status": "OK", "cited": ["S1"]} for n in range(6)])
    monkeypatch.setattr(reserve_stories, "fill", lambda *a: pytest.fail("a deep dive has no reserve stories"))
    assert trial_facts.run("midday-2099-01-05", True, urls=["https://a.example/1"], brief="one subject", need=5).startswith("FACTS DONE")


@pytest.mark.parametrize("slug", ["premarket-2026-12-21", MID, "postmarket-2026-12-21"])
def test_the_art_stage_never_buys_the_cover_call_again(root, slug, tmp_path):
    """cover_build.finish rewrites the HOOK line of notes.md; the creative stage reads notes.md"""
    import produce
    st = next(s for s in produce.stages_for(slug) if s.name == "creative")
    d = tmp_path / "post"
    d.mkdir()
    ins = [d / "carousel.json", d / "notes.md"]
    ins[0].write_text("{}")
    ins[1].write_text("HOOK: the plan's heading")
    old = {"inputs": produce.digest(ins)}
    ins[1].write_text("HOOK: the cover's own words")
    assert produce.same_inputs(slug, st, ins, [], old, d)


def test_a_joining_word_is_no_shared_subject(root):
    """"while" and "loss" brought a US biotech and two stock tips into the facts call of a car-parts maker (E-220)"""
    rows = [{"headline": "Fund buys the dip after massive loss while others sell", "links": ["https://a.example/1"]},
            {"headline": "Rico Auto Industries wins an order", "links": ["https://a.example/2"]}]
    f = ef.ROOT / "news/morning/2026-12-16/candidates.json"
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps({"candidates": rows}))
    sub = {"subject": "Rico Auto Industries: up 7%", "title": "Rico Auto up 7% while its profit was a loss"}
    assert ef.related(sub, datetime(2026, 12, 16).date(), []) == ["https://a.example/2"]


def test_a_late_link_of_the_editor_is_read_and_a_refused_one_says_why(root, packs, monkeypatch):
    """midday-2026-12-26-v8: its one article came out after the edition's hour, and the build said it could not be read"""
    import edition_clock
    import fact_pack
    import market_gate
    slug = "midday-2026-12-26-v8"
    for m in (fact_pack, market_gate):
        monkeypatch.setattr(m, "ROOT", root)
    monkeypatch.setattr(market_gate, "holidays", lambda: set())
    came = ["2026-12-27T09:00:00+05:30"]
    monkeypatch.setattr(fact_pack, "read_once", lambda d, url: ({"headline": "RBI weighs relief for gold loan lenders", "published": came[0],
                                                               "domain": "a.in", "paragraphs": ["Gold fell 9%."], "words": 3}, "plain"))
    ef.folder(slug).mkdir(parents=True, exist_ok=True)
    edition_clock.context(slug, datetime.fromisoformat("2026-12-26T21:20:00+05:30"))
    sub = {"subject": "", "urls": ["https://a.in/1"], "session": {}, "angle": "", "figures": [], "note": "", "lens": "", "title": "", "ticker": ""}
    assert "after this post's cutoff" in ef.thin(slug, sub) and not packs.calls
    came[0] = "2026-12-26T17:55:32+05:30"
    packs.answers.append("FACTS DONE")
    assert ef.thin(slug, sub) == "" and sub["subject"].startswith("RBI weighs relief")          # the refusal of the first attempt does not stay
