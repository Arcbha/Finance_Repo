#!/usr/bin/env python3
"""The interior-slide trial: three creative calls, once each, approved by Archit on 28 December 2026 (17:53 UTC). Test branch only; nothing in a post changes.

    interior.py prepare <work>     the three briefs and sheets, and a stop if a brief differs from its frozen fingerprint (no call)
    trial.py ask <work>         one request a story. No retry, no repair; the first failure ends it. Prints no key and no answer
"""
import hashlib, json, os, sys, tempfile, time, urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "engine"))
FROZEN = json.loads((Path(__file__).parent / "interior-frozen.json").read_text())
MOST, EACH = 80000, 26000           # tokens for the whole trial, and the room one more request needs
SYSTEM = "You review finished Instagram slides for an Indian markets page. Answer only with the JSON asked for."      # production's (claude_run.sh)

# a plan sign-in may not read its own allowance page, so this is the engine's published reading of the same account (usage.yml)
USAGE = "https://raw.githubusercontent.com/arcbha/finance_repo/usage/usage.json"


def allowance(read, now=None):
    """True when the second account has at least 40% of its week and of its five-hour window left, read within twelve hours."""
    now = now or datetime.now(timezone.utc)
    b = next((a for a in read["accounts"] if a["label"] == "B" and a["ok"]), None)
    if not b or (now - datetime.fromisoformat(read["updated"])).total_seconds() > 12 * 3600:
        return False
    fresh = datetime.fromisoformat(b["session"]["resets_at"]) <= now      # the window has begun again since the reading
    return b["weekly"]["left"] >= 40 and (fresh or b["session"]["left"] >= 40)


def prepare(work):
    import artwork_brief
    import creative_director as cd
    shown = []
    for slug, mark in FROZEN.items():
        d = work / slug
        d.mkdir(parents=True, exist_ok=True)
        got = artwork_brief.both(slug, history=shown, out=d, alone=True)
        text, sheets = got["new"]
        shown.append([p["id"] for p in got["shortlist"]["pictures"]])
        if hashlib.sha256(text.encode()).hexdigest() != mark or len(sheets) != 2:
            sys.exit(f"{slug}: the brief is not the frozen one")
        small = cd.small_sheets(sheets, d)
        (d / "messages.json").write_text(json.dumps([{"text": text, "images": [{"label": Path(a).name, "path": str(Path(b).resolve())}
                                                                              for a, b in zip(sheets, small)]}], ensure_ascii=False))
        print(f"{slug}: brief as frozen, {len(sheets)} sheets")


def ask(work):
    import claude_stream
    token = "".join(os.environ.pop("TRIAL_TOKEN", "").split())
    if not token.startswith("sk-ant-oat"):
        sys.exit("no plan sign-in: stopped before any request")
    if not allowance(json.loads(urllib.request.urlopen(USAGE, timeout=30).read())):
        sys.exit("not enough allowance: stopped before any request")
    print("allowance confirmed")
    os.environ.update(CLAUDE_CODE_OAUTH_TOKEN=token, CLAUDE_CODE_MAX_RETRIES="0", CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC="1")
    used = 0
    for slug in FROZEN:
        d = work / slug
        if (d / "reply.json").exists() or used + EACH > MOST:
            sys.exit(f"{slug}: not asked")
        messages = json.loads((d / "messages.json").read_text())
        os.chdir(tempfile.mkdtemp())
        t0 = time.time()
        reply, rc = claude_stream.converse(messages, ["--model", "opus", "--system-prompt", SYSTEM, "--tools", "", "--strict-mcp-config",
                                                      "--setting-sources", "", "--max-turns", "1", "--effort", "low"])
        u = reply.get("usage") or {}
        spent = sum(u.get(k) or 0 for k in ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens", "output_tokens"))
        used += spent
        keep = {k: reply.get(k) for k in ("result", "usage", "modelUsage", "num_turns", "requests", "is_error", "total_cost_usd")}
        (d / "reply.json").write_text(json.dumps({**keep, "seconds": round(time.time() - t0)}, ensure_ascii=False, indent=1))
        print(f"{slug}: requests {reply.get('requests')}, tokens {spent}, error {bool(rc or reply.get('is_error'))}")
        if rc or reply.get("is_error"):
            sys.exit("stopped: no retry")
    print(f"total tokens {used}")


if __name__ == "__main__":
    {"prepare": prepare, "ask": ask}[sys.argv[1]](Path(sys.argv[2]).resolve())
