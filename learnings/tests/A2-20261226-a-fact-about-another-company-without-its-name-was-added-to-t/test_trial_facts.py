"""2026-12-22: the one-call fact pack runs before the planner for a post whose 3_fact_pack phase is on."""
import fact_pack
import post_budget
import trial_facts


def setup(tmp_path, monkeypatch, rows, on=True):
    monkeypatch.setattr(trial_facts, "ROOT", tmp_path)
    monkeypatch.setattr(post_budget, "phase_on", lambda name, slug=None: on and name != "12_reserve_stories")
    monkeypatch.setattr(fact_pack, "candidate_urls", lambda slug, n: ["https://a", "https://b"])
    monkeypatch.setattr(fact_pack, "sources", lambda slug, urls: None)

    def draft(slug, brief="", single_source=False):
        d = tmp_path / "studio/carousels" / slug
        d.mkdir(parents=True, exist_ok=True)
        (d / "facts.md").write_text("| key | fact |\n|---|---|\n| F01 | x |\n")
        return rows
    monkeypatch.setattr(fact_pack, "draft", draft)
    return tmp_path / "studio/carousels/p/notes.md"


def test_enough_ok_rows_write_notes_and_skip_the_facts_stage(tmp_path, monkeypatch):
    notes = setup(tmp_path, monkeypatch, [{"id": f"F0{i}", "text": "x 1%", "status": "OK"} for i in range(5)] + [{"status": "HOLD"}])
    note = trial_facts.run("p")
    assert "FACTS DONE" in note and "Do not commission" in note
    assert "| F01 |" in notes.read_text()


def test_too_few_ok_rows_leave_notes_alone(tmp_path, monkeypatch):
    notes = setup(tmp_path, monkeypatch, [{"status": "OK"}] * 2)
    assert "ONE facts stage" in trial_facts.run("p") and not notes.exists()


def test_phase_off_does_nothing(tmp_path, monkeypatch):
    notes = setup(tmp_path, monkeypatch, [{"status": "OK"}] * 5, on=False)
    assert trial_facts.run("p") == "" and not notes.exists()


def test_phase_slugs_switch(monkeypatch):
    import edition_budget
    monkeypatch.setattr(edition_budget, "ECON", {"budget": {"phases": {}, "phase_slugs": {"3_fact_pack": ["x-2099-01-01"]}}})
    assert post_budget.phase_on("3_fact_pack", "x-2099-01-01")
    assert not post_budget.phase_on("2_slide_build", "x-2099-01-01")
    assert not post_budget.phase_on("3_fact_pack", "y-2099-01-01")


def test_article_mode_accepts_one_source_and_notes_hold_only_usable_rows(tmp_path, monkeypatch):
    rows = [{"id": f"F0{i}", "text": f"fact {i} rose 5%", "status": "OK", "verified_in": ["S01"]} for i in range(1, 5)]
    rows.append({"id": "F09", "text": "held 7%", "status": "HOLD", "verified_in": []})
    notes = setup(tmp_path, monkeypatch, rows)
    (tmp_path / "studio/carousels/p").mkdir(parents=True, exist_ok=True)
    (tmp_path / "studio/carousels/p/sources.json").write_text('[{"id": "S01", "url": "https://x/a"}]')
    note = trial_facts.run("p")
    text = notes.read_text()
    assert "FACTS DONE" in note and "at most 10 calls" in note
    assert "| F01 |" in text and "F09" not in text and "S01 — https://x/a" in text


def test_check_single_source_rule():
    texts = {"S01": "Shares rose 5.2% to Rs 410 on Monday.", "S02": "Unrelated story about rain."}
    fact = [{"id": "F01", "text": "Shares rose 5.2% to Rs 410", "sources": ["S01"]}]
    assert fact_pack.check(fact, texts)[0]["status"] == "HOLD"
    got = fact_pack.check(fact, texts, single_source=True)[0]
    assert got["status"] == "OK" and got["reason"] == "article"
    wrong = [{"id": "F02", "text": "Shares rose 9.9% to Rs 410", "sources": ["S01"]}]
    assert fact_pack.check(wrong, texts, single_source=True)[0]["status"] == "DROPPED"


def test_trial_facts_cap_is_ten():
    import flash_contain
    assert flash_contain.DEFAULTS["kind_limits"]["facts"] == 10


def test_notes_table_is_citable_by_the_coordinator(tmp_path, monkeypatch):
    """22 Dec test build: the header said 'dropped', so editorial_coordinator.fact_index skipped the whole section"""
    import editorial_coordinator
    monkeypatch.setattr(trial_facts, "ROOT", tmp_path)
    rows = [{"id": "F04", "text": "Capri raised ₹3,500 crore", "status": "OK", "verified_in": ["S04"]},
            {"id": "F07", "text": "Kross rose 19%", "status": "OK", "verified_in": ["S05"]}]
    for article in (True, False):
        idx = editorial_coordinator.fact_index(trial_facts.notes_table("p", rows, article))
        assert {"F04", "F07"} <= set(idx), (article, idx)


def test_codex_login_falls_back_to_the_planner_home_and_secret(tmp_path):
    import json
    import studio_role
    home = tmp_path / "h"; home.mkdir()
    (home / "auth.json").write_text(json.dumps({"tokens": {"access_token": "live"}}))
    (tmp_path / "codex-live-home").write_text(str(home))
    assert studio_role.codex_login({"RUNNER_TEMP": str(tmp_path)})["tokens"]["access_token"] == "live"
    (tmp_path / "codex-live-home").unlink()
    got = studio_role.codex_login({"RUNNER_TEMP": str(tmp_path), "CODEX_AUTH_JSON": json.dumps({"tokens": {"access_token": "s"}})})
    assert got["tokens"]["access_token"] == "s"


def test_a_distance_from_the_peak_agrees_with_the_companys_own_close():
    """test 52 (E-304): ₹349.80 is 35% below ₹538, the article said around 30%"""
    peak = "Acme Metal shares are around 30% below their 52-week high of ₹538, recorded in June 2026."
    row = lambda t: {"text": t, "status": "OK", "figures": []}  # noqa: E731
    out = fact_pack.own_prices([row("Acme Metal shares closed at ₹349.80 on Friday."), row(peak)])[1]
    assert out["text"] == "Acme Metal shares are about 35% below their 52-week high of ₹538, recorded in June 2026."       # worked out from the two prices (E-291)
    assert "35%" in out["figures"] and "30%" not in out["figures"] and "538" in " ".join(out["figures"])
    assert fact_pack.own_prices([row("Acme Metal shares closed at ₹376.60 on Friday."), row(peak)])[1]["text"] == peak
    assert fact_pack.own_prices([row("Other Metal shares closed at ₹349.80 on Friday."), row(peak)])[1]["text"] == peak


def test_the_headlines_own_news_is_a_stated_fact():
    """E-307: all its words are the company's and the headline's, so nothing was left to look for and the main fact was held"""
    art = ("# Pernod Ricard India confidentially files IPO papers with Sebi\n\nThe Indian subsidiary of Pernod Ricard has filed its draft IPO "
           "papers confidentially with market regulator Sebi. Medquimica has been part of the Lupin Group since 2015.")
    assert fact_pack.stated("Pernod Ricard India has confidentially filed draft IPO papers with Sebi", art)
    assert not fact_pack.stated("Pernod Ricard India has not filed draft IPO papers with Sebi", art)
    assert fact_pack.stated("Medquimica has been part of the Lupin Group since 2015", art)
    assert not fact_pack.stated("Medquimica has been part of the Lupin Group since 2016", art)


def test_a_deep_dive_one_fact_short_is_topped_up_without_a_call(tmp_path, monkeypatch):
    """evening-2026-12-21-v5: the second draft had four facts, the first had a fifth good one, and the post stopped twice (E-374)"""
    import json
    import fact_pack
    d = tmp_path / "studio/carousels/evening-2099-01-05"
    d.mkdir(parents=True)
    monkeypatch.setattr(fact_pack, "folder", lambda s: d)
    story = ("# Acme Steel opens a plant in Odisha\n2099-01-05T09:00:00+05:30\n\nAcme Steel opened its second plant in Odisha with room for 400 workers. "
             "The Odisha government gave Acme Steel land near Paradip port for the project last spring season. "
             "It will hire more people. Banks led by Canara lent Acme Steel ₹900 crore for the project's machines. We think you should buy.")
    monkeypatch.setattr(fact_pack, "source_texts", lambda s: {"S01": story})
    (d / "facts.json").write_text(json.dumps({"facts": []}))
    (d / "sources.json").write_text(json.dumps([{"id": "S01", "url": "https://a.example/1"}]))
    first = {"id": "F01", "text": "Acme Steel opened its second plant in Odisha with room for 400 workers.", "status": "OK", "cited": ["S01"], "verified_in": ["S01"]}
    lost = {"id": "F03", "text": "Banks led by Canara lent Acme Steel ₹900 crore for the project's machines.", "status": "OK", "cited": ["S01"], "verified_in": ["S01"]}
    wrong = {"id": "F04", "text": "Banks led by Canara lent Acme Steel ₹700 crore for buses in Kerala.", "status": "OK", "cited": ["S01"], "verified_in": ["S01"]}
    got = fact_pack.top_up("evening-2099-01-05", [first], [first, wrong, lost], 3)
    said = [r["text"] for r in got if r["status"] == "OK"]
    assert len(said) == 3 and lost["text"] in said and wrong["text"] not in said and any("Paradip" in x for x in said)
    assert not any("you should" in x or x.startswith("It ") for x in said) and len({r["id"] for r in got}) == 3
    assert fact_pack.top_up("evening-2099-01-05", got, [], 3) == got
    assert sum(r["status"] == "OK" for r in fact_pack.top_up("evening-2099-01-05", got, [], 9)) < 9          # an article with no more to say stays short


def test_a_sentence_about_another_company_is_never_added_to_the_post(tmp_path, monkeypatch):
    """midday-2026-12-26-v6: a related article about another company's IPO lent its promoters' share sale, which names no company (E-524)"""
    import json
    import fact_pack
    d = tmp_path / "studio/carousels/evening-2099-01-05"
    d.mkdir(parents=True)
    monkeypatch.setattr(fact_pack, "folder", lambda s: d)
    own = "# Acme Powergen files IPO papers with Sebi\n2099-01-05T09:00:00+05:30\n\nAcme Powergen filed draft IPO papers with Sebi through the confidential route."
    other = ("# Borel Gold gets Sebi nod for IPO\n2099-01-05T09:00:00+05:30\n\nBorel Gold received final observations from Sebi. Under the OFS, promoter Navin Mehta "
             "will sell shares worth up to ₹120 crore, while Jinesh Mehta will offload shares worth up to ₹60 crore. "
             "Rival Acme Powergen has two factories in Gujarat and Maharashtra with 700 workers in all.")
    monkeypatch.setattr(fact_pack, "source_texts", lambda s: {"S01": own, "S02": other})
    monkeypatch.setattr(fact_pack, "independent_sources", lambda t: t)
    (d / "facts.json").write_text(json.dumps({"facts": []}))
    (d / "sources.json").write_text(json.dumps([{"id": "S01", "url": "https://a.example/1"}, {"id": "S02", "url": "https://b.example/2"}]))
    said = [r["text"] for r in fact_pack.top_up("evening-2099-01-05", [], [], 6) if r["status"] == "OK"]
    assert not any("OFS" in x or "Borel" in x for x in said)
    assert any("two factories" in x for x in said)       # the same article may speak of the post's own company by name
