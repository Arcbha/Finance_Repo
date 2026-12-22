"""A build killed for real (SIGKILL, no clean-up code runs) around a paid picture request, then resumed as a new run. The provider is a
local server that counts what it was asked for. Audit of 2026-12-23: "simulate a crash immediately after a paid image request"."""
import json
import os
import signal
import subprocess
import sys
import threading
from base64 import b64encode
from http.server import BaseHTTPRequestHandler, HTTPServer
from io import BytesIO
from pathlib import Path

import pytest
from PIL import Image

ENGINE = Path(__file__).resolve().parent
BUILD = '''
import os, signal, sys
from pathlib import Path
sys.path.insert(0, sys.argv[1])
import seedream
root, url, die = Path(sys.argv[2]), sys.argv[3], sys.argv[4]
seedream.ENDPOINT = url
kill = lambda *_: os.kill(os.getpid(), signal.SIGKILL)
if die == "before the rename":
    Path.replace = kill
r = seedream.generate(root, root, "k", "x", {"name": "option-a", "target": "cover", "prompt": "A paper model."}, post_kind="carousel")
if die == "before the build noted it":
    kill()
print("reused" if r.get("reused") else "bought")
'''


@pytest.fixture
def provider():
    out = BytesIO()
    Image.new("RGB", (8, 10), "red").save(out, "PNG")
    state = {"asked": 0, "kill": None}

    class Seedream(BaseHTTPRequestHandler):
        def do_POST(self):
            self.rfile.read(int(self.headers["Content-Length"]))
            state["asked"] += 1
            if state["kill"]:                       # the request arrived (and is billed); the build dies before the answer
                state["kill"]()
                return
            body = json.dumps({"data": [{"b64_json": b64encode(out.getvalue()).decode(), "size": "8x10"}], "usage": {}}).encode()
            self.send_response(200)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, *_):
            pass
    server = HTTPServer(("127.0.0.1", 0), Seedream)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    state["url"] = f"http://127.0.0.1:{server.server_port}/"
    yield state
    server.shutdown()


def build(root, provider, run, die="never", kill_in_flight=False):
    env = {**os.environ, "GITHUB_RUN_ID": run, "REQ": "build-1", "no_proxy": "127.0.0.1", "NO_PROXY": "127.0.0.1"}
    p = subprocess.Popen([sys.executable, "-c", BUILD, str(ENGINE), str(root), provider["url"], die], env=env, text=True,
                         stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    provider["kill"] = p.kill if kill_in_flight else None
    out, err = p.communicate(timeout=60)
    return p.returncode, out.strip() or err.strip().splitlines()[-1:]


@pytest.mark.parametrize("die", ["before the rename", "before the build noted it"])
def test_a_picture_that_arrived_is_never_bought_again(tmp_path, provider, die):
    assert build(tmp_path, provider, "1", die)[0] == -signal.SIGKILL
    assert build(tmp_path, provider, "2") == (0, "reused")
    assert provider["asked"] == 1


def test_a_picture_lost_on_the_way_is_asked_for_once_more_by_the_next_run_only(tmp_path, provider):
    """Seedream answers in the same connection and has nothing to look a lost picture up by: one more request is the only way on"""
    assert build(tmp_path, provider, "1", kill_in_flight=True)[0] == -signal.SIGKILL
    rc, said = build(tmp_path, provider, "1")
    assert rc == 1 and "Not bought again in this run" in said[0]
    assert provider["asked"] == 1
    assert build(tmp_path, provider, "2") == (0, "bought")
    assert build(tmp_path, provider, "3") == (0, "reused")
    assert provider["asked"] == 2
