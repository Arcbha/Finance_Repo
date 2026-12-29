#!/usr/bin/env python3
"""The feeling trial: three creative calls, once each, approved by Archit on 29 December 2026 (15:26 IST). Test branch only. It writes into the
checkout it runs in and pushes nothing.

  call 1  story A with the switch's fallback: no plan has named a feeling. At its end the same answer names the feeling of stories B and C, with the
          planner's own question. That stands in for the planning call, which is a different model in production
  code    the six references of B, then of C, chosen from those words by the code production would run
  calls 2 and 3  the whole chain for B and C: the brief states the feeling, and the answer confirms or corrects it

    feeling.py prepare <work>   the cases as frozen, and A's brief (no call)
    feeling.py ask <work>       the three requests. No retry, no repair; the first failure ends it. Prints no key and no answer
"""
import hashlib
import json
import os
import sys
import tempfile
import time
import urllib.request
from pathlib import Path

HERE, ROOT = Path(__file__).resolve().parent, Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT / "engine"), str(HERE)]
from interior import SYSTEM, USAGE, allowance  # noqa: E402

CASES = json.loads((HERE / "feeling-cases.json").read_text())
FROZEN = json.loads((HERE / "feeling-frozen.json").read_text()) if (HERE / "feeling-frozen.json").is_file() else {}
MOST, EACH = 90000, 30000
A, B, C = CASES


def mark(text):
    return hashlib.sha256(text.encode()).hexdigest()


def write_posts():
    """each story as the planner leaves it: confirmed facts, headings and deks. Nothing of the finished post"""
    for slug, c in CASES.items():
        d = ROOT / "studio/carousels" / slug
        rows = "\n".join(f"| F{n} | {t} | checked | checked | CONFIRMED |" for n, t in enumerate(c["facts"], 1))
        (d / "notes.md").write_text(f"# Facts\n\n| # | Fact | Source 1 | Source 2 | Status |\n| --- | --- | --- | --- | --- |\n{rows}\n")
        (d / "facts.json").write_text(json.dumps({"facts": [{"id": f"F{n}", "status": "OK", "text": t} for n, t in enumerate(c["facts"], 1)]}))
        slides = [{"type": "cover" if n == 0 else "end" if n == 7 else "clip", "heading": h, "dek": k} for n, (h, k) in enumerate(c["slides"])]
        (d / "carousel.json").write_text(json.dumps({"slug": slug, "slides": slides}))
        (d / "fresh-brief.md").unlink(missing_ok=True)


def brief(slug, shown, work):
    """the switched-on production brief, without what earlier posts looked like"""
    import art_direction as D
    import artwork_brief as ab
    import creative_director as cd
    D.on = lambda name, s: name == D.APPROACHES
    cd.lean = lambda s: True                     # 13_lean_creative, as every post since 23 December has it: the pictures travel in the message
    whole = ab.both
    ab.both = lambda s, *a, out=None, today=None: whole(s, shown, [], out=out, alone=True, today=today)
    try:
        text, sheets = cd.brief(slug)
        if "should FEEL" not in text:
            text, sheets = D.brief(slug, text, sheets, out=work / slug)
        else:                                                        # cd.brief called the switched-on brief itself; its files go to the work folder too
            for f in ("artwork-shortlist.json", "artwork-shortlist.jpg"):
                (work / slug / f).write_bytes((ROOT / "studio/carousels" / slug / f).read_bytes())
    finally:
        ab.both = whole
    if "SIX REFERENCES" not in text or "should FEEL" not in text:
        sys.exit(f"{slug}: the switched-on brief was not made")
    got = json.loads((work / slug / "artwork-shortlist.json").read_text())
    return text, sheets, [p["id"] for p in got["pictures"]]


def questions():
    """the planner's own question (art_direction.ask_feeling), for the two stories whose references are chosen next"""
    import art_direction as D
    ask = " ".join(D.ask_feeling(B).split("How should", 1)[1].split())
    told = "\n\n".join(f"STORY {s}\n" + "\n".join(f"- {t}" for t in CASES[s]["facts"]) + "\nHeadings: " + " / ".join(h for h, _ in CASES[s]["slides"][:7]) for s in (B, C))
    return ("\n\nLAST, a separate small task that has nothing to do with the post above. For each of the two stories below add its feeling under one more top-level key, "
            f'"feelings": {{"{B}": {{"mood": "…", "second": "… or empty", "because": "<at most 10 words>"}}, "{C}": {{…}}}}. How should{" " + ask}\n\n{told}\n')


def messages(slug, text, sheets, work):
    import creative_director as cd
    small = cd.small_sheets(sheets, work / slug)
    got = [{"text": text, "images": [{"label": Path(a).name, "path": str(Path(b).resolve())} for a, b in zip(sheets, small)]}]
    (work / slug / "brief.txt").write_text(text)
    return got


def prepare(work):
    for f, want in FROZEN.get("files", {}).items():
        if mark((ROOT / f).read_text()) != want:
            sys.exit(f"{f} is not the frozen one")
    write_posts()
    for s in CASES:
        (work / s).mkdir(parents=True, exist_ok=True)
    text, sheets, ids = brief(A, [], work)
    text += questions()
    if FROZEN and mark(text) != FROZEN["first"]:
        sys.exit("the first brief is not the frozen one")
    (work / A / "messages.json").write_text(json.dumps({"m": messages(A, text, sheets, work), "shown": ids}))
    print(f"{A}: brief as frozen, {len(text)} characters, {len(sheets)} sheets")
    return mark(text)


def one(slug, asked, work):
    import claude_stream
    os.chdir(tempfile.mkdtemp())
    t0 = time.time()
    reply, rc = claude_stream.converse(asked, ["--model", "opus", "--system-prompt", SYSTEM, "--tools", "", "--strict-mcp-config", "--setting-sources", "", "--max-turns", "1", "--effort", "low"])
    os.chdir(ROOT)
    u = reply.get("usage") or {}
    spent = sum(u.get(k) or 0 for k in ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens", "output_tokens"))
    keep = {k: reply.get(k) for k in ("result", "usage", "modelUsage", "num_turns", "requests", "is_error", "total_cost_usd")}
    (work / slug / "reply.json").write_text(json.dumps({**keep, "seconds": round(time.time() - t0)}, ensure_ascii=False, indent=1))
    print(f"{slug}: requests {reply.get('requests')}, tokens {spent}, error {bool(rc or reply.get('is_error'))}")
    if rc or reply.get("is_error"):
        sys.exit("stopped: no retry")
    return reply.get("result") or "", spent


def follow(slug, said, shown, work):
    """the feeling the first answer gave → that story's own brief. No usable word: the fallback brief, as production would send"""
    import art_direction as D
    at = ROOT / "studio/carousels" / slug / "carousel.json"
    spec = json.loads(at.read_text())
    D.on = lambda name, s: name == D.APPROACHES
    D.keep_feeling(slug, {"feeling": said}, spec)
    at.write_text(json.dumps(spec))
    text, sheets, ids = brief(slug, shown, work)
    print(f"{slug}: {'a feeling was named' if spec.get('feeling') else 'no usable feeling: fallback brief'}, {len(text)} characters")
    return messages(slug, text, sheets, work), ids


def ask(work, call=one):
    from json_mend import mend
    first = json.loads((work / A / "messages.json").read_text())
    result, used = call(A, first["m"], work)
    said = (mend(result) or {}).get("feelings")
    said, shown = said if isinstance(said, dict) else {}, [first["shown"]]
    for slug in (B, C):
        asked, ids = follow(slug, said.get(slug), shown, work)
        shown.append(ids)
        if used + EACH > MOST:
            sys.exit(f"{slug}: not asked, the trial's limit")
        _, spent = call(slug, asked, work)
        used += spent
    print(f"total tokens {used}")


def main():
    work = Path(sys.argv[2]).resolve()
    if sys.argv[1] == "prepare":
        return prepare(work)
    token = "".join(os.environ.pop("TRIAL_TOKEN", "").split())
    if any((work / s / "reply.json").exists() for s in CASES):
        sys.exit("already asked")
    if not token.startswith("sk-ant-oat"):
        sys.exit("no plan sign-in: stopped before any request")
    if not allowance(json.loads(urllib.request.urlopen(USAGE, timeout=30).read())):
        sys.exit("not enough allowance: stopped before any request")
    print("allowance confirmed")
    os.environ.update(CLAUDE_CODE_OAUTH_TOKEN=token, CLAUDE_CODE_MAX_RETRIES="0", CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC="1")
    ask(work)


if __name__ == "__main__":
    main()
