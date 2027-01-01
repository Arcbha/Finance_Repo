"""engine/spend_guard.py (E-669, E-671, E-672): in a guarded trial nothing paid leaves before its whole price is approved. Every provider here is a stand-in that counts"""
import importlib.util
import json
import os
import shutil
import subprocess
import threading
import time
from datetime import datetime, timezone
from io import BytesIO
from pathlib import Path
from urllib.error import HTTPError

import pytest
from PIL import Image

import build_now as _b
import cover_assess
import seedance
import seedream
import spend_guard as G

ROOT = Path(__file__).resolve().parents[1]
SLUG = "evening-2099-01-05-v3"
BOOKS = ("studio/carousel-usage.json", "studio/model-usage/2026-12.json")
LIM = {"slug": SLUG, "usd": .40, "night_usd": .60, "night_before": .194, "tokens": 170_000, "stop": "2099-01-05T08:00:00+05:30", "clips": True}
EARLY = datetime(2099, 1, 4, 20, 0, tzinfo=timezone.utc)                    # 01:30 IST


@pytest.fixture
def box(tmp_path, monkeypatch):
    monkeypatch.setattr(G, "ROOT", tmp_path)
    monkeypatch.setattr(G, "now", lambda: EARLY)
    monkeypatch.setenv("RM_SPEND_GUARD", "0")                                # put back whatever build.py sets
    (tmp_path / "studio").mkdir()

    def limit(**more):
        (tmp_path / G.FILE).write_text(json.dumps({**LIM, **more}))
    limit()
    G.start()
    G.limit = limit
    yield tmp_path
    del G.limit


def rows(root):
    return [json.loads(x) for x in (root / f"studio/jobs/{SLUG}.spend.jsonl").read_text().splitlines()]


# ---- the sums

def test_production_has_no_guard(tmp_path, monkeypatch):
    monkeypatch.setattr(G, "ROOT", tmp_path)
    monkeypatch.delenv("RM_SPEND_GUARD", raising=False)
    assert G.hold("seedream", 99) is None and G.stopped() == "" and not list(tmp_path.iterdir())
    G.settle(None, 1), G.receipts(1, 1)
    assert not subprocess.run(["git", "ls-files", G.FILE], cwd=ROOT, capture_output=True, text=True).stdout


def test_a_lost_or_broken_limits_file_is_a_refusal(box, monkeypatch):
    monkeypatch.setenv("RM_SPEND_GUARD", "1")
    for text in (None, "{", json.dumps({**LIM, "stop": "2099-01-05T08:00:00"}), json.dumps({k: v for k, v in LIM.items() if k != "night_before"}), json.dumps({**LIM, "usd": "0.4"})):
        (box / G.FILE).unlink(missing_ok=True)
        if text:
            (box / G.FILE).write_text(text)
        with pytest.raises(G.Stop):
            G.hold("seedream", .01)
    G.limit()
    G.hold("seedream", .01)


def test_the_lesser_of_the_trial_and_the_night_decides(box):
    G.hold("seedream", .39)
    with pytest.raises(G.Stop, match=r"\$0.0100 is left of this trial"):
        G.hold("seedream", .011)
    G.limit(night_before=.205)                                               # now the night has less left than the trial
    with pytest.raises(G.Stop, match=r"\$0.0050 is left of the night"):
        G.hold("seedream", .006)
    G.hold("seedream", .005)
    assert "of the night" in G.stopped()


def test_failed_unanswered_and_earlier_attempts_all_count(box):
    G.receipts(.10, 40_000)                                                  # what earlier machines' finished runs cost
    a, b = G.hold("seedream", .05), G.hold("deepseek", .01, 5_000)           # a has no known outcome
    G.settle(b, .002, 1_200)
    assert G.used(rows(box)) == {"usd": pytest.approx(.152), "tokens": 41_200}
    G.settle(a, 0)                                                           # the provider said no: nothing was made
    assert G.used(rows(box))["usd"] == pytest.approx(.102)
    G.receipts(.12, 41_000)                                                  # the run's receipts say more than the book did
    assert G.used(rows(box)) == {"usd": pytest.approx(.12), "tokens": 41_200}
    G.receipts(0, 0)                                                         # a lost receipt never gives money back
    assert G.used(rows(box))["usd"] == pytest.approx(.12)


def test_a_new_machine_goes_on_from_the_same_book(box, tmp_path_factory, monkeypatch):
    G.hold("seedream", .38)
    other = tmp_path_factory.mktemp("machine")
    shutil.copytree(box / "studio", other / "studio")
    monkeypatch.setattr(G, "ROOT", other)
    with pytest.raises(G.Stop):
        G.hold("seedream", .03)


def test_side_by_side_purchases_never_share_the_same_money(box):
    got = []

    def one():
        try:
            got.append(G.hold("seedream", .15))
        except G.Stop:
            got.append(None)
    ts = [threading.Thread(target=one) for _ in range(8)]
    [t.start() for t in ts], [t.join() for t in ts]
    assert sorted(x for x in got if x) == ["r1", "r2"]


def test_tokens_and_the_hour(box, monkeypatch):
    G.hold("sol", tokens=150_000)
    with pytest.raises(G.Stop, match="20,000 are left"):
        G.hold("claude", tokens=20_001)
    monkeypatch.setattr(G, "now", lambda: datetime(2099, 1, 5, 2, 20, tzinfo=timezone.utc))      # 07:50 IST
    with pytest.raises(G.Stop, match="08:00"):
        G.hold("sol", tokens=1, minutes=11)
    G.hold("seedream", .01, minutes=4)
    monkeypatch.setattr(G, "now", lambda: datetime(2099, 1, 5, 2, 30, 1, tzinfo=timezone.utc))
    with pytest.raises(G.Stop, match="08:00"):
        G.hold("seedream", 0, minutes=0)


# ---- where the money leaves

def slide():
    return {"name": "slide-3", "target": "slide", "slide_number": 3, "prompt": "A felt lorry with an empty bed."}


def picture():
    b = BytesIO()
    Image.new("RGB", (1536, 1920), "teal").save(b, "PNG")
    return b.getvalue()


FAIL = []


@pytest.fixture
def shop(box, monkeypatch):
    import base64
    (box / "work").mkdir()
    (box / "studio/carousels" / SLUG).mkdir(parents=True)
    sent = []

    def answer(request, **_):
        sent.append(json.loads(request.data))
        if FAIL:
            raise FAIL.pop(0)
        return BytesIO(json.dumps({"data": [{"b64_json": base64.b64encode(picture()).decode()}], "usage": {}}).encode())
    FAIL.clear()
    monkeypatch.setattr(seedream, "urlopen", answer)
    return box, sent


def buy(root, **more):
    return seedream.generate(root, root / "work", "k", SLUG, {**slide(), **more}, post_kind="evening")


def test_a_picture_that_crosses_the_balance_is_never_asked_for(shop):
    root, sent = shop
    G.receipts(.399, 0)
    with pytest.raises(seedream.ImageError, match="Not sent"):
        buy(root)
    assert sent == [] and rows(root)[-1]["do"] == "refuse"
    assert not list((root / "studio/carousels" / SLUG).rglob("*sent.json"))                     # and nothing claims that it left


def test_a_picture_within_the_balance_is_bought_once_and_booked(shop):
    root, sent = shop
    buy(root)
    n = len(sent)
    assert n == 1 and 0 < G.used(rows(root))["usd"] < .05
    G.receipts(.4, 0)
    assert buy(root)["reused"] and len(sent) == n                                               # found on disk: no purchase, no question


def test_a_refused_picture_is_free_and_an_unanswered_one_is_not(shop):
    root, sent = shop
    shop_fail(400)
    with pytest.raises(seedream.ImageError):
        buy(root)
    assert G.used(rows(root))["usd"] == 0
    shop_fail(504)
    with pytest.raises(seedream.OutcomeUnknown):
        buy(root, name="slide-3b")
    assert G.used(rows(root))["usd"] > 0 and len(sent) == 2


def shop_fail(code):
    FAIL.append(HTTPError("u", code, "no", {}, BytesIO(b"{}")))


@pytest.fixture
def film(box, monkeypatch):
    d = box / "studio/posters" / f"{SLUG}-cover"
    d.mkdir(parents=True)
    (box / "work").mkdir()
    Image.new("RGB", (432, 540), "teal").save(d / "loop-plate.png")
    Image.new("RGB", (432, 540), "navy").save(d / "poster.png")
    asked = []
    monkeypatch.setattr(seedance, "urlopen", lambda r, **_: asked.append(r.full_url) or pytest.fail("asked"))
    on = {cover_assess.OBSERVE: True, cover_assess.ENFORCE: False}
    monkeypatch.setattr(cover_assess, "on", lambda slug, name=cover_assess.OBSERVE: on[name])
    rec = box / "assessment.json"
    monkeypatch.setattr(cover_assess, "file", lambda slug: rec)
    spec = {"poster": f"{SLUG}-cover", "name": "loop", "plate": f"studio/posters/{SLUG}-cover/loop-plate.png", "action": "The arm of the signal keeps rising and falling."}
    return box, d, asked, lambda: seedance.generate(box, box / "work", "k", SLUG, spec, sleep=lambda s: None)


def test_no_clip_is_asked_for_without_this_stills_own_approval(film):
    """only switch 39 is on: safety does not wait for the scores (E-670)"""
    root, d, asked, make = film
    still, why = d / "poster.png", "the arm keeps waving to an empty track"
    with pytest.raises(seedance.ImageError, match="not been reviewed"):
        make()                                                                                  # missing
    for verdict, adds, safe in (("fail", why, True), ("pass", why, False), ("pass", why, None), ("pass", "nice", True)):
        cover_assess.review_still(SLUG, still, verdict, adds, safe)
        with pytest.raises(seedance.ImageError, match="still cover is kept"):
            make()                                                                              # refused, unsafe, unknown, no reason to move
    cover_assess.review_still(SLUG, still, "pass", why, True)
    Image.new("RGB", (432, 540), "red").save(still)
    with pytest.raises(seedance.ImageError, match="not been reviewed"):
        make()                                                                                  # stale: another still
    still.unlink()
    with pytest.raises(seedance.ImageError, match="no finished still"):
        make()
    assert asked == [] and not list(d.rglob("*sent.json"))


def test_an_approved_still_goes_no_further_when_clips_are_off_or_too_dear(film):
    root, d, asked, make = film
    cover_assess.review_still(SLUG, d / "poster.png", "pass", "the arm keeps waving to an empty track", True)
    for more, told in (({"clips": False}, "off for this trial"), ({"usd": .001}, "is left")):
        G.limit(**more)
        with pytest.raises(seedance.ImageError, match=told) as e:
            make()
        assert cover_assess.KEPT in str(e.value)
    assert asked == [] and not list(d.rglob("*sent.json"))


def test_the_posters_two_callers_stop_before_the_role_server(film, monkeypatch):
    import poster
    root, d, asked, _ = film
    monkeypatch.setenv("RM_STUDIO_ROLE_SOCKET", "nowhere")
    import studio_role
    monkeypatch.setattr(studio_role, "call_role_server", lambda *a: pytest.fail("asked"))
    monkeypatch.setattr(poster, "short_clip", lambda s: False)
    for name, model in (("loop", None), ("bake-pro", "x")):
        with pytest.raises(poster.SpecError, match="not been reviewed"):
            poster.seedance_clip(d, d.name, {"action": "x"}, "p.png", model=model, name=name)


def test_the_relay_sends_nothing_past_the_balance(box, monkeypatch):
    import http.client
    from http.server import ThreadingHTTPServer
    monkeypatch.setenv("DEEPSEEK_API_KEY", "k")
    monkeypatch.setenv("SLUG", "")
    spec = importlib.util.spec_from_file_location("relay_under_test", ROOT / "engine/deepseek_proxy.py")
    P = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(P)
    P.OUT = box / "usage.json"
    sent = []

    class Up:
        status = 200

        def __init__(self, *a, **k): pass
        def request(self, *a, **k): sent.append(k["body"])
        def getresponse(self): return self
        def getheader(self, n): return "application/json"
        def getheaders(self): return [("content-type", "application/json")]
        def read(self): return json.dumps({"type": "message", "usage": {"input_tokens": 1000, "output_tokens": 200}}).encode()
        def close(self): pass
    monkeypatch.setattr(P, "HTTPSConnection", Up)
    server = ThreadingHTTPServer(("127.0.0.1", 0), P.Relay)
    threading.Thread(target=server.serve_forever, daemon=True).start()

    def ask():
        c = http.client.HTTPConnection(*server.server_address, timeout=10)
        c.request("POST", "/v1/messages", json.dumps({"max_tokens": 4000, "messages": []}))
        r = c.getresponse()
        return r.status, json.loads(r.read())
    try:
        assert ask()[0] == 200 and len(sent) == 1
        for _ in range(100):                                                                    # the answer goes out first, then the book is settled
            if rows(box)[-1]["do"] == "settle":
                break
            time.sleep(.05)
        u = G.used(rows(box))
        assert u["tokens"] == 1200 and 0 < u["usd"] < .001
        G.receipts(.4, 0)
        code, said = ask()
        assert code == 402 and said["error"]["type"] == "budget_exhausted" and "Not sent" in said["error"]["message"] and len(sent) == 1
        G.limit(usd=.6, tokens=1300)                                                            # money, but no tokens
        assert ask()[0] == 402 and len(sent) == 1
    finally:
        server.shutdown()


@pytest.fixture
def machine(box):
    """the two launchers as they are, with a stand-in for the program each starts and for the parts that read a login"""
    e = box / "engine"
    e.mkdir()
    for n in ("claude_run.sh", "codex_run.sh", "codex_studio_run.sh", "spend_guard.py", "claude_gate.py", "claude_cost.py"):
        shutil.copy2(ROOT / "engine" / n, e / n)
    (e / "accounts.py").write_text("import sys\nif sys.argv[1] == 'order': print(*sys.argv[2:])\nsys.exit(1 if sys.argv[1].startswith('is_') else 0)\n")
    for n in ("claude_usage.py", "provider_usage.py", "codex_lean.py"):
        (e / n).write_text("print('-c')\n" if n == "codex_lean.py" else "")
    (e / "codex_auth.sh").write_text("codex_auth_keep(){ :; }\ncodex_auth_write(){ :; }\n")
    (box / "studio/model-routing.json").write_text('{"coordinator": "sol"}')
    (box / "bin").mkdir()
    (box / "tmp").mkdir()
    for n, out in (("claude", '{"type":"result","result":"done","usage":{"input_tokens":900,"output_tokens":100}}'),
                   ("codex", '{"type":"turn.completed","usage":{"input_tokens":700,"output_tokens":50}}')):
        p = box / "bin" / n
        p.write_text(f"#!/bin/bash\necho x >> {box}/asked-{n}\nfor a in \"$@\"; do [ \"$last\" = --output-last-message ] && echo done > \"$a\"; last=\"$a\"; done\necho '{out}'\nexit ${{FAKE_RC:-0}}\n")
        p.chmod(0o755)
    (box / "p.md").write_text("hello")

    def run(name, *args, **env):
        r = subprocess.run(["bash", f"engine/{name}", "p.md", str(box / "log.txt"), *args], cwd=box, capture_output=True, text=True, timeout=60,
                           env={"PATH": f"{box}/bin:{os.environ['PATH']}", "HOME": str(box), "CLAUDE_RUN_TMP": str(box / "tmp"), "RUNNER_TEMP": str(box / "tmp"),
                                "CLAUDE_TOKEN_A": "x", "CODEX_AUTH_JSON": "{}", "CLAUDE_MODEL": "opus", "CLAUDE_RUN_NOWAIT": "1", **env})
        return r.returncode, (box / "log.txt").read_text() if (box / "log.txt").exists() else r.stdout + r.stderr
    run.asked = lambda n: (box / f"asked-{n}").read_text().count("x") if (box / f"asked-{n}").exists() else 0
    return box, run


def test_no_call_starts_past_the_tokens_and_codex_is_never_asked(machine):
    root, run = machine
    assert run("claude_run.sh")[0] == 0 and run.asked("claude") == 1
    G.receipts(0, 170_000)
    code, log = run("claude_run.sh")
    assert code == 1 and "Not started" in log and run.asked("claude") == 1
    for more in ({}, {"CODEX_RUN_BARE": "1"}, {"CODEX_RUN_BARE": "1", "CODEX_RUN_LEAN": "1"}):
        code, log = run("codex_run.sh", **more)
        assert code == 1 and "Not sent" in log and run.asked("codex") == 0


def test_no_call_starts_after_the_hour_or_without_its_limits(machine):
    root, run = machine
    G.limit(stop="2020-01-01T08:00:00+05:30")
    for name in ("claude_run.sh", "codex_run.sh"):
        assert run(name)[0] == 1
    (root / G.FILE).unlink()
    for name in ("claude_run.sh", "codex_run.sh"):
        assert run(name, RM_SPEND_GUARD="1")[0] == 1
    assert run.asked("claude") == run.asked("codex") == 0
    assert run("claude_run.sh")[0] == 0 and run.asked("claude") == 1                            # production: no file, no question


def test_the_old_open_ended_coordinator_never_starts(machine):
    root, run = machine
    code, said = run("codex_studio_run.sh")
    assert code == 1 and run.asked("codex") == 0


def test_the_role_servers_sol_call_is_approved_too(box, monkeypatch, tmp_path):
    import studio_role
    monkeypatch.setattr(studio_role, "codex_login", lambda env: {"tokens": {}})
    monkeypatch.setattr(studio_role.subprocess, "run", lambda *a, **k: pytest.fail("asked"))
    s = studio_role.RoleServer.__new__(studio_role.RoleServer)
    s.env, s.directory = {}, tmp_path
    assert "Not sent" in s.run_coordinator_call(json.dumps({"provider": "sol", "prompt": "x"}))["error"]
    with pytest.raises(studio_role.RoleFailure, match="Not sent"):
        studio_role.run_astra(tmp_path, SLUG, {"name": "colorist", "instructions": ""}, "astra", "x", {})


# ---- the trial's own loop

@pytest.fixture
def trial(box, monkeypatch):
    spec = importlib.util.spec_from_file_location("trial_build_g", ROOT / "studio/benchmarks/creative-trial/build.py")
    b = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(b)
    monkeypatch.setattr(b, "SLUG", SLUG)
    monkeypatch.setenv("RUNNER_TEMP", str(box))
    for k in ("CLAUDE_TOKEN_A", "CODEX_AUTH_JSON", "DEEPSEEK_API_KEY", "SEEDANCE_API_KEYS"):
        monkeypatch.setenv(k, "x")
    (box / "login.txt").write_text("renewed login: ok\n")
    monkeypatch.setattr(b.subprocess, "run", lambda *a, **k: pytest.fail("a run started"))
    monkeypatch.setattr(_b, "slot_near", lambda t: None)
    return b


def test_the_trials_limits_are_the_ones_archit_gave(trial):
    assert trial.LIMITS == {"usd": .40, "night_usd": .40, "night_before": 0, "tokens": 170_000, "stop": "2027-01-01T18:00:00+05:30", "clips": False}


def test_a_restart_begins_from_every_earlier_attempt(trial, box, monkeypatch):
    monkeypatch.setattr(trial, "spent", lambda: {"tokens": 90_000, "usd": .4, "attempts": 3})
    assert "of this trial" in trial.no_more() and os.environ["RM_SPEND_GUARD"] == "1"
    monkeypatch.setattr(trial, "spent", lambda: {"tokens": 170_000, "usd": .1, "attempts": 3})
    G.limit(usd=.6)
    assert "tokens" in trial.no_more()
    (box / G.FILE).unlink()
    assert "can't be read" in trial.no_more()


def test_no_run_starts_without_every_login(trial, box, monkeypatch):
    for k in ("CLAUDE_TOKEN_A", "CODEX_AUTH_JSON", "DEEPSEEK_API_KEY", "SEEDANCE_API_KEYS"):
        with monkeypatch.context() as m:
            m.delenv(k)
            [m.delenv(x, raising=False) for x in ("CLAUDE_TOKEN_B", "OAUTH_SECRET", "KEY_SECRET")]
            with pytest.raises(SystemExit, match="NOT STARTED"):
                trial.loop()
    for said in ("renewed login: refused", ""):
        (box / "login.txt").write_text(said)
        with pytest.raises(SystemExit, match="NOT STARTED"):
            trial.loop()


# ---- the book itself (E-671): once begun, never begun again

def bookfile(root):
    return root / f"studio/jobs/{SLUG}.spend.jsonl"


def lose(root, how, old=None):
    f = bookfile(root)
    lines = f.read_text().splitlines(True)
    if how == "deleted":
        f.unlink()
    elif how == "head deleted":
        (root / G.HEAD).unlink()
    else:
        f.write_text({"empty": "", "cut to its first line": lines[0], "last row gone": "".join(lines[:-1]), "half a row": "".join(lines)[:-20], "no line end": "".join(lines)[:-1],
                      "a row taken out": "".join(lines[:1] + lines[2:]), "older copy": old, "changed": "".join(lines).replace('"usd": 0.05', '"usd": 0.01')}[how])


LOST = ("deleted", "head deleted", "empty", "cut to its first line", "last row gone", "half a row", "no line end", "a row taken out", "older copy", "changed")


@pytest.mark.parametrize("how", LOST)
def test_no_picture_is_asked_for_when_the_book_is_not_whole(shop, how):
    root, sent = shop
    G.settle(G.hold("seedream", .05), .02)
    old = bookfile(root).read_text()
    G.hold("seedream", .05), G.hold("seedream", .01)                                            # two purchases nobody answered: no receipt will ever show them
    lose(root, how, old)
    left = bookfile(root).read_text() if bookfile(root).exists() else None
    with pytest.raises(seedream.ImageError, match="spending book"):
        buy(root)
    with pytest.raises(G.Stop, match="spending book"):
        G.receipts(.02, 0)                                                                      # receipts can't make a new one either
    with pytest.raises(G.Stop):
        G.start()
    assert sent == [] and (bookfile(root).read_text() if bookfile(root).exists() else None) == left


@pytest.mark.parametrize("how", LOST)
def test_no_model_is_asked_when_the_book_is_not_whole(machine, how):
    root, run = machine
    G.settle(G.hold("seedream", .05), .02)
    old = bookfile(root).read_text()
    G.hold("claude", .05, 9_000), G.hold("claude", 0, 9_000)
    lose(root, how, old)
    code, log = run("claude_run.sh")
    assert code == 1 and "spending book" in log and run.asked("claude") == 0


def test_a_machine_that_died_between_the_row_and_its_head_still_counts_the_row(box):
    G.hold("seedream", .05)
    head = (box / G.HEAD).read_text()
    G.hold("seedream", .06)
    (box / G.HEAD).write_text(head)
    G.hold("seedream", .07)
    assert G.used(rows(box))["usd"] == pytest.approx(.18)


@pytest.fixture
def kept(trial, box, tmp_path_factory, monkeypatch):
    """a record of a machine whose last purchase was never answered, and that machine's last printed line"""
    rec, here, root = tmp_path_factory.mktemp("rec"), tmp_path_factory.mktemp("here"), tmp_path_factory.mktemp("next")
    G.settle(G.hold("seedream", .05), .02)
    old = bookfile(box).read_text()
    G.hold("seedream", .3)
    shutil.copytree(box / "studio", rec / "repo/studio")
    for base in (rec / "repo", root):
        for n in BOOKS:
            (base / n).parent.mkdir(parents=True, exist_ok=True)
            (base / n).write_text('{"runs": {}}')
    (root / "bookmarks").mkdir()
    monkeypatch.setattr(trial, "HERE", here)
    monkeypatch.setattr(trial, "ROOT", root)
    monkeypatch.setattr(trial, "setup", lambda head=None: ((root / G.FILE).write_text(json.dumps(LIM)), G.carry_on(head) if head else G.start()))
    monkeypatch.setattr(trial, "spent", lambda: {"tokens": 0, "usd": .02, "attempts": 1})
    monkeypatch.setattr(G, "ROOT", root)
    head = json.loads((rec / "repo" / G.HEAD).read_text())
    return trial, rec, here, root, old, head


def test_the_book_travels_with_the_post_and_an_unanswered_purchase_with_it(kept):
    trial, rec, here, root, old, head = kept
    trial.park(rec, str(head["n"]), head["h"])
    trial.resume()
    G.receipts(.02, 0)
    assert G.used(rows(root))["usd"] == pytest.approx(.32)
    with pytest.raises(G.Stop, match="of this trial"):
        G.hold("seedream", .09)


@pytest.mark.parametrize("how", [x for x in LOST if x != "head deleted"])
def test_an_older_or_broken_book_is_neither_parked_nor_resumed(kept, how):
    trial, rec, here, root, old, head = kept
    good = bookfile(rec / "repo").read_text()
    lose(rec / "repo", how, old)
    with pytest.raises(SystemExit, match="NOT PARKED"):
        trial.park(rec, str(head["n"]), head["h"])
    bookfile(rec / "repo").write_text(good)
    trial.park(rec, str(head["n"]), head["h"])
    lose(here / "parked", how, old)                                                             # changed after it was parked
    with pytest.raises(G.Stop, match="spending book"):
        trial.resume()
    with pytest.raises(G.Stop):
        G.hold("seedream", .01)


def test_a_started_post_never_gets_a_new_book(trial, box, tmp_path, monkeypatch):
    monkeypatch.setattr(trial, "ROOT", box)
    monkeypatch.setattr(trial, "HERE", tmp_path / "trial-folder")
    for n in BOOKS:
        (box / n).parent.mkdir(parents=True, exist_ok=True)
        (box / n).write_text('{"runs": {}}')
    assert trial.fresh()
    (box / BOOKS[0]).write_text(json.dumps({"runs": {f"1-{SLUG}": {}}}))
    assert not trial.fresh()
    (box / BOOKS[0]).write_text('{"runs": {}}')
    (tmp_path / "trial-folder/parked").mkdir(parents=True)
    assert not trial.fresh()


def test_the_runs_last_words_are_the_end_of_the_book(trial, box, monkeypatch, capsys):
    monkeypatch.setattr(trial, "runs_of", lambda *a: G.hold("seedream", .05))
    trial.loop()
    head = json.loads((box / G.HEAD).read_text())
    assert f"SPENDING BOOK {head['n']} {head['h']} " in capsys.readouterr().out and head["n"] == 1


# ---- every request of a Claude run (E-672)

@pytest.fixture
def provider(box, monkeypatch):
    """a stand-in for Anthropic behind the real relay. Each answer: (reason it stopped, input tokens, output tokens or None = as long as allowed)"""
    from http.client import HTTPConnection
    from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

    import claude_gate as C
    got, plan = [], []

    class Up(BaseHTTPRequestHandler):
        def log_message(self, *a): pass

        def do_POST(self):
            raw = self.rfile.read(int(self.headers["content-length"]))
            body = json.loads(raw)
            got.append({**body, "login": self.headers.get("authorization")})
            stop, inn, out = plan.pop(0) if plan else ("end_turn", 100, 5)
            if isinstance(stop, int):
                self.send_response(stop)
                self.end_headers()
                self.wfile.write(b'{"type":"error","error":{"type":"overloaded_error","message":"busy"}}')
                return
            ev = [("message_start", {"message": {"id": f"m{len(got)}", "type": "message", "role": "assistant", "model": body["model"], "content": [], "stop_reason": None,
                                                 "stop_sequence": None, "usage": {"input_tokens": inn, "output_tokens": 1}}}),
                  ("content_block_start", {"index": 0, "content_block": {"type": "text", "text": ""}}),
                  ("content_block_delta", {"index": 0, "delta": {"type": "text_delta", "text": '{"ok":1}'}}), ("content_block_stop", {"index": 0})]
            if stop != "cut":
                ev += [("message_delta", {"delta": {"stop_reason": stop, "stop_sequence": None}, "usage": {"output_tokens": out or body["max_tokens"]}}), ("message_stop", {})]
            self.send_response(200)
            self.send_header("content-type", "text/event-stream")
            self.end_headers()
            for n, d in ev:
                self.wfile.write(f"event: {n}\ndata: {json.dumps({'type': n, **d})}\n\n".encode())
    up = ThreadingHTTPServer(("127.0.0.1", 0), Up)
    gate = ThreadingHTTPServer(("127.0.0.1", 0), C.Gate)
    monkeypatch.setattr(C, "upstream", lambda: HTTPConnection(*up.server_address, timeout=20))
    for s in (up, gate):
        threading.Thread(target=s.serve_forever, daemon=True).start()

    def ask(chars=1000, most=32_000, path="/v1/messages", **more):
        c = HTTPConnection(*gate.server_address, timeout=20)
        c.request("POST", path, json.dumps({"model": "claude-opus-5-6", "max_tokens": most, "stream": True, "messages": [{"role": "user", "content": "x" * chars}], **more}),
                  {"authorization": "Bearer not-a-login"})
        r = c.getresponse()
        try:
            return r.status, r.read().decode()
        except Exception:  # noqa: BLE001: an answer that broke off
            return r.status, "broke off"
    yield type("P", (), {"got": got, "plan": plan, "ask": staticmethod(ask), "port": gate.server_port, "gate": gate})
    up.shutdown(), gate.shutdown()


def test_at_139000_used_an_oversized_answer_can_not_break_the_170000(box, provider):
    """Codex's case: 30,000 set aside, 32,000 used. Now the answer itself is limited to what is left, and the next request is not sent"""
    G.receipts(0, 139_000)
    provider.plan[:] = [("max_tokens", 2_900, None)] * 4
    code, _ = provider.ask(20_000)
    assert code == 200 and len(provider.got) == 1
    assert provider.got[0]["max_tokens"] < 170_000 - 139_000 - 20_000 and G.used(rows(box))["tokens"] <= 170_000
    for _ in range(4):                                                                          # it goes on where it was cut off, or simply tries again
        provider.ask(29_000)
    assert len(provider.got) == 1 and G.used(rows(box))["tokens"] <= 170_000


def allow(box, **more):
    f = box / G.FILE
    f.write_text(json.dumps({**json.loads(f.read_text()), **more}))


def test_another_try_leaves_room_for_the_last_reading(box, provider, monkeypatch):
    """the first approved post: 139,787 used, a writer's try took the next 3,235 and the reading found too little. Now only the reader may use what is kept for it (E-720)"""
    allow(box, reading=26_000)
    G.receipts(0, 139_787)
    monkeypatch.setenv("RM_ASKED_BY", "editorial-coordinator")
    code, said = provider.ask(9_000)
    assert code == 400 and "kept for the last reading" in said and provider.got == []
    monkeypatch.setenv("RM_ASKED_BY", "cold-reader")
    assert provider.ask(9_000)[0] == 200 and len(provider.got) == 1
    assert provider.got[0]["max_tokens"] > 6_000


def test_earlier_in_the_post_a_try_still_goes_out_with_a_shorter_answer(box, provider, monkeypatch):
    allow(box, reading=26_000)
    G.receipts(0, 114_664)
    monkeypatch.setenv("RM_ASKED_BY", "editorial-coordinator")
    assert provider.ask(9_000)[0] == 200 and provider.got[0]["max_tokens"] <= 170_000 - 114_664 - 26_000 - 9_000


@pytest.mark.parametrize("says,sent", ((9_000, True), (26_000, False), (None, False), ("9000", False), (0, False)))
def test_the_provider_counts_what_bytes_would_refuse(box, provider, monkeypatch, says, sent):
    """the refused reading: 27,186 bytes and 26,978 tokens left. A wrong, missing or too high count refuses as before"""
    import claude_gate as C
    allow(box, count=True)
    G.receipts(0, 143_022)
    asked = []

    class Count:
        status = 200

        def request(self, how, path, body, headers): asked.append((path, json.loads(body)))
        def getresponse(self): return self
        def read(self): return json.dumps({"input_tokens": says}).encode()
        def close(self): pass
    real = C.upstream
    turns = iter([Count, real, real])
    monkeypatch.setattr(C, "upstream", lambda: next(turns)())
    code, _ = provider.ask(24_800)
    assert asked[0][0] == "/v1/messages/count_tokens" and "max_tokens" not in asked[0][1] and "stream" not in asked[0][1]
    assert (code == 200) == sent and len(provider.got) == sent
    if sent:
        assert 6_000 <= provider.got[0]["max_tokens"] <= 26_978 - 9_450 - G.EXTRA
    assert G.used(rows(box))["tokens"] <= 170_000


def test_nothing_is_counted_unless_the_limits_say_so(box, provider):
    G.receipts(0, 143_022)
    assert provider.ask(24_800)[0] == 400 and provider.got == []


def test_a_request_too_large_for_what_is_left_is_never_sent(box, provider):
    G.receipts(0, 139_000)
    code, said = provider.ask(30_000)
    assert code == 400 and "Not sent" in said and provider.got == [] and rows(box)[-1]["do"] == "refuse"


def test_side_by_side_requests_and_repeats_stay_under_the_limit(box, provider):
    provider.plan[:] = [("end_turn", 1_000, None)] * 40
    ts = [threading.Thread(target=lambda: [provider.ask(1_000) for _ in range(3)]) for _ in range(6)]
    [x.start() for x in ts], [x.join() for x in ts]
    spent = sum(1_000 + g["max_tokens"] for g in provider.got)
    assert spent <= G.used(rows(box))["tokens"] <= 170_000 and len(provider.got) >= 4


def test_what_an_answer_cost_and_what_a_broken_one_may_have(box, provider):
    provider.plan[:] = [("end_turn", 700, 50), (529, 0, 0), ("cut", 700, 0), (500, 0, 0)]
    provider.ask()
    assert G.used(rows(box))["tokens"] == 750 and provider.got[0]["login"] == "Bearer not-a-login"
    assert "not-a-login" not in bookfile(box).read_text()
    provider.ask()
    assert G.used(rows(box))["tokens"] == 750                                                   # full: refused before it began
    provider.ask(), provider.ask()
    assert G.used(rows(box))["tokens"] > 750 + 2 * 32_000                                       # broke off, or a fault nobody can explain: full price


def test_what_can_not_be_measured_or_is_not_a_message_is_not_sent(box, provider):
    doc = [{"role": "user", "content": [{"type": "document", "source": {"type": "url", "url": "x"}}]}]
    assert provider.ask(messages=doc)[0] == 400 and provider.ask(tools=[{"type": "web_search_20250305", "name": "web_search"}])[0] == 400
    assert provider.ask(path="/v1/complete")[0] == 404 and provider.got == []


def test_pictures_count_by_size(box):
    import base64

    import claude_gate as C
    src = {"type": "base64", "media_type": "image/png", "data": base64.b64encode(picture()).decode()}
    body = {"messages": [{"role": "user", "content": [{"type": "image", "source": src}]}]}
    assert 55 * 69 < C.most_in(body) - G.EXTRA < 55 * 69 + 200                                 # 1536 x 1920
    src["data"] = "bm90IGEgcGljdHVyZQ=="
    assert C.most_in(body) - G.EXTRA > 4_784


@pytest.mark.skipif(not shutil.which("claude"), reason="Claude Code is not on this machine")
@pytest.mark.parametrize("used", (0, 139_000))
def test_the_real_claude_code_asks_again_and_stays_inside(box, provider, tmp_path, used):
    """the program itself: an answer cut at its length makes it ask up to three times more, a refusal makes it stop"""
    G.receipts(0, used)
    provider.plan[:] = [("max_tokens", 2_000, None)] * 12
    subprocess.run(["claude", "-p", "Say ok.", "--model", "opus", "--tools", "", "--output-format", "json", "--setting-sources", "", "--system-prompt", "You answer in JSON."],
                   cwd=tmp_path, capture_output=True, timeout=110, stdin=subprocess.DEVNULL,
                   env={"PATH": os.environ["PATH"], "HOME": str(tmp_path), "ANTHROPIC_BASE_URL": f"http://127.0.0.1:{provider.port}", "CLAUDE_CODE_OAUTH_TOKEN": "sk-ant-oat-stand-in",
                        "NO_PROXY": "127.0.0.1", "CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC": "1"})
    print(len(provider.got), [g["max_tokens"] for g in provider.got])
    assert provider.got and all(g["max_tokens"] <= 32_000 for g in provider.got)
    assert used + sum(2_000 + g["max_tokens"] for g in provider.got) <= G.used(rows(box))["tokens"] <= 170_000


def test_the_launcher_sends_every_request_through_the_relay_and_waits_for_nothing_longer_than_the_night(machine):
    root, run = machine
    (root / "bin/claude").write_text(f"#!/bin/bash\necho x >> {root}/asked-claude\necho \"$ANTHROPIC_BASE_URL\" > {root}/where\ncurl -s -o {root}/said \"$ANTHROPIC_BASE_URL/v1/models\"\n"
                                     "echo '{\"type\":\"result\",\"result\":\"done\",\"usage\":{}}'\n")
    (root / "bin/timeout").write_text(f"#!/bin/bash\necho \"$2\" > {root}/longest\nshift 2; exec \"$@\"\n")
    (root / "bin/timeout").chmod(0o755)
    assert run("claude_run.sh")[0] == 0
    assert (root / "where").read_text().startswith("http://127.0.0.1:") and "only messages" in (root / "said").read_text()
    assert 850 < int((root / "longest").read_text()) <= 900 == G.RUN * 60
    soon = datetime.now(timezone.utc).timestamp() + 16 * 60                                     # the run could still be going when the night ends
    G.limit(stop=datetime.fromtimestamp(soon, timezone.utc).isoformat())
    assert run("claude_run.sh")[0] == 1 and run.asked("claude") == 1


def test_the_plan_goes_to_sonnet_and_sol_is_not_asked(box, monkeypatch):
    import editorial_coordinator as E
    asked = []
    monkeypatch.setattr(E, "call", lambda text, provider, cfg, rows: asked.append(provider) or (_ for _ in ()).throw(RuntimeError("stop here")))
    monkeypatch.setattr(E, "prompt_for", lambda *a: "plan")
    monkeypatch.setattr(E, "config", lambda: {"order": ["sol", "claude-sonnet"], "max_calls": 2, "claude_model": "sonnet"})
    monkeypatch.setattr(E, "slide_count", lambda *a: 8)
    with pytest.raises(RuntimeError):
        E.plan_post(SLUG, write=False, context="test")
    assert asked == ["claude-sonnet"]


SLOT = _b.slot_near          # the real one: the fixture `trial` keeps it out of the other tests, which would fail at 06:45


# ---- a slot kept for a scheduled post (Codex, revision 9): the build machine asks for itself, whoever started it
def at(clock, day="2027-01-05"):
    import build_now
    return build_now.datetime.fromisoformat(f"{day}T{clock}:00+05:30")


def clock(trial, monkeypatch, *times):
    """the machine's own clock; the schedule, its times and its switches are the real ones"""
    import build_now
    real, left = SLOT, list(times)
    monkeypatch.setattr(build_now, "slot_near", lambda t: real(left.pop(0) if len(left) > 1 else left[0]))


@pytest.fixture
def silent(trial, monkeypatch):
    """every way out of the machine is counted: a program, a request, a row in the spending book"""
    import urllib.request
    out = []
    monkeypatch.setattr(trial.subprocess, "run", lambda *a, **k: out.append(a) or type("R", (), {"stdout": "", "returncode": 0})())
    monkeypatch.setattr(urllib.request, "urlopen", lambda *a, **k: out.append(a))
    for name in ("start", "carry_on", "hold"):
        monkeypatch.setattr(G, name, lambda *a, **k: out.append(name))
    monkeypatch.setattr(trial, "signed_in", lambda: True)
    return out


@pytest.mark.parametrize("when", ["06:41", "06:59", "07:00", "07:09"])
@pytest.mark.parametrize("how", ["setup", "resume", "loop"])
def test_a_direct_start_in_a_reserved_slot_ends_before_any_request(trial, silent, monkeypatch, how, when):
    clock(trial, monkeypatch, at(when))
    before = trial.ROUTING.read_bytes(), sorted(trial.QUEUE.glob("*"))
    with pytest.raises(SystemExit, match="NOT STARTED: held back for .*premarket"):
        getattr(trial, how)()
    assert silent == [] and before == (trial.ROUTING.read_bytes(), sorted(trial.QUEUE.glob("*")))
    clock(trial, monkeypatch, at("06:30"))
    trial.slot_free()                                                              # half an hour before, and again after it, a start is free
    clock(trial, monkeypatch, at("07:15"))
    trial.slot_free()


def test_a_wait_that_ends_inside_a_slot_starts_no_second_run(trial, silent, tmp_path, monkeypatch):
    monkeypatch.setattr(trial, "QUEUE", tmp_path)
    monkeypatch.setattr(trial, "LIMITS", {**trial.LIMITS, "stop": "2099-01-01T00:00:00+05:30"})
    (tmp_path / f"{trial.REQUEST}.json").write_text(json.dumps({"status": "pending", "note": ""}))
    clock(trial, monkeypatch, at("06:30"), at("06:50"))                            # free at the start, taken before the run
    with pytest.raises(SystemExit, match="held back"):
        trial.runs_of(1, 1)
    assert not any("studio_run.sh" in str(x) for x in silent) and "hold" not in silent


def test_the_workflow_reaches_no_provider_before_the_slot_is_asked():
    steps = (Path(__file__).resolve().parents[1] / "studio/benchmarks/creative-trial/start-workflow.yml").read_text().split("- name:")
    first = next(i for i, s in enumerate(steps) if "build.py" in s)
    assert "build.py setup" in steps[first] and "continue-on-error" not in steps[first]
    assert not any(k in s for s in steps[:first] for k in ("DEEPSEEK_API_KEY", "SEEDANCE_API_KEYS", "CLAUDE_TOKEN", "OAUTH_SECRET"))


def test_a_post_that_goes_on_in_a_new_year_keeps_what_it_cost(kept):
    """E-706: only December's receipt book was parked, so a trial of 1 January would have lost its receipts on the second machine"""
    trial, rec, here, root, old, head = kept
    (rec / "repo/studio/model-usage/2027-01.json").write_text(json.dumps({"version": 1, "runs": {f"1-{SLUG}": {"usd": .02}, "1-other": {}}}))
    trial.park(rec, str(head["n"]), head["h"])
    trial.resume()
    assert json.loads((root / "studio/model-usage/2027-01.json").read_text())["runs"] == {f"1-{SLUG}": {"usd": .02}}
    assert not trial.fresh()
