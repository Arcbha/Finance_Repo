"""E-616: a second line made short without losing what it says; a body line that ties what no fact ties; failed requests counted;
the planner's own pictures reach the shortlist. Lines are real ones from saved posts unless said."""
import json
import sys
from pathlib import Path
import pytest
sys.path.insert(0, str(Path(__file__).parent))
import art_direction
import artwork_shortlist
import fact_ties
import post_budget
import short_sentences as ss
import slide_build

HERE = Path(__file__).resolve().parent.parent
PARKED = HERE / "studio/benchmarks/creative-trial/parked/studio/carousels/evening-2026-12-29-v2"


@pytest.mark.parametrize("was,head,printed,now", [
    ("Crisil Ratings expects basmati rice exporters to keep a bigger share of sales as operating profit this fiscal.", "Basmati exporters could earn 8.5%", "",
     "Crisil Ratings sees basmati exporters keeping a bigger share of sales as operating profit this fiscal."),
    ("In the second half of FY27, gold-loan lenders could face higher costs than in the first half.", "", "", "In FY27’s second half, gold-loan lenders could face higher costs than in the first half."),
    ("The market value fell for owners of Rail Vikas Nigam Limited shares, separately from any cash payout.", "", "",
     "The market value fell for Rail Vikas Nigam Limited shareholders, separately from any cash payout."),
    ("More trading can lift fee revenue, but people tracking exchange earnings also need to know what gets traded.", "", "",
     "More trading can lift fee revenue. But people tracking exchange earnings also need to know what gets traded."),
])
def test_long_lines_fit_with_nothing_lost(was, head, printed, now):
    assert ss.fit_dek(was, 16, head, printed) == now


@pytest.mark.parametrize("a,b", [
    ("Exporters could earn more this fiscal.", "Exporters could earn more."), ("Margins may rise.", "Margins rise."), ("Net profit rose 5%.", "Profit rose 5%."),
    ("As dearer oil fed inflation, prices fell.", "As oil fed inflation, prices fell."), ("The board has not approved it.", "The board approved it."), ("It fell about 3%.", "It fell 3%.")])
def test_a_cut_that_loses_a_meaning_is_never_the_same(a, b):
    assert not ss.same(a, b)


def test_no_period_hedge_or_basis_leaves_any_old_line():
    old = "Shareholders should note AE Group's estimated margin is above Belrise Industries' manufacturing margin for April to June."
    got = ss.fit_dek(old, 16)
    assert got is None or ss.same(old, got)
    assert ss.fit_dek("Operating margins (profit as a share of sales) are expected to improve by 0.5 to 0.75 percentage points this fiscal.", 16) is None


FACTS = [{"text": "Exports rose 18% on higher prices.", "background": "Europe is the largest market."},
         {"text": "Export volumes are expected to remain largely unchanged at 6.5 million tonnes this fiscal."},
         {"text": "Longer routes have delayed cargo.", "background": "West Asia tensions have disrupted shipping routes."}]


def test_a_place_needs_a_fact_that_speaks_of_it():
    assert fact_ties.check("Buyers in Iran paying more per tonne lifted sales.", FACTS)
    assert not fact_ties.check("The forecast comes as shipping through West Asia faces delays.", FACTS)
    assert not fact_ties.check("Iran is far away.", FACTS)


def test_a_forecast_is_not_told_as_done():
    assert fact_ties.check("Prices rose a year after volumes held flat.", FACTS)
    assert not fact_ties.check("Prices rose a year after volumes held flat.", [*FACTS, {"text": "Volumes were unchanged last year, a flat year."}])


@pytest.fixture
def post(tmp_path, monkeypatch):
    slug = "evening-2026-12-29-v2"
    on = {ss.SWITCH, fact_ties.SWITCH}
    keep = post_budget.phase_on
    monkeypatch.setattr(post_budget, "phase_on", lambda n, s=None: n in on or keep(n, s))
    return slug, on


def test_the_saved_basmati_plan_line_is_kept_and_unlocked_only_for_length(post):
    slug, on = post
    spec = json.loads((PARKED / "carousel.json").read_text())
    s = spec["slides"][4]
    assert slide_build.fitted_deks(slug, spec, [5], lambda n: []) and "this fiscal" in s["dek"] and len(s["dek"].split()) == 16
    assert s["lockedCopy"]["dek"] == s["dek"] and not s["reword"]
    spec = json.loads((PARKED / "carousel.json").read_text())
    assert not slide_build.fitted_deks(slug, spec, [5], lambda n: ["'X' alone"] if "sees" in spec["slides"][4]["dek"] else [])
    assert "expects" in spec["slides"][4]["dek"]
    on.clear()
    assert not slide_build.fitted_deks(slug, spec, [5], lambda n: [])


def test_the_plans_own_line_replaces_a_false_tie():
    facts = json.loads((PARKED / "facts.json").read_text())["facts"]
    s = json.loads((PARKED / "carousel.json").read_text())["slides"][1]
    assert "West Asia paying more" in s["copy"][0]
    assert fact_ties.own_line(s, facts) and s["copy"] == [s["openLine"]] and not fact_ties.own_line(s, facts)


def test_the_planners_pictures_name_the_storys_things():
    spec = {"visuals": ["tiger"], "slides": [{"picture": {"subject": "A long goods train in the rain"}}, {"picture": {"subject": "Train tracks at night"}}, {"picture": {"subject": "Night sky"}}]}
    seen = artwork_shortlist.planned(spec)
    assert set(artwork_shortlist.shown_in(seen, {"train", "tiger", "night", "bus"})) == {"train", "tiger"}
    assert "deal" not in artwork_shortlist.story_types(["Basmati exports are projected to rise 18%."])
    assert artwork_shortlist.subjects(["Basmati rice exports rose."]) == ["food"]


def test_the_surprise_stands_on_two_facts_and_stays_a_forecast(tmp_path, monkeypatch):
    monkeypatch.setattr(art_direction, "ROOT", tmp_path)
    d = tmp_path / "studio/carousels/x"
    d.mkdir(parents=True)
    (d / "facts.json").write_text(json.dumps({"facts": [{"id": "F01", "text": "Revenue is expected to rise 18%.", "status": "OK"}, {"id": "F02", "text": "Volumes are expected to stay flat.", "status": "OK"},
                                                        {"id": "F03", "text": "A rumour.", "status": "UNSURE"}]}))
    monkeypatch.setattr(art_direction, "on", lambda n, s: n == art_direction.ANGLE)
    keep = lambda ids, line: (spec := {}, art_direction.keep_angle("x", {"surprise": {"facts": ids, "line": line}, "visuals": ["Rice"]}, spec), spec)[2]  # noqa: E731
    assert keep(["F01", "F02"], "Sales could rise while tonnes stay flat")["surprise"]["facts"] == ["F01", "F02"]
    assert "surprise" not in keep(["F01", "F02"], "Sales rise while tonnes stay flat")
    assert "surprise" not in keep(["F01", "F03"], "Sales could rise") and keep([], "")["visuals"] == ["rice"]
    assert "surprise" in art_direction.ask_angle("x") and "{{" not in art_direction.ask_angle("x")
    monkeypatch.setattr(art_direction, "on", lambda n, s: False)
    assert art_direction.ask_angle("x") == ""


def test_failed_requests_are_counted_beside_the_billed_tokens(tmp_path, monkeypatch):
    monkeypatch.setenv("DEEPSEEK_API_KEY", "x")
    monkeypatch.setenv("SLUG", "")
    import threading
    import urllib.error
    import urllib.request
    import deepseek_proxy as dp

    class Answer:
        status = 500
        def getheader(self, k): return "application/json"
        def getheaders(self): return []
        def read(self): return b'{"type":"error"}'

    class Line:
        def __init__(self, *a, **k): pass
        def request(self, *a, **k): pass
        def getresponse(self): return Answer()
        def close(self): pass
    monkeypatch.setattr(dp, "HTTPSConnection", Line)
    monkeypatch.setattr(dp, "OUT", tmp_path / "u.json", raising=False)
    monkeypatch.setattr(dp, "SLUG", "")
    monkeypatch.setattr(dp, "USAGE", {"requests": 0, "input": 0, "output": 0, "cache_read": 0, "cache_write": 0})
    srv = dp.ThreadingHTTPServer(("127.0.0.1", 0), dp.Relay)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    try:
        with pytest.raises(urllib.error.HTTPError):
            urllib.request.build_opener(urllib.request.ProxyHandler({})).open(urllib.request.Request(f"http://127.0.0.1:{srv.server_port}/v1/messages", data=b"{}", method="POST"), timeout=5)
    finally:
        srv.shutdown()
    got = json.loads((tmp_path / "u.json").read_text())
    assert got["requests"] == 1 and got["failed"] == {"500": 1} and got["input"] == got["output"] == 0


def test_the_ledger_tells_failed_requests_apart_from_answers():
    import token_ledger as tl
    r = {"measurements": [{"model": "deepseek", "tokens": 500, "requests": 3, "failed": {"500": 2}, "detail": {"input": 400, "output": 100}}]}
    book, unknown = tl.tokens_of(r)
    assert book["deepseek"]["calls"] == 1 and book["deepseek"]["requests"] == 3 and book["deepseek"]["tokens"] == 500 and not unknown
    assert tl.failed_of(r) == {"deepseek": {"500": 2}}
    assert tl.tokens_of({"measurements": [{"model": "deepseek", "tokens": None, "requests": 1, "failed": {"500": 1}}]}) == ({}, [])
