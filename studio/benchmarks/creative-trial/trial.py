#!/usr/bin/env python3
"""Three creative calls, once each, approved by Archit on 28 December 2026. Test branch only; nothing in a post changes.

    trial.py prepare <work>     the three briefs and sheets, and a stop if a brief differs from its frozen fingerprint (no call)
    trial.py ask <work>         one request a story. No retry, no repair; the first failure ends it. Prints no key and no answer
"""
import hashlib, json, os, sys, tempfile, time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "engine"))
FROZEN = json.loads((Path(__file__).parent / "frozen.json").read_text())
MOST, EACH = 80000, 26000           # tokens for the whole trial, and the room one more request needs
SYSTEM = "You review finished Instagram slides for an Indian markets page. Answer only with the JSON asked for."      # production's (claude_run.sh)


def prepare(work):
    import artwork_brief
    import creative_director as cd
    shown = []
    for slug, mark in FROZEN.items():
        d = work / slug
        d.mkdir(parents=True, exist_ok=True)
        got = artwork_brief.both(slug, history=shown, out=d)
        text, sheets = got["new"]
        shown.append([p["id"] for p in got["shortlist"]["pictures"]])
        if hashlib.sha256(text.encode()).hexdigest() != mark or len(sheets) != 3:
            sys.exit(f"{slug}: the brief is not the frozen one")
        small = cd.small_sheets(sheets, d)
        (d / "messages.json").write_text(json.dumps([{"text": text, "images": [{"label": Path(a).name, "path": str(Path(b).resolve())}
                                                                              for a, b in zip(sheets, small)]}], ensure_ascii=False))
        print(f"{slug}: brief as frozen, {len(sheets)} sheets")


def ask(work):
    import claude_stream
    import claude_usage
    token = "".join(os.environ.pop("TRIAL_TOKEN", "").split())
    if not token.startswith("sk-ant-oat"):
        sys.exit("no plan sign-in: stopped before any request")
    try:
        session, weekly = claude_usage.by_endpoint(token)            # reads the allowance and asks no model
    except Exception as e:  # noqa: BLE001 — never print the reply
        sys.exit(f"the allowance could not be read ({type(e).__name__}): stopped before any request")
    if not session or not weekly or min(session["left"] or 0, weekly["left"] or 0) < 40:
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
