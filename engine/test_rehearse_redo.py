def test_every_set_of_slides_a_record_names_is_found():
    """the look before the last repair saw other slides: its set is signed again too (E-376)"""
    import rehearse
    a, b = {"01.mp4": "a" * 64, "02.png": "b" * 64}, {"01.mp4": "a" * 64, "02.png": "c" * 64}
    assert rehearse.file_sets({"files": a, "score": 5, "looks": [{"files": b, "x": {}}], "stages": {"review": {"seen": a}}}) == [a, b, a]


def test_a_post_that_was_never_rendered_has_no_look_to_carry_over(tmp_path, monkeypatch):
    """postmarket-2026-12-16-v2 stopped before its render: `--redo slides` crashed with "no exports in out/ — render first" """
    import rehearse
    (tmp_path / "studio/carousels/p").mkdir(parents=True)
    monkeypatch.setattr(rehearse.subprocess, "run", lambda *a, **k: (_ for _ in ()).throw(AssertionError("nothing to render yet")))
    assert rehearse.same_machine(tmp_path, "p", {}) is None


def test_hand_edits_after_the_last_look_are_found(tmp_path):
    """E-579: the saved look is matched to the slides it saw, not to the ones edited since"""
    import subprocess
    import rehearse
    g = lambda *a: subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.com", *a], cwd=tmp_path, check=True, capture_output=True, text=True).stdout  # noqa: E731
    d, c = tmp_path / "studio/carousels/p", tmp_path / "studio/posters/p-cover"
    d.mkdir(parents=True)
    c.mkdir(parents=True)
    g("init", "-q")
    assert rehearse.edited_since(tmp_path, "p") == (None, [])
    for f in (d / "carousel.json", d / "cold-read.json", d / ".post-state.json", c / "poster.html"):
        f.write_text("1")
    g("add", "-A")
    g("commit", "-qm", "look")
    look = g("rev-parse", "HEAD").strip()
    assert rehearse.edited_since(tmp_path, "p") == (look, [])
    for f in (d / "carousel.json", d / ".post-state.json", c / "poster.html"):
        f.write_text("2")
    g("commit", "-qam", "edit")
    assert rehearse.edited_since(tmp_path, "p") == (look, ["studio/carousels/p/carousel.json", "studio/posters/p-cover/poster.html"])


def test_the_stand_ins_are_the_posts_own_last_answers(tmp_path):
    """the newest build that asked speaks, taken or refused, in its order; an older build's words never do"""
    import json
    import rehearse
    words = lambda x: [{"2": {"copy": [x]}}, {}]  # noqa: E731
    calls = {"a": {"step": "slides", "req": "old", "at": "1", "reply": words("older")}, "c": {"step": "slides", "req": "new", "at": "4", "reply": words("second")},
             "b": {"step": "slides", "req": "new", "at": "3", "refused_reply": words("first")}, "d": {"step": "plan", "req": "old", "at": "1", "reply": "{}"},
             "e": {"step": "facts", "req": "old", "at": "0", "reply": {"content": [{"text": "[]"}]}}, "f": {"step": "slides", "req": "newest", "at": "5", "status": "sent"}}
    (tmp_path / ".paid-calls.json").write_text(json.dumps({"calls": calls}))
    got = rehearse.last_answers(tmp_path, tmp_path / "case")
    assert {k: len(v) for k, v in got.items()} == {"facts": 1, "plan": 1, "words": 2}
    assert "first" in (tmp_path / "case/words.json").read_text() and "second" in (tmp_path / "case/words-2.json").read_text()
    assert rehearse.last_answers(tmp_path / "none", tmp_path / "empty") == {}


def test_a_borrowed_cover_prints_this_posts_words(tmp_path):
    """another story's "3.8%" on the stand-in cover stopped every rehearsal of a post that had no cover yet"""
    import json
    import rehearse
    slides = [{"type": "cover", "title": "Belrise Industries looks beyond car parts", "copy": ["Start with the cash, then see what the deal could add."]},
              {"heading": "Lupin Ltd agrees $40 million Brazil unit sale"}, {"type": "end", "title": "Follow for the fall"}]
    (tmp_path / "carousel.json").write_text(json.dumps({"slides": slides}))
    spec = {"options": [{"id": "a", "claim": {"lines": ["US inflation", "eases to 3.8%"], "x": 60, "y": 216, "w": 860, "size": 104},
                         "dek": {"lines": ["It was 3.9% in October."], "x": 60, "y": 500, "w": 900, "size": 44}}]}
    rehearse.own_words(spec, tmp_path)
    o = spec["options"][0]
    said = " ".join(o["claim"]["lines"])
    assert said.replace("*", "") == slides[1]["heading"] and said.count("*") == 2 and o["claim"]["size"] in (118, 104, 96)
    assert any("$40 million" in x for x in o["claim"]["lines"]) and "3.9%" not in " ".join(o["dek"]["lines"])
    assert o["dek"]["y"] >= 216 + len(o["claim"]["lines"]) * o["claim"]["size"]
