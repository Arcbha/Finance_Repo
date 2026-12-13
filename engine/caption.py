#!/usr/bin/env python3
"""Instagram caption for a post (editor 2026-12-13: "remove the source context images etc. Just good nice caption first sentence
intriguing the viewer").

The caption is words for the reader only: an intriguing first sentence (it shows before Instagram's "more", ~125 chars), then the
story in plain lines, the save/share nudge, the one-line education disclaimer. Never in it: news sources, image or artwork credits,
licence notes, file paths, links, production notes. Credits stay recorded in poster.json / notes.md, off the post.
  python3 engine/caption.py check <caption.txt | carousel.json | poster.json>
"""
import json
import re
import sys
from pathlib import Path

HOOK_MAX = 125
JUNK = re.compile(
    r"(^|\b)(photo|image|picture|artwork|art|illustration|statue|cover art|credit|credits|courtesy|source|sources|via|licen[cs]e|"
    r"copyright|©|getty|reuters|shutterstock|wikimedia|commons|unsplash|editor'?s supplied|supplied image)\b\s*[:/(—-]"
    r"|https?://|www\.|studio/|editor-assets|\.(webp|jpe?g|png|mp4|json)\b|artist'?s mark|licences? held", re.I)
LABEL = re.compile(r"^[^.?!]{2,45}:\s")          # "SAIL offer for sale: …" reads as a filing label, not a hook


def clean(text):
    """drop credit/source/path sentences (a credit can sit inside a story line) and stray one-character lines (the 2026-12-12 caption
    came out a letter per line)"""
    out = []
    for line in str(text or "").splitlines():
        s = line.strip()
        if s and (len(s) == 1 or (len(s) == 2 and not re.match(r"^[#\w]{2}$", s))):
            continue
        if JUNK.search(s):
            s = " ".join(x for x in re.split(r"(?<=[.?!])\s+", s) if not JUNK.search(x)).strip()
            if not s:
                continue
            line = s
        out.append(line.rstrip())
    return re.sub(r"\n{3,}", "\n\n", "\n".join(out)).strip()


def first_sentence(text):
    first = next((l.strip() for l in str(text or "").splitlines() if l.strip()), "")
    m = re.match(r"(.+?[.?!])(\s|$)", first)
    return m.group(1) if m else first


def problems(text):
    t = str(text or "").strip()
    if not t:
        return ["no caption"]
    probs = []
    junk = [l.strip()[:60] for l in t.splitlines() if l.strip() and JUNK.search(l)]
    if junk:
        probs.append("source/credit/path lines (never in the caption): " + " | ".join(junk[:3]))
    if sum(1 for l in t.splitlines() if len(l.strip()) == 1) >= 3:
        probs.append("one-character lines (a string was joined letter by letter)")
    hook = first_sentence(t)
    if len(hook) > HOOK_MAX:
        probs.append(f"first sentence {len(hook)} chars — the hook must land before Instagram's \"more\" (≤ {HOOK_MAX})")
    if not re.search(r"[.?!]$", hook):
        probs.append("first line is not a sentence (end it with . ? or !)")
    if LABEL.match(hook):
        probs.append(f"first sentence opens like a label (\"{hook[:40]}…\"): open with the tension, not \"Topic: facts\"")
    return probs


def main(argv):
    if len(argv) != 3 or argv[1] != "check":
        sys.exit(__doc__)
    p = Path(argv[2])
    text = json.loads(p.read_text()).get("caption", "") if p.suffix == ".json" else p.read_text()
    probs = problems(text)
    print("✓ caption: " + first_sentence(text) if not probs else "✗ " + "; ".join(probs))
    return 1 if probs else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
