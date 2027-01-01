#!/usr/bin/env python3
"""engine/reading_room.py — can the last reading still be paid for, both halves, at the most it can cost? Asked before its first half leaves (E-726).

The review is two requests. On a guarded machine (engine/spend_guard.py) each was held against the balance by itself, so the blind half could be paid for and the half with the
facts refused. Here both are added up at their hard bound first: every byte a token, every picture at its size, the shortest answer worth having. Nothing is estimated and no
provider is asked. When it doesn't fit, what is optional goes first (the list of names earlier posts' elements go by: the engine matches plain words to them anyway); when it still
doesn't, nothing is sent at all. Off on a machine without limits.

    python3 engine/reading_room.py <slug>      the room a post's last reading needs, for "reading" in the limits file"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))
NAMES = re.compile(r"Use these names when it is the same element: [^\n]*\n")
AROUND = 1_500          # the system line and the request's own frame, in bytes


def pictures(m, root):
    from PIL import Image
    import claude_gate
    import math
    total = 0
    for im in m.get("images") or []:
        p = Path(im["path"])
        with Image.open(p if p.is_absolute() else Path(root) / p) as x:
            total += min(claude_gate.PICTURE, math.ceil(x.width / 28) * math.ceil(x.height / 28)) + 60          # its label and its place in the message
    return total


def need(messages, root=None):
    """the most the whole reading can cost → tokens"""
    import claude_gate
    import spend_guard
    total = before = 0
    for m in messages:
        size = len(json.dumps(m["text"], ensure_ascii=False).encode()) + pictures(m, root or ROOT)
        said = claude_gate.LEAST if before else 0          # the first answer travels on, in the same talk or at the end of a new one
        before = size + said + (0 if m.get("fresh") else before)
        total += before + AROUND + spend_guard.EXTRA + claude_gate.LEAST
    return total


def lean(messages):
    """without what the reading can do without"""
    return [{**m, "text": NAMES.sub("", m["text"])} for m in messages]


def fit(messages, root=None):
    """→ the messages to send. Stop when not even the lean reading fits: then neither half is sent"""
    import spend_guard
    lim = spend_guard.limits(root)
    if lim is None:
        return messages
    with spend_guard.held(root, lim) as (rows, _):
        room = lim["tokens"] - spend_guard.used(rows)["tokens"]
    if need(messages, root) <= room:
        return messages
    small = lean(messages)
    if (n := need(small, root)) <= room:
        return small
    raise spend_guard.Stop(f"The last reading is not started: both halves may take {n:,} tokens and {max(0, room):,} are left for this post")


def main(argv):
    if len(argv) != 2:
        sys.exit(__doc__)
    import cold_read
    got = cold_read.inline_messages(argv[1], True)
    print(f"{argv[1]}: {need(got):,} tokens at the most, {need(lean(got)):,} without the list of names")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
