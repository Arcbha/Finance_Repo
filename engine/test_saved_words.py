"""slides already in the post that today's checks refuse get the free repairs a new answer gets, before the copy stage stops the post or a
retry pays for the slide again. The slides are saved ones: premarket-2026-12-23-v9 and premarket-2026-12-23 (builds of 23 and 24 December)"""
import json

import pytest

import claims
import clear_copy
import slide_build as sb

NASDAQ = {"kicker": "Nasdaq tumble", "heading": "Nasdaq Composite falls 349.60 points", "block": "rows", "who": "Indian tech stock holders", "cite": "F12",
          "dek": "Indian tech stock holders face fresh uncertainty around AI after US chip export legislation passed.",
          "fact": "The Nasdaq Composite declined 349.60 points, or 1.40%, to 24,667.68 on 22 Dec 2026.",
          "rows": [{"name": "Nasdaq close", "value": "24,667.68", "change": "down 1.40%"}, {"name": "Drop in points", "value": "349.60"},
                   {"name": "Session date", "value": "22 Dec 2026"}]}
AMD = {"kicker": "Chip selloff", "heading": "Advanced Micro Devices falls 8% in chip selloff", "block": "para", "who": "Indian investors tracking US tech stocks",
       "dek": "Indian investors tracking US tech stocks saw AMD fall 8% on Tuesday as chips sold off.", "cite": "F11",
       "copy": ["AMD designs computer chips. Semiconductor is another word for these chips."],
       "fact": "AMD shares plunged 8% on Tue 22 Dec 2026 amid the semiconductor selloff."}
BUYBACK = {"kicker": "Share buyback", "heading": "Vedanta Aluminium approves buyback of up to 8 crore shares", "block": "para", "cite": "F02",
           "dek": "Vedanta Aluminium shareholders could sell eligible shares back to the company.", "who": "Vedanta Aluminium shareholders",
           "copy": ["A buyback is the company buying its own shares back.", "Up to 8 crore shares of Re 1 face value were approved on 22 Dec 2026."],
           "fact": "Vedanta Aluminium's buyback covers up to 8 crore fully paid-up equity shares of face value Re 1, approved on 22 Dec 2026."}


@pytest.fixture
def post(tmp_path, monkeypatch):
    def make(*slides):
        full = [{"type": "clip", "component": f"BODY {n}", "builtBy": "slide_build", "art": "a chip on a desk", "layout": x, **json.loads(json.dumps(s))}
                for n, (s, x) in enumerate(zip(slides, ("stack-bottom", "split-vertical", "centered-poster")), 1)]
        for s in full:
            s["lockedCopy"] = {k: s[k] for k in ("heading", "dek")}
        spec = {"slug": "premarket-2026-12-23", "plannedBy": "editorial-coordinator",
                "slides": [{"type": "cover", "layout": "full-bleed-caption"}, *full, {"type": "end", "layout": "centered-poster"}]}
        (tmp_path / "carousel.json").write_text(json.dumps(spec))
        (tmp_path / "facts.json").write_text(json.dumps({"facts": [{"id": s["cite"], "text": s["fact"], "status": "OK"} for s in slides]}))
        monkeypatch.setattr(sb, "folder", lambda slug: tmp_path)
        monkeypatch.setattr(clear_copy, "on", lambda slug: False)
        return spec
    return make


def put_right(spec):
    nums = range(2, len(spec["slides"]))
    pack, allowed = sb.facts("premarket-2026-12-23"), sb.layouts()
    before = sb.check_all(spec, nums, pack, allowed)
    done = sb.put_right("premarket-2026-12-23", spec, nums, pack, allowed)
    return before, done, sb.check_all(spec, nums, pack, allowed)


def told_twice(bad):
    return {n for n, p in bad.items() if any("appears in both" in x for x in p)}


def test_saved_words_are_put_right_without_a_call(post):
    spec = post(NASDAQ, AMD)
    before, done, after = put_right(spec)
    assert told_twice(before) == {2, 3} and not told_twice(after) and len(done) >= 2
    assert [r["name"] for r in spec["slides"][1]["rows"]] == ["Nasdaq close", "Session date"]
    assert spec["slides"][2]["dek"] == spec["slides"][2]["lockedCopy"]["dek"] == "Indian investors tracking US tech stocks saw AMD fall on Tuesday as chips sold off."


def test_a_figure_its_sentence_needs_stays_and_the_slide_still_stops(post):
    spec = post(BUYBACK)
    before, _, after = put_right(spec)
    assert told_twice(before) == told_twice(after) == {2} and spec["slides"][1]["copy"] == BUYBACK["copy"]


def test_a_slide_that_passes_is_never_touched(post, monkeypatch):
    spec = post(NASDAQ, AMD)
    real = sb.check_all
    monkeypatch.setattr(sb, "check_all", lambda sp, nums, p, a: {n: x for n, x in real(sp, nums, p, a).items() if n == 2})
    monkeypatch.setattr(sb, "plain_terms", lambda slug, sp, p, a: [s.update(kicker="Changed") for s in sp["slides"]] and [])
    put_right(spec)
    assert spec["slides"][2]["kicker"] == AMD["kicker"] and spec["slides"][2]["dek"] == AMD["dek"]


def test_a_repair_that_opens_something_is_taken_back(post, monkeypatch):
    spec = post(NASDAQ)
    monkeypatch.setattr(claims, "settle", lambda s, articles, told="": [s.update(dek="Nasdaq Composite falls 349.60 points, 349.60 points.")] and ["worse"])
    _, done, _ = put_right(spec)
    assert spec["slides"][1]["dek"] == NASDAQ["dek"] and not any("worse" in x for x in done)


def test_a_retry_mends_a_finished_slide_and_pays_for_nothing(post, tmp_path, monkeypatch):
    post(NASDAQ)
    real = sb.check_all
    monkeypatch.setattr(sb, "check_all", lambda sp, nums, p, a: {n: [y for y in x if "appears in both" in y] for n, x in real(sp, nums, p, a).items()
                                                                if any("appears in both" in y for y in x)})
    asked = []
    assert sb.plan("premarket-2026-12-23", ask_fn=lambda msg: asked.append(msg) or ({}, {})) == 0 and not asked
    assert len(json.loads((tmp_path / "carousel.json").read_text())["slides"][1]["rows"]) == 2


def test_a_resumed_post_gets_its_picture_once_the_words_are_mended(post, monkeypatch):
    """midday-2026-12-19-v2 came back at the picture stage: "no picture while its words fail", for words this code mends"""
    import compose
    import types
    post(NASDAQ)
    monkeypatch.setattr(compose, "composable", lambda s, n, N: 1 < n < N)
    monkeypatch.setattr(sb.post_budget, "phase_on", lambda *a: False)
    monkeypatch.setattr(sb, "problems", lambda n, s, *a: ["still told twice"] if len(s["rows"]) == 3 else [])
    asked = []
    monkeypatch.setattr(sb.subprocess, "run", lambda cmd, **k: asked.append(cmd) or types.SimpleNamespace(returncode=0, stdout='{"path": "a.png", "reused": true}', stderr=""))
    assert sb.art("premarket-2026-12-23") == 1 and len(asked) == 1 and not sb.art.refused
