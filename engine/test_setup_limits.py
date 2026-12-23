"""The build's tool set-up can't hold the queue (E-144, 2026-12-23)."""
import re
import subprocess
import time
from pathlib import Path

STEP = re.search(r"- name: Tools \(studio engine.*?(?=\n      - name:)", (Path(__file__).resolve().parents[1] /
                 ".github/workflows/build-now.yml").read_text(), re.S)[0]
TRY = re.search(r"^\s*(try\(\) \{.*\})$", STEP, re.M)[1].replace("sleep 5", "sleep 0")


def run(script):
    return subprocess.run(["bash", "-e", "-c", TRY + "\n" + script], capture_output=True, text=True, timeout=30)


def test_every_download_has_a_limit():
    lines = [x.strip() for x in STEP.splitlines() if re.search(r"\b(apt-get|pip install|playwright install|npm install|upscale\.py)\b", x)]
    assert len(lines) == 6 and all(re.match(r"(try \d+|timeout -k 10 \d+) ", x) for x in lines)
    assert "timeout-minutes: 20" in STEP


def test_a_hung_download_is_tried_once_more(tmp_path):
    slow_once = tmp_path / "slow_once.sh"
    slow_once.write_text(f'[ -f "{tmp_path}/seen" ] && exit 0\ntouch "{tmp_path}/seen"\nsleep 20\n')
    got = run(f"try 1 bash {slow_once}\necho ready")
    assert got.returncode == 0 and "ready" in got.stdout and "trying once more" in got.stderr


def test_a_download_that_never_answers_ends_the_step():
    start = time.time()
    got = run("try 1 sleep 20\necho ready")
    assert got.returncode and "ready" not in got.stdout and time.time() - start < 8
