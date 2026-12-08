#!/usr/bin/env python3
"""Voice shelf (editor 2026-12-08): newspaper front pages and Instagram pages the editor uploads in RM Inbox → Saved → Voice
teach the writers HOW good desks write (headline grammar, how a figure is framed, how a page explains), never WHAT they wrote.
"Use them as a model … I fear it will cage the thinking to those words" — so the studio keeps principles, not phrases:

  studio/voice/inbox/<id>/meta.json + 01.jpg …   the upload (RM Inbox writes it; contract studio/voice/README.md)
  studio/voice/text/<id>.txt                     OCR of the pages — read ONLY by the copy guard below, never by a writer
  studio/voice/cards/<id>.md                     the voice-coach's principle card for one upload (no quote over 3 words)
  studio/VOICE.md                                the synthesis every writer reads (≤ 60 lines, principles only)

Commands
  pending                 uploads not yet studied (and their OCR state)
  ocr [id …]              OCR every page of the uploads (default: all without text)
  mark <id> [--card F]    the coach studied it: card exists and passes the guard → status studied
  check <slug|file|->     copy guard on a carousel/poster/text: a run of 4 words with ≥ 2 content words, or any 6 words, shared
                          with an uploaded page fails; exits 1 on a fail
  synth-check             VOICE.md and every card: ≤ 60 lines, no quoted page phrase over 3 words
  rotate [--days 35]      uploads older than N days rotate out of VOICE.md (pinned ones stay); their text stays in the guard
  status                  one-line summary (used by rules_check and the app)
"""
import argparse
import json
import re
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
V = ROOT / "studio/voice"
INBOX, TEXT, CARDS = V / "inbox", V / "text", V / "cards"
VOICE_MD = ROOT / "studio/VOICE.md"
IST = timezone(timedelta(hours=5, minutes=30))
ROTATE_DAYS = 35
VOICE_MAX_LINES = 60
QUOTE_MAX = 3            # a card / VOICE.md may quote at most 3 consecutive words of a page
RUN, RUN_CONTENT, RUN_ANY = 4, 2, 6
STOP = set("""a an the and or but if of to in on at by for from with as is are was were be been being it its this that these those
there their they them he she his her we our you your i me my not no so than then too very can will would should could may might must
do does did has have had into over under up down out off about after before again more most less least just only also all any each
both few other some such own same s t now here when where why how what which who whom whose am per via vs""".split())


def now_ist():
    return datetime.now(IST)


def items(include_archived=True):
    out = []
    for m in sorted(INBOX.glob("*/meta.json")):
        try:
            j = json.loads(m.read_text())
        except (OSError, ValueError):
            continue
        j["_dir"] = m.parent
        if include_archived or not j.get("archived"):
            out.append(j)
    return out


def save(j):
    d = j.pop("_dir")
    (d / "meta.json").write_text(json.dumps(j, indent=2, ensure_ascii=False) + "\n")
    j["_dir"] = d


def words(t):
    return re.findall(r"[a-z0-9₹%]+(?:['’][a-z]+)?", t.lower().replace("’", "'"))


def corpus():
    """every page's words (rotated-out uploads included: copying an old front page is still copying)"""
    out = {}
    for f in sorted(TEXT.glob("*.txt")):
        w = words(f.read_text(errors="ignore"))
        if w:
            out[f.stem] = w
    return out


def grams(ws, n):
    return {tuple(ws[i:i + n]) for i in range(len(ws) - n + 1)}


def copied(text, corp=None):
    """runs shared with an uploaded page: 4 words with ≥ 2 content words, or any 6 words. Returns [(id, phrase)]."""
    corp = corpus() if corp is None else corp
    ws, hits, seen = words(text), [], set()
    mine4, mine6 = grams(ws, RUN), grams(ws, RUN_ANY)
    for cid, cw in corp.items():
        for g in mine6 & grams(cw, RUN_ANY):
            seen.add((cid, g))
        for g in mine4 & grams(cw, RUN):
            if sum(1 for x in g if x not in STOP and not x.isdigit()) >= RUN_CONTENT:
                seen.add((cid, g))
    for cid, g in sorted(seen):
        p = " ".join(g)
        if not any(p in h[1] and h[0] == cid for h in hits):
            hits.append((cid, p))
    return hits


def quoted_runs(text, corp=None):
    """a card or VOICE.md may not quote more than QUOTE_MAX consecutive words of any page"""
    corp = corpus() if corp is None else corp
    ws, n, hits = words(text), QUOTE_MAX + 1, set()
    mine = grams(ws, n)
    for cid, cw in corp.items():
        for g in mine & grams(cw, n):
            if sum(1 for x in g if x not in STOP and not x.isdigit()) >= 2:
                hits.add((cid, " ".join(g)))
    return sorted(hits)


def post_text(arg):
    """the words a post puts on screen: carousel.json slides (+ the cover poster.json), poster.json, or a file / stdin"""
    if arg == "-":
        return sys.stdin.read()
    p = Path(arg)
    if p.exists():
        return p.read_text(errors="ignore")
    out = []

    def grab(o):
        if isinstance(o, str):
            if " " in o.strip():          # words a reader sees; ids, file names, font names and single tags are skipped
                out.append(o)
        elif isinstance(o, list):
            for x in o:
                grab(x)
        elif isinstance(o, dict):
            for k, x in o.items():
                if k in ("copy", "headline", "kicker", "sub", "title", "dek", "lines", "text", "texts", "body", "caption", "follow",
                         "closing", "rehook", "labels"):
                    grab(x)
                elif isinstance(x, (dict, list)) and k not in ("palette", "color", "colors", "art", "assets", "sources", "checks"):
                    grab(x)
    for f in (ROOT / "studio/carousels" / arg / "carousel.json", ROOT / "studio/posters" / arg / "poster.json",
              ROOT / "studio/posters" / f"{arg}-cover" / "poster.json"):
        if f.exists():
            try:
                grab(json.loads(f.read_text()))
            except ValueError:
                pass
    return "\n".join(out)


def gate(slug, texts=None):
    """carousel.py gate "Voice not copied": (ok, seen) — an empty shelf passes"""
    corp = corpus()
    if not corp:
        return True, "no voice pages yet"
    t = "\n".join(texts) if texts else post_text(slug)
    hits = copied(t, corp)
    if hits:
        return False, "; ".join(f"“{p}” (page {cid})" for cid, p in hits[:4])
    return True, f"no run of {RUN}+ words shared with {len(corp)} voice page(s)"


def ocr(ids=None):
    try:
        import pytesseract
        from PIL import Image
        pytesseract.get_tesseract_version()
    except Exception:
        sys.exit("OCR unavailable — install it: apt-get install -y tesseract-ocr && pip install pytesseract")
    TEXT.mkdir(parents=True, exist_ok=True)
    for j in items():
        if ids and j["id"] not in ids:
            continue
        out = TEXT / f"{j['id']}.txt"
        if out.exists() and not ids:
            continue
        parts = []
        for n in j.get("images") or []:
            f = j["_dir"] / n
            if f.exists():
                im = Image.open(f).convert("L")
                if im.width < 1600:            # small screenshots read better at 2×
                    im = im.resize((im.width * 2, im.height * 2))
                parts.append(pytesseract.image_to_string(im))
        out.write_text("\n\n".join(parts))
        print(f"OCR {j['id']}: {len(words(out.read_text()))} words")


def age_days(j):
    d = j.get("date") or (j.get("added") or "")[:10]
    try:
        return (now_ist().date() - datetime.strptime(d[:10], "%Y-%m-%d").date()).days
    except ValueError:
        return 0


def rotate(days=ROTATE_DAYS):
    n = 0
    for j in items():
        if j.get("archived") or j.get("pinned"):
            continue
        if age_days(j) > days:
            j["archived"], j["rotated"] = True, now_ist().isoformat(timespec="seconds")
            save(j)
            n += 1
            print(f"ROTATED {j['id']} ({age_days(j)} days) — out of VOICE.md, still in the copy guard")
    print(f"ROTATE {n}")
    return n


def status():
    a = items()
    live = [j for j in a if not j.get("archived")]
    pend = [j for j in live if j.get("status") != "studied"]
    lines = len(VOICE_MD.read_text().splitlines()) if VOICE_MD.exists() else 0
    return (f"voice: {len(live)} live upload(s) ({sum(1 for j in live if j.get('kind') == 'newspaper')} newspaper · "
            f"{sum(1 for j in live if j.get('kind') == 'instagram')} instagram) · {len(pend)} to study · "
            f"{len(a) - len(live)} rotated out · VOICE.md {lines} lines")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["pending", "ocr", "mark", "check", "synth-check", "rotate", "status"])
    ap.add_argument("args", nargs="*")
    ap.add_argument("--card")
    ap.add_argument("--days", type=int, default=ROTATE_DAYS)
    a = ap.parse_args()
    if a.cmd == "pending":
        p = [j for j in items(False) if j.get("status") != "studied"]
        for j in p:
            print(f"PENDING {j['id']} · {j.get('kind', '?')} · {j.get('name', '')} · {len(j.get('images') or [])} page(s) · "
                  f"text {'yes' if (TEXT / (j['id'] + '.txt')).exists() else 'no — run ocr'}" + (f" · note: {j['note']}" if j.get("note") else ""))
        print(f"PENDING {len(p)}")
    elif a.cmd == "ocr":
        ocr(a.args or None)
    elif a.cmd == "mark":
        cid = a.args[0]
        card = Path(a.card) if a.card else CARDS / f"{cid}.md"
        if not card.exists():
            sys.exit(f"no card at {card} — the voice-coach writes it first")
        q = quoted_runs(card.read_text())
        if q:
            sys.exit("card quotes the page — rewrite as a principle: " + "; ".join(f"“{p}”" for _, p in q[:5]))
        for j in items():
            if j["id"] == cid:
                j["status"], j["studied"] = "studied", now_ist().isoformat(timespec="seconds")
                save(j)
                print(f"STUDIED {cid}")
                return
        sys.exit(f"no upload {cid}")
    elif a.cmd == "check":
        t = post_text(a.args[0] if a.args else "-")
        hits = copied(t)
        for cid, p in hits:
            print(f"COPIED “{p}” — page {cid}")
        print("VOICE PASS" if not hits else f"VOICE FAIL — {len(hits)} phrase(s) lifted from the voice pages: say it in our own words")
        sys.exit(1 if hits else 0)
    elif a.cmd == "synth-check":
        bad = []
        if VOICE_MD.exists():
            n = len(VOICE_MD.read_text().splitlines())
            if n > VOICE_MAX_LINES:
                bad.append(f"studio/VOICE.md is {n} lines (max {VOICE_MAX_LINES}): merge principles")
        for f in [VOICE_MD] + sorted(CARDS.glob("*.md")):
            if f.exists():
                for cid, p in quoted_runs(f.read_text()):
                    bad.append(f"{f.relative_to(ROOT)} quotes page {cid}: “{p}”")
        for b in bad:
            print("FAIL", b)
        print("SYNTH PASS" if not bad else f"SYNTH FAIL — {len(bad)}")
        sys.exit(1 if bad else 0)
    elif a.cmd == "rotate":
        rotate(a.days)
    elif a.cmd == "status":
        print(status())


if __name__ == "__main__":
    main()
