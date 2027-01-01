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
import functools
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


# an institution's own name is nobody's phrase: "listed on the National Stock Exchange" was refused as lifted from a front page, and took
# back a finished repair of six slides (run 11 of premarket-2026-12-23, E-173)
NAMES = [n.split() for n in ("national stock exchange", "bombay stock exchange", "reserve bank of india", "securities and exchange board of india")]
# a calendar period is nobody's phrase either: "in the third quarter" was refused as lifted from a front page (E-198)
NAMES += [f"{n} {p}".split() for n in ("first", "second", "third", "fourth", "last", "current", "previous") for p in ("quarter", "half", "fiscal year", "financial year")]

# nor is a fixed everyday term: "day-to-day operations" stopped a post's slide words (midday-2026-12-25-v4, E-450)
NAMES += [n.split() for n in ("day to day", "year on year", "month on month", "quarter on quarter", "over the counter", "initial public offering", "offer for sale")]
# "a sharp fall in gold prices" stands in the gold loan article of midday-2026-12-26-v8 itself, and the audit would have refused the cover line
# with every picture bought; the other two stand in finished posts of December (E-573)
# "India–UK trade deal" is the deal's name, and it took the plan's own good table off slide 2 (evening-2027-01-01-v7, E-723)
NAMES += [f"{pair} {t}".split() for p in ("uk", "us", "eu", "australia", "new zealand", "china", "japan", "uae") for pair in (f"india {p}", f"{p} india", f"us {p}")
          for t in ("trade deal", "trade pact", "trade agreement", "free trade agreement", "trade truce")]
NAMES += [n.split() for n in ("for the first time", "sharp fall in", "sharp rise in", "state bank of india")]


def as_names(ws):
    """each institution's name as one word"""
    out, i = [], 0
    while i < len(ws):
        n = next((n for n in NAMES if ws[i:i + len(n)] == n), None)
        out.append("_".join(n) if n else ws[i])
        i += len(n) if n else 1
    return out


@functools.lru_cache(maxsize=512)
def page_runs(ws):
    """one page's runs of six and of four words: a page is read again for every slide of every try, and its words never change"""
    ws = as_names(list(ws))
    return grams(ws, RUN_ANY), grams(ws, RUN)


def copied(text, corp=None):
    """runs shared with an uploaded page: 4 words with ≥ 2 content words, or any 6 words. Returns [(id, phrase)]."""
    corp = corpus() if corp is None else corp
    ws, hits, seen = as_names(words(text)), [], set()
    mine4, mine6 = grams(ws, RUN), grams(ws, RUN_ANY)
    for cid, cw in corp.items():
        six, four = page_runs(tuple(cw))
        for g in mine6 & six:
            seen.add((cid, g))
        for g in mine4 & four:
            if sum(1 for x in g if x not in STOP and not x.isdigit() and "_" not in x) >= RUN_CONTENT:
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


def unread():
    """uploads whose pages have not been read into text yet (the guard cannot see them)"""
    return [j["id"] for j in items() if j.get("images") and not (TEXT / f"{j['id']}.txt").exists()]


def gate(slug, texts=None):
    """carousel.py gate "Voice not copied": (ok, seen) — an empty shelf passes. Pages uploaded but not yet studied are read first
    (editor 2026-12-09: "ensure … it doesn't start copy pasting from it"): a page the guard cannot read fails the gate."""
    if unread():
        try:
            ocr(unread())
        except RuntimeError as e:
            return False, f"{len(unread())} voice upload(s) not read yet ({e})"
    corp = corpus()
    if not corp:
        return True, "no voice pages yet"
    t = "\n".join(texts) if texts else post_text(slug)
    hits = copied(t, corp)
    if hits:
        return False, "; ".join(f"“{p}” (page {cid})" for cid, p in hits[:4])
    return True, f"no run of {RUN}+ words shared with {len(corp)} voice page(s)"


# ---- the editor's own headlines (editor 2026-12-09: "a manual headline saving mechanism … where I can [save] my own headlines and it
# can consider that also as an inventory for choosing when its applicable/contextual"). RM Inbox → Saved → Voice → My headline writes
# studio/voice/headlines.json {"headlines": [{id, text, note, added, by, used: [{slug, at}]}]}. These are OUR words: a writer may use
# one as it is or bend it, only when it fits the story; the copy guard never checks them. A used headline rests REST_DAYS.
HEADLINES = V / "headlines.json"
REST_DAYS = 30


def headlines():
    try:
        return json.loads(HEADLINES.read_text()).get("headlines", [])
    except (OSError, ValueError):
        return []


def _save_headlines(hs):
    HEADLINES.write_text(json.dumps({"headlines": hs}, indent=2, ensure_ascii=False) + "\n")


def resting(h, slug=None):
    """the date a used headline may come back, or None when it is free (its own post may keep it)"""
    used = [u for u in h.get("used") or [] if u.get("slug") != slug]
    if not used:
        return None
    back = datetime.fromisoformat(max(u["at"] for u in used)) + timedelta(days=REST_DAYS)
    return back if back > now_ist() else None


def offer(slug=None):
    hs = sorted(headlines(), key=lambda h: (bool(resting(h, slug)), len(h.get("used") or []), h.get("added", "")))
    for h in hs:
        r = resting(h, slug)
        print(f"H {h['id']} · " + (f"resting until {r:%d %b}" if r else f"free · used {len(h.get('used') or [])}×") +
              f" · “{h['text']}”" + (f" · note: {h['note']}" if h.get("note") else ""))
    print(f"HEADLINES {len(hs)} ({sum(1 for h in hs if not resting(h, slug))} free) — the editor's own lines: take one only when it "
          "fits this story, as it is or bent to it; never a resting one")


def use(hid, slug):
    hs = headlines()
    for h in hs:
        if h["id"] == hid:
            if not any(u.get("slug") == slug for u in h.setdefault("used", [])):
                h["used"].append({"slug": slug, "at": now_ist().isoformat(timespec="seconds")})
                _save_headlines(hs)
            print(f"USED {hid} on {slug}")
            return
    sys.exit(f"no headline {hid}")


def settle(slug, text):
    """carousel.py: record every saved headline the post carries (≥ 4 shared words, ≥ 2 of them content words, or the whole line)"""
    ws, got = grams(words(text), RUN), []
    for h in headlines():
        hw = words(h["text"])
        hit = (len(hw) < RUN and " ".join(hw) in " ".join(words(text))) or any(
            sum(1 for x in g if x not in STOP and not x.isdigit()) >= RUN_CONTENT for g in ws & grams(hw, RUN))
        if hit:
            use(h["id"], slug)
            got.append(h["id"])
    return got


def ocr(ids=None):
    try:
        import pytesseract
        from PIL import Image
        pytesseract.get_tesseract_version()
    except Exception:
        raise RuntimeError("OCR unavailable — install it: apt-get install -y tesseract-ocr && pip install pytesseract")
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
    ap.add_argument("cmd", choices=["pending", "ocr", "mark", "check", "synth-check", "rotate", "status", "headlines", "use"])
    ap.add_argument("args", nargs="*")
    ap.add_argument("--card")
    ap.add_argument("--slug")
    ap.add_argument("--days", type=int, default=ROTATE_DAYS)
    a = ap.parse_args()
    if a.cmd == "pending":
        p = [j for j in items(False) if j.get("status") != "studied"]
        for j in p:
            print(f"PENDING {j['id']} · {j.get('kind', '?')} · {j.get('name', '')} · {len(j.get('images') or [])} page(s) · "
                  f"text {'yes' if (TEXT / (j['id'] + '.txt')).exists() else 'no — run ocr'}" + (f" · note: {j['note']}" if j.get("note") else ""))
        print(f"PENDING {len(p)}")
    elif a.cmd == "ocr":
        try:
            ocr(a.args or None)
        except RuntimeError as e:
            sys.exit(str(e))
    elif a.cmd == "headlines":
        offer(a.slug)
    elif a.cmd == "use":
        use(a.args[0], a.args[1])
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
