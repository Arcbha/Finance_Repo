"""E-105: the editor's 2026-12-16 critiques as fixtures. The faulted lines must fail; the rewrites must pass."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import editorial as E  # noqa: E402
import cold_read  # noqa: E402

RICO = ["Rico Auto Industries Ltd"]


def test_mood_headlines_fail_named_ones_pass():
    lines = ["Rico Auto Industries Ltd closed at ₹103.24", "US investors sold tech after inflation data"]
    bad = [(1, "Trade deal signed. The chip is cooling."), (3, "Freight burned the profit."),
           (5, "Overnight, the AI trade let go — again."), (2, "A loss on the books, a gain on the screen.")]
    good = [(1, "India–US tariff deal signed. US tech fell 1.3% overnight."), (3, "Rico Auto flew parts by air; the bill wiped out its profit"),
            (5, "US tech shares fell after inflation data revived rate fears"), (2, "Rico Auto lost ₹26.3 crore; its shares rose 4.75%")]
    assert len(E.headline_issues(bad, lines, RICO)) == 4
    assert E.headline_issues(good, lines, RICO) == []


def test_paid_this_and_opening_this_fail():
    assert E.referent_issues([(4, ["Freight ate the profit.", "Rico Auto Industries Ltd paid this in operating cost."])])
    assert E.referent_issues([(4, ["Rico Auto Industries Ltd paid this."])])
    assert E.referent_issues([(6, ["This is why the stock rose."])])
    assert E.referent_issues([(4, ["Rico Auto spent about ₹30 crore on air freight alone."])]) == []


def test_glued_definition_fails_plain_words_pass():
    bad = [(3, ["US investors sold tech after inflation data revived rate fears. The Fed is the US central bank; Wall Street fell."])]
    good = [(3, ["US investors sold tech after inflation data made a rate cut by the US central bank look further away."])]
    assert E.definition_issues(bad, ["Fed", "EBITDA"])
    assert E.definition_issues(good, ["Fed", "EBITDA"]) == []


def test_figure_repeated_across_slides_fails():
    post = [(2, ["Nifty 50 closed 25,900.60 on 15 Dec"]), (5, ["Coastal Corporation +11.21% to ₹35.80"]),
            (6, ["Coastal Corporation +11.21% on the deal"]), (7, ["Nifty last closed at 25,900.60"])]
    out = E.post_repeat_issues(post)
    assert any("11.21" in x for x in out) and any("25900.60" in x for x in out)
    assert E.post_repeat_issues([(2, ["Nifty 50 closed 25,900.60"]), (7, ["Watch US retail sales tonight"])]) == []


def test_cover_may_preview_a_figure():
    assert E.post_repeat_issues([(1, ["The Sensex fell 861"]), (2, ["Sensex fell 861 points"])], skip={1}) == []


def test_real_posts_of_the_day_fail_the_writing_rules():
    root = Path(__file__).resolve().parents[1] / "studio/carousels"
    for slug in ("premarket-2026-12-16", "midday-2026-12-16"):
        p = root / slug / "carousel.json"
        if p.is_file():
            assert E.writing_issues(json.loads(p.read_text())), slug


def test_fresh_read_verdict():
    d = Path(".")
    ok = {"what": "Rico Auto lost money last quarter but its shares rose", "why": "flying parts by air cost it about 46 crore rupees",
          "soWhat": "the loss may be one quarter if air freight stops", "confusions": [], "repeats": [], "score": 5}
    assert cold_read.verdict(d, ok) == []
    bad = dict(ok, confusions=[{"slide": 4, "line": "Rico paid this", "why": "paid what?"}], score=3)
    assert len(cold_read.verdict(d, bad)) == 2


def test_copy_lessons_reach_the_writer():
    import edition
    text = edition.lessons_text()
    assert "Heat leaves the chip" in text and "✓" in text
    assert edition.system_prompt().startswith(edition.SYSTEM)


def _serve(path, reply):
    import socket
    import threading
    srv = socket.socket(socket.AF_UNIX)
    srv.bind(str(path))
    srv.listen(1)

    def one():
        conn, _ = srv.accept()
        with conn, conn.makefile("rb") as f:
            req = json.loads(f.readline())
            assert req["role"] == "storyteller" and "INPUT" in req["brief"]
            conn.sendall(json.dumps(reply).encode() + b"\n")
        srv.close()
    threading.Thread(target=one, daemon=True).start()


def test_claude_writes_the_copy_and_flash_is_the_fallback(tmp_path, monkeypatch):
    import edition
    sock = tmp_path / "roles.sock"
    _serve(sock, {"model": "sonnet", "result": 'Done.\n{"2": {"heading": "Rico Auto lost money", "dek": "Air freight cost it."}}'})
    monkeypatch.setenv("RM_STUDIO_ROLE_SOCKET", str(sock))
    r = edition.words_from_claude('[{"2": {}}]')
    assert json.loads(r["content"][0]["text"])["2"]["heading"] == "Rico Auto lost money"
    sock2 = tmp_path / "roles2.sock"
    _serve(sock2, {"error": "Both Claude accounts are unavailable"})
    monkeypatch.setenv("RM_STUDIO_ROLE_SOCKET", str(sock2))
    assert edition.words_from_claude('[{"2": {}}]') is None
    monkeypatch.delenv("RM_STUDIO_ROLE_SOCKET")
    assert edition.words_from_claude("x") is None
