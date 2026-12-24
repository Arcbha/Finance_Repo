"""The JSON files every build and RM Inbox read must parse. studio/previews/index.json was committed as the shortened print of a command
("Warning: truncated output …") and every cover pick stopped (E-221)."""
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SHARED = [":(glob)studio/*.json", ":(glob)studio/previews/*.json", ":(glob)studio/schedule/*.json", ":(glob)studio/palettes/*.json",
          ":(glob)news/*/*/*.json"]


def test_shared_json_parses():
    files = subprocess.check_output(["git", "ls-files", "-z", "--", *SHARED], cwd=ROOT, text=True).split("\0")
    assert "studio/previews/index.json" in files
    bad = []
    for f in filter(None, files):
        try:
            json.loads((ROOT / f).read_text())
        except FileNotFoundError:
            continue
        except ValueError as exc:
            bad.append(f"{f}: {exc}")
    assert not bad, "\n".join(bad)
