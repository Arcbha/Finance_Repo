"""engine/spend_guard.py (E-669): in a guarded trial nothing paid leaves before its whole price is approved. Every provider here is a stand-in that counts"""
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

import cover_assess
import seedance
import seedream
import spend_guard as G

ROOT = Path(__file__).resolve().parents[1]
SLUG = "evening-2099-01-05-v3"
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
    (box / f"studio/jobs/{SLUG}.spend.jsonl").write_text("not a book\n")
    with pytest.raises(G.Stop, match="book"):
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
        G.before("claude-opus-x")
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
    for n in ("claude_run.sh", "codex_run.sh", "codex_studio_run.sh", "spend_guard.py", "claude_cost.py"):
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


def test_no_claude_or_sol_call_starts_past_the_tokens(machine):
    root, run = machine
    assert run("claude_run.sh")[0] == 0 and run.asked("claude") == 1
    assert run("codex_run.sh", CODEX_RUN_BARE="1")[0] == 0 and run.asked("codex") == 1
    assert G.used(rows(root))["tokens"] == 1000 + 750
    G.receipts(0, 160_000)
    for name, who in (("claude_run.sh", "claude"), ("codex_run.sh", "codex")):
        code, log = run(name, CODEX_RUN_BARE="1")
        assert code == 1 and "Not sent" in log and run.asked(who) == 1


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


def test_a_second_try_is_approved_again(machine):
    root, run = machine
    G.limit(tokens=25_700)                                                                      # room for one Sol call, not for one and its repeat
    code, log = run("codex_run.sh", CODEX_RUN_BARE="1", CODEX_RUN_LEAN="1", FAKE_RC="1")
    assert code == 1 and run.asked("codex") == 1 and "Not sent" in log


def test_the_old_open_ended_coordinator_never_starts(machine):
    root, run = machine
    code, said = run("codex_studio_run.sh")
    assert code == 1 and run.asked("codex") == 0


def test_the_role_servers_sol_call_is_approved_too(box, monkeypatch, tmp_path):
    import studio_role
    monkeypatch.setattr(studio_role, "codex_login", lambda env: {"tokens": {}})
    monkeypatch.setattr(studio_role.subprocess, "run", lambda *a, **k: pytest.fail("asked"))
    G.receipts(0, 160_000)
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
    return b


def test_the_trials_limits_are_the_ones_archit_gave(trial):
    assert trial.LIMITS == {"usd": .40, "night_usd": .60, "night_before": .194, "tokens": 170_000, "stop": "2026-12-31T08:00:00+05:30", "clips": False}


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


def test_the_book_travels_with_the_post(trial, tmp_path_factory, monkeypatch):
    rec, here = tmp_path_factory.mktemp("rec"), tmp_path_factory.mktemp("here")
    (rec / "repo/studio/jobs").mkdir(parents=True)
    (rec / f"repo/studio/jobs/{SLUG}.spend.jsonl").write_text("{}\n")
    for n in trial.RECEIPTS:
        (rec / "repo" / n).parent.mkdir(parents=True, exist_ok=True)
        (rec / "repo" / n).write_text('{"runs": {}}')
    monkeypatch.setattr(trial, "HERE", here)
    trial.park(rec)
    assert (here / f"parked/studio/jobs/{SLUG}.spend.jsonl").is_file()
