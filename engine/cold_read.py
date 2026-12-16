#!/usr/bin/env python3
"""engine/cold_read.py — the fresh reader (editor 2026-12-16, E-105: "Establish a system this type of writing is improved further").

A model that never saw the brief, the notes or the sources looks only at the exported slides, as a reader on Instagram
would, and says what happened, why, and what it means for them, then lists every line it could not follow and every figure
it was told twice. The desk-editor's own "cold read" knows the story already; this one does not. The verdict is bound to
the exports' hash, so changing a slide asks for a new read.

  python3 engine/cold_read.py run <slug>        frames + a Claude Sonnet reader on the role server → cold-read.json
  python3 engine/cold_read.py brief <slug>      the reader's brief (chat runs: give it to a FRESH subagent, nothing else)
  python3 engine/cold_read.py save <slug> <reply.json|->   store a reader's JSON reply against the current exports
  python3 engine/cold_read.py check <slug>      PASS or the problems (jobs.py done requires PASS for posts from 2026-12-17)
  python3 engine/cold_read.py trend             the last 15 reads: scores, confusions, repeats (studio/cold-read-ledger.jsonl)
"""
import hashlib
import json
import os
import re
import socket
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LEDGER = ROOT / "studio/cold-read-ledger.jsonl"
FROM = "2026-12-17"
PASS_SCORE = 4

BRIEF = """You are a FRESH READER of an Instagram carousel by The Rupee Magazine, an Indian markets page.
You have never seen this story. Look ONLY at these slide images, in order (Read each file):
{files}
Do not open any other file, search the web or run commands. Judge only what the slides show.

Then reply with ONLY this JSON object:
{{"what": "what happened, in your own words, one sentence",
  "why": "why it happened, as the slides explain it, one sentence",
  "soWhat": "what it means for an Indian investor like you, one sentence",
  "confusions": [{{"slide": 3, "line": "the exact words", "why": "what you could not follow: an unnamed 'this', a term never explained by what it did, a metaphor you had to decode, a jump the previous line did not set up"}}],
  "repeats": [{{"slides": [2, 7], "figure": "25,900.60", "why": "told twice, nothing new the second time"}}],
  "score": 1-5}}
score: 5 = a newcomer follows every slide at first read; 4 = follows, one small bump; 3 or less = had to guess somewhere.
Be strict and literal: if you had to guess what a line meant, it is a confusion. If you understood everything, leave both lists empty.
If a slide shows no readable text or an empty picture, list it as a confusion."""


def folder(slug):
    d = ROOT / "studio/carousels" / slug
    if not (d / "carousel.json").is_file():
        sys.exit(f"no carousel {slug}")
    return d


def exports(d):
    out = sorted(p for p in (d / "out").glob("[0-9][0-9].*") if p.suffix in (".png", ".jpg", ".mp4"))
    if not out:
        raise ValueError("no exports in out/ — render first")
    return out


def export_hash(d):
    h = hashlib.sha256()
    for p in exports(d):
        h.update(p.name.encode())
        h.update(hashlib.sha256(p.read_bytes()).digest())
    return h.hexdigest()


def frames(d):
    """one still per slide for the reader: PNGs as they are, a video slide's settled last frame"""
    fd = d / "cold-read"
    fd.mkdir(exist_ok=True)
    files = []
    for p in exports(d):
        f = fd / (p.stem + ".png")
        if p.suffix == ".mp4":
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-sseof", "-0.3", "-i", str(p), "-frames:v", "1", str(f)], check=True)
        else:
            f.write_bytes(p.read_bytes())
        files.append(f)
    return files


def brief(slug):
    d = folder(slug)
    return BRIEF.format(files="\n".join(f"- {f.relative_to(ROOT)}" for f in frames(d)))


def parse(text):
    text = str(text)
    if "{" not in text:
        raise ValueError("the reader returned no JSON")
    data = json.loads(text[text.index("{"): text.rindex("}") + 1])
    for k in ("what", "why", "soWhat"):
        if not isinstance(data.get(k), str):
            raise ValueError(f"the reader's reply has no '{k}'")
    data.setdefault("confusions", [])
    data.setdefault("repeats", [])
    return data


def save(slug, data, reader="unknown"):
    d = folder(slug)
    rec = {"export": export_hash(d), "reader": reader, "at": datetime.now(timezone.utc).isoformat(timespec="seconds"), **data}
    (d / "cold-read.json").write_text(json.dumps(rec, indent=2, ensure_ascii=False) + "\n")
    row = {"slug": slug, "at": rec["at"], "reader": reader, "score": data.get("score"),
           "confusions": len(data.get("confusions") or []), "repeats": len(data.get("repeats") or []),
           "pass": not verdict(d, rec)}
    with LEDGER.open("a") as f:
        f.write(json.dumps(row) + "\n")
    return rec


def verdict(d, rec):
    out = []
    for k in ("what", "why", "soWhat"):
        if len(re.findall(r"\w+", str(rec.get(k, "")))) < 6:
            out.append(f"the reader could not say {k} in a sentence")
    for c in rec.get("confusions") or []:
        out.append(f"slide {c.get('slide')}: ‘{str(c.get('line', ''))[:60]}’ — {str(c.get('why', ''))[:90]}")
    for r in rec.get("repeats") or []:
        out.append(f"slides {r.get('slides')}: {r.get('figure')} told twice")
    try:
        if int(rec.get("score") or 0) < PASS_SCORE:
            out.append(f"reader score {rec.get('score')} < {PASS_SCORE}")
    except (TypeError, ValueError):
        out.append("the reader gave no score")
    return out


def problems(d):
    """[] when the current exports have a passing fresh read"""
    p = d / "cold-read.json"
    try:
        rec = json.loads(p.read_text()) if p.is_file() else None
        current = export_hash(d)
    except (OSError, ValueError) as exc:
        return [f"cannot verify the fresh read: {exc}"]
    if not rec:
        return ["no fresh read — run `python3 engine/cold_read.py run <slug>` after the final render"]
    if rec.get("export") != current:
        return ["the fresh read is for older exports — the slides changed since; run `cold_read.py run <slug>` again"]
    return ["fresh reader: " + x for x in verdict(d, rec)]


def applies(slug, spec):
    sys.path.insert(0, str(ROOT / "engine"))
    import grammar
    return grammar.post_date(slug, spec) >= FROM


def run(slug):
    path = os.environ.get("RM_STUDIO_ROLE_SOCKET")
    text = brief(slug)
    if not path:
        print("No role server in this run. In a chat: give the brief below to a FRESH subagent (it must not have seen the "
              "story), then `python3 engine/cold_read.py save " + slug + " <reply.json>`.\n\n" + text)
        return 2
    with socket.socket(socket.AF_UNIX) as client:
        client.settimeout(1900)
        client.connect(path)
        client.sendall(json.dumps({"role": "cold-reader", "brief": text}, ensure_ascii=False).encode() + b"\n")
        with client.makefile("rb") as stream:
            reply = json.loads(stream.readline())
    if reply.get("error"):
        print(f"The fresh reader could not run: {reply['error']}")
        return 3
    rec = save(slug, parse(reply.get("result", "")), reply.get("model", "claude"))
    bad = verdict(folder(slug), rec)
    print("\n".join(bad) if bad else f"Fresh read: PASS (score {rec.get('score')}) — {rec['what']}")
    return 1 if bad else 0


def trend(n=15):
    rows = [json.loads(l) for l in LEDGER.read_text().splitlines() if l.strip()] if LEDGER.is_file() else []
    for r in rows[-n:]:
        print(f"{r['at'][:10]} {r['slug']:<32} score {r.get('score')} · confusions {r['confusions']} · repeats {r['repeats']} · "
              f"{'PASS' if r['pass'] else 'FAIL'}")
    if not rows:
        print("no fresh reads yet")


def main(argv):
    if len(argv) < 2 or argv[1] not in ("run", "brief", "save", "check", "trend"):
        sys.exit(__doc__)
    cmd = argv[1]
    if cmd == "trend":
        return trend()
    slug = argv[2]
    if cmd == "brief":
        print(brief(slug))
        return 0
    if cmd == "save":
        src = argv[3] if len(argv) > 3 else "-"
        text = sys.stdin.read() if src == "-" else Path(src).read_text()
        rec = save(slug, parse(text), argv[4] if len(argv) > 4 else "subagent")
        bad = verdict(folder(slug), rec)
        print("\n".join(bad) or "Fresh read: PASS")
        return 1 if bad else 0
    if cmd == "check":
        bad = problems(folder(slug))
        print("\n".join(bad) or "Fresh read: PASS")
        return 1 if bad else 0
    return run(slug)


if __name__ == "__main__":
    sys.exit(main(sys.argv))
