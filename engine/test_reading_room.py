"""E-726: the last reading starts only when both halves fit at their hard bound. No estimate, no provider."""
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import claude_gate  # noqa: E402
import reading_room as R  # noqa: E402
import spend_guard as G  # noqa: E402

LIST = "Use these names when it is the same element: " + "; ".join(f"element {i}" for i in range(200)) + "\n"


@pytest.fixture
def box(tmp_path, monkeypatch):
    (tmp_path / "studio/jobs").mkdir(parents=True)
    Image.new("RGB", (768, 960)).save(tmp_path / "a.png")

    def make(tokens, **more):
        f = tmp_path / G.FILE
        f.parent.mkdir(parents=True, exist_ok=True)
        stop = (datetime.now(timezone.utc) + timedelta(hours=8)).isoformat()
        f.write_text(json.dumps({**{k: 0 for k in G.NEED}, "slug": "x", "stop": stop, "usd": 1, "night_usd": 1, "night_before": 0, "tokens": tokens, **more}))
        if not G.book(tmp_path, {"slug": "x"}).exists():
            G.start(tmp_path)
        return tmp_path
    monkeypatch.setattr(claude_gate, "upstream", lambda: pytest.fail("the provider was asked"))
    return make


def talk(**second):
    return [{"text": "Read them.", "images": [{"path": "a.png"}] * 8}, {"text": f"Now judge.\n{LIST}Verdict.", "images": [{"path": "a.png"}], **second}]


@pytest.mark.parametrize("second", [{}, {"fresh": True}])
def test_the_bound_is_never_under_what_the_gate_would_hold(box, second):
    import base64
    root, ms = box(10**6), talk(**second)
    data = {"type": "image", "source": {"type": "base64", "data": base64.b64encode((root / "a.png").read_bytes()).decode()}}
    turn = lambda m: {"role": "user", "content": [*[data] * len(m["images"]), {"type": "text", "text": m["text"]}]}  # noqa: E731
    said = {"role": "assistant", "content": "y" * (claude_gate.LEAST - 100)}
    system = "You review finished Instagram slides for an Indian markets page. Answer only with the JSON asked for."
    one = claude_gate.most_in({"model": "m", "system": system, "max_tokens": 9, "messages": [turn(ms[0])]})
    two = claude_gate.most_in({"model": "m", "system": system, "max_tokens": 9, "messages": [turn(ms[1]), said] if second else [turn(ms[0]), said, turn(ms[1])]})
    assert one + two + 2 * claude_gate.LEAST <= R.need(ms, root) <= one + two + 2 * claude_gate.LEAST + 6_000


def test_at_the_boundary(box):
    full, small = R.need(talk(), box(1)), R.need(R.lean(talk()), box(1))
    assert small < full - 2_000
    assert R.fit(talk(), box(full)) == talk()
    got = R.fit(talk(), box(full - 1))                          # one token short: what is optional goes, every question stays
    assert got == R.lean(talk()) and "element 7" not in got[1]["text"] and "Now judge." in got[1]["text"] and "Verdict." in got[1]["text"]
    assert R.fit(talk(), box(small)) == R.lean(talk())
    with pytest.raises(G.Stop, match="both halves"):
        R.fit(talk(), box(small - 1))


def test_what_is_used_and_what_has_no_answer_yet_counts_and_a_restart_forgets_nothing(box):
    full = R.need(talk(), box(1))
    root = box(full + 5_000)
    key = G.hold("claude", tokens=5_001, root=root)
    assert R.fit(talk(), root) == R.lean(talk())                # an open request counts in full, on a new machine too: the book is a file
    G.settle(key, tokens=5_000, root=root)
    assert R.fit(talk(), root) == talk()


@pytest.mark.parametrize("count", [None, True, False, "true"])
def test_no_count_is_asked_for_whatever_the_limits_say(box, count):
    with pytest.raises(G.Stop):
        R.fit(talk(), box(20_000, **({} if count is None else {"count": count})))


def test_production_has_no_limits_and_the_same_messages(tmp_path, monkeypatch):
    monkeypatch.delenv("RM_SPEND_GUARD", raising=False)
    monkeypatch.setattr(R, "need", lambda *a: pytest.fail("measured for nothing"))
    assert R.fit(talk(), tmp_path) == talk()


def test_the_review_sends_neither_half(box, monkeypatch):
    import cold_read
    import paid_calls
    monkeypatch.setattr(cold_read, "inline_messages", lambda *a: [{**m, "images": []} for m in talk()])
    monkeypatch.setattr(cold_read, "folder", lambda s: Path("."))
    monkeypatch.setattr(paid_calls, "ask", lambda d, k, m, msgs, send, pics: send())
    monkeypatch.setattr(R, "fit", lambda ms: (_ for _ in ()).throw(G.Stop("The last reading is not started")))
    monkeypatch.setitem(sys.modules, "studio_role", type("N", (), {"call_role_server": lambda *a: pytest.fail("sent")}))
    with pytest.raises(cold_read.ReviewFailed, match="not started"):
        cold_read.ask_inline("x", True)


def test_the_real_prompt_still_has_the_list_that_goes_first():
    import cold_read
    assert R.NAMES.search(cold_read.FRESH.format(recent="r", vocab="a; b", rest="c"))
