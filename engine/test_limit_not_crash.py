"""E-509, E-513, E-514: the three first attempts of 26 Dec 2026 that stopped for a cause of our own"""
import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))


def test_the_server_answers_whatever_its_role_does(tmp_path):
    import studio_role
    import threading

    class Server(studio_role.socketserver.UnixStreamServer):
        matrix, carousel_job, directory = {}, False, tmp_path

        def run_role(self, role, brief):
            if role == "limit":
                raise studio_role.RoleFailure("Both Claude accounts are unavailable for opus.", "2026-12-26T18:00:00+05:30", "claude")
            raise KeyError("sheets")
    path = tmp_path / "s"
    with Server(str(path), studio_role.RoleHandler) as server:
        threading.Thread(target=server.serve_forever, daemon=True).start()
        os.environ["RM_STUDIO_ROLE_SOCKET"] = str(path)
        try:
            got = studio_role.call_role_server("limit", "")
            assert got["retry_at"] == "2026-12-26T18:00:00+05:30" and "unavailable" in got["error"]
            assert (tmp_path / "provider-reset").read_text().strip() == got["retry_at"]
            assert "KeyError" in studio_role.call_role_server("other", "")["error"]
        finally:
            del os.environ["RM_STUDIO_ROLE_SOCKET"]
            server.shutdown()


def test_the_server_and_what_it_calls_share_one_failure_class(tmp_path):
    """run as a script, `except RoleFailure` missed the one creative_director raised through its own import"""
    code = ("import argparse, runpy, sys; sys.path.insert(0, 'engine')\n"
            "def look(*a): sys.exit(0 if sys.modules.get('studio_role') is sys.modules['__main__'] else 3)\n"
            "argparse.ArgumentParser.parse_args = look\nrunpy.run_path('engine/studio_role.py', run_name='__main__')")
    assert subprocess.run([sys.executable, "-c", code], cwd=ROOT, capture_output=True).returncode == 0


def test_a_body_too_long_that_tells_a_figure_twice_loses_that_sentence():
    import slide_build as sb
    s = {"heading": "Shriram Food Industry keeps most of its IPO proceeds", "dek": "Shriram Food Industry gets over 80% of the money raised in its offer. The week's split differs.",
         "block": "para", "type": "clip", "kicker": "Shriram Food Industry offer", "component": "BODY 2",
         "copy": ["Shriram Food Industry's IPO is ₹150.43 crore, with a price band of ₹52 to ₹57 per share. Fresh capital accounts for over 80% of that issue."]}
    long, twice = "slide 5: 52 words on the slide (≤ 50)", "80 % appears in both ‘a’ and ‘b’"
    assert sb.only_long([long, twice]) and sb.only_long([long]) and not sb.only_long([twice]) and not sb.only_long([long, "no dek"])
    look = lambda: [twice] if "80%" in s["copy"][0] else []  # noqa: E731
    assert sb.shorten({"slides": [s]}, 1, look)
    assert s["copy"] == ["Shriram Food Industry's IPO is ₹150.43 crore, with a price band of ₹52 to ₹57 per share."]


JAKSON = ("# Diesel generator manufacturer Jakson Powergen confidentially files IPO papers with Sebi\n2026-12-26T10:13:33+05:30\n\n"
          "Jakson Powergen, known for manufacturing diesel generator sets, has filed draft papers with Sebi. The company operates facilities at Kalsar, Gujarat. "
          "Its diesel generator portfolio, powered by Cummins engines, ranges from 5 kVA to 3,750 kVA and complies with CPCB IV+ emission standards.")
GOLD = ("# Baanganga Gold gets Sebi nod for Rs 720 crore IPO\n2026-12-24T19:11:06+05:30\n\nBaanganga Gold & Diamond Ltd received final observations from Sebi. "
        "Under the OFS, promoter Navratanmal Jeetmal Ganna will sell shares worth up to Rs 120 crore, while Jinesh Navratanmal Ganna will offload shares worth up to Rs 60 crore.")


def test_another_companys_promoters_never_fill_a_post(tmp_path, monkeypatch):
    import fact_pack
    monkeypatch.setattr(fact_pack, "folder", lambda s: tmp_path)
    monkeypatch.setattr(fact_pack, "source_texts", lambda s: {"S01": JAKSON, "S02": GOLD})
    (tmp_path / "facts.json").write_text(json.dumps({"facts": []}))
    (tmp_path / "sources.json").write_text(json.dumps([{"id": "S01", "url": "https://a.example/1"}, {"id": "S02", "url": "https://a.example/2"}]))
    row = {"id": "F01", "text": "Jakson Powergen has filed draft papers with Sebi.", "status": "OK"}
    saved = {"id": "F07", "text": "Under the OFS, promoter Navratanmal Jeetmal Ganna will sell shares worth up to ₹120 crore, while Jinesh Navratanmal Ganna will "
             "offload shares worth up to ₹60 crore.", "own_sentence": True, "status": "OK", "cited": ["S02"], "verified_in": ["S02"]}      # an earlier attempt's
    for stood, before in ((["S01"], []), (["S01", "S02"], []), (["S01"], [saved]), (["S01", "S02"], [saved])):
        got = fact_pack.top_up("midday-2099-01-05", [{**row, "cited": stood, "verified_in": ["S01"]}], before, 9)
        assert not any("Ganna" in r["text"] for r in got)


def test_an_aside_told_word_for_word_does_not_take_the_figure():
    import fact_pack
    import fig_meaning
    fact = "{}'s diesel generator portfolio, powered by Cummins engines, ranges from 5 kVA to 3,750 kVA and complies with CPCB IV+ emission standards."
    ok = lambda who: fig_meaning.backs(fact.format(who), JAKSON, fact_pack.NOT_FIGURES, [JAKSON, GOLD])  # noqa: E731
    assert ok("Jakson Powergen") and not ok("Baanganga Gold")


def test_filing_words_alone_make_no_related_story(tmp_path, monkeypatch):
    import datetime
    import edition_flow
    import morning
    monkeypatch.setattr(morning, "OUT", tmp_path)
    (tmp_path / "2099-01-05").mkdir()
    (tmp_path / "2099-01-05/candidates.json").write_text(json.dumps({"candidates": [
        {"headline": "EQT-backed Straive files DRHP with Sebi for Rs 3,000 crore IPO", "links": ["https://a.example/straive"]},
        {"headline": "Jakson Powergen files IPO papers with Sebi", "links": ["https://a.example/jakson"]}]}))
    sub = {"subject": "Diesel generator manufacturer Jakson Powergen confidentially files IPO papers with Sebi", "title": ""}
    assert edition_flow.related(sub, datetime.date(2099, 1, 5), []) == ["https://a.example/jakson"]


def test_a_day_on_the_cover_brings_the_fact_that_dates_it(tmp_path, monkeypatch):
    import cover_build
    d = tmp_path / "studio/carousels/midday-2099-01-05"
    d.mkdir(parents=True)
    monkeypatch.setattr(cover_build, "ROOT", tmp_path)
    (d / "notes.md").write_text("# Notes\n\n## Facts\n\n| key | fact (as it goes on screen) | who | source 1 | source 2 | status |\n|---|---|---|---|---|---|\n"
                                "| F01 | Three IPOs open on December 28. | bidders | S01 | — | OK |\n| F02 | All three IPOs close on December 30. | bidders | S01 | — | OK |\n")
    own = "F01 | Three IPOs open on December 28. | bidders | S01 | — | OK · values 28"
    slide = {"title": "IPO bids close *December 30*", "fact": own}
    assert cover_build.hold_facts(slide, "midday-2099-01-05") == ["F02"] and "December 30" in slide["fact"]
    for title in ("IPO bids open December 28", "IPO bids close January 3"):
        slide = {"title": title, "fact": own}
        assert cover_build.hold_facts(slide, "midday-2099-01-05") == [] and slide["fact"] == own
