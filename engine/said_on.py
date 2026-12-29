#!/usr/bin/env python3
"""engine/said_on.py — the day something was said, not the day it was printed.

"The ministry told Parliament on 29 December" stood in four facts and a slide of evening-2026-12-29-v3; the article of Tuesday the 29th says
"on Monday": the fact worker had taken the article's own date. Where every weekday a source ties to saying or publishing is one and the same, and is not the day
the article came out, the day is known, and code puts it right in the facts and in what was written from them. Switch 33_attribution (off).

    python3 engine/said_on.py <slug>        what would change; --write changes it"""
import hashlib
import json
import re
import sys
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))
DAYS = ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday")
MONTHS = ("January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December")
SAY = r"(?:said|told|informed|says|released|presented|announced|reported|tabled|published|stated|replied|reply|showed|data|report)"


def day_said(article):
    """→ (the article's date, the day its speaker spoke) when they differ and the article leaves no doubt, else None"""
    out = re.search(r"(?m)^(?:Published: )?(\d{4})-(\d\d)-(\d\d)T", article)
    if not out:
        return None
    printed = date(*map(int, out.groups()))
    if re.search(rf"(?i)\b{SAY}\b[^.]{{0,120}}\b(?:today|earlier in the day)\b", article):
        return None
    said = {m[1] for m in re.finditer(rf"\b{SAY}\b[^.]{{0,160}}?\bon ({'|'.join(DAYS)})\b", article)} | \
           {m[1] for m in re.finditer(rf"\b[Oo]n ({'|'.join(DAYS)})\b[^.]{{0,80}}?\b{SAY}\b", article)}
    if len(said) != 1:
        return None
    back = (printed.weekday() - DAYS.index(said.pop())) % 7
    return (printed, printed - timedelta(days=back)) if 0 < back < 5 else None      # "on Friday" in a Friday article is that day; further back is a guess


def right(text, printed, spoke):
    """the printed day → the day it was said, only in a sentence that says somebody said it"""
    was = rf"\b0?{printed.day} {MONTHS[printed.month - 1]}\b"
    return re.sub(r"[^.|]+", lambda m: re.sub(was, f"{spoke.day} {MONTHS[spoke.month - 1]}", m[0]) if re.search(rf"\b{SAY}\b", m[0]) else m[0], text)


def walk(x, fix):
    return {k: walk(v, fix) for k, v in x.items()} if isinstance(x, dict) else [walk(v, fix) for v in x] if isinstance(x, list) else fix(x) if isinstance(x, str) else x


def settle(slug, write=True, root=None):
    """→ [what was put right] in facts.json, notes.md, facts.md and carousel.json. Only a post with one source day: with two articles of different days a fact
    would have to say which one it is from"""
    d = Path(root or ROOT) / "studio/carousels" / slug
    days = {day_said(f.read_text()) for f in sorted((d / "sources").glob("S*.md"))}
    if len(days) != 1 or None in days or not days:
        return []
    printed, spoke = days.pop()
    fix, done = (lambda t: right(t, printed, spoke)), []
    was = hashlib.sha256((d / "facts.json").read_bytes()).hexdigest() if (d / "facts.json").is_file() else ""
    for name in ("facts.json", "carousel.json", "notes.md", "facts.md"):
        f = d / name
        if not f.is_file():
            continue
        old = f.read_text()
        new = json.dumps(walk(json.loads(old), fix), indent=2, ensure_ascii=False) + "\n" if name.endswith(".json") else "\n".join(fix(x) for x in old.split("\n"))
        if new != old and (not name.endswith(".json") or json.loads(new) != json.loads(old)):
            done.append(f"{name}: {printed:%-d %B} → {spoke:%-d %B} where somebody said it")
            if write:
                f.write_text(new)
    if write and was and done:          # the plan was made from these facts and is put right with them: it is not bought again for our own correction
        now = hashlib.sha256((d / "facts.json").read_bytes()).hexdigest()
        for f in d.glob(".produce-*.json"):
            if was in (t := f.read_text()):
                f.write_text(t.replace(was, now))
    return done


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    print("\n".join(settle(sys.argv[1], "--write" in sys.argv)) or "nothing to put right")
