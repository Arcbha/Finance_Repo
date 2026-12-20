"""json_mend.py — a model's JSON answer with brace slips mended locally, so a whole answer is not lost to one missing "}"
(C4 bench 2026-12-20: a full Opus creative answer nested `motion` in `coverTest` and closed one brace short; the text repair
call that followed returned a 400-character stub). Structure only: never a word or a value is changed."""
import json
import re


def open_stack(s, end):
    """the containers still open at s[:end] ("{" / "["), strings skipped"""
    stack, ins, esc = [], False, False
    for ch in s[:end]:
        if ins:
            esc, ins = (False, ins) if esc else (ch == "\\", ch != '"')
            continue
        if ch == '"':
            ins = True
        elif ch in "{[":
            stack.append(ch)
        elif ch in "}]" and stack:
            stack.pop()
    return stack


def mend(text, tries=12):
    """a JSON object with brace slips repaired locally: an object or list closed one short (before ",{" , "]" or the end), a
    stray closer, trailing text. Structure only — never a word or a value. → the object, or None"""
    i = (text or "").find("{")
    if i < 0:
        return None
    s = re.sub(r"\s*```\s*$", "", text[i:].strip())
    for _ in range(tries):
        try:
            return json.loads(s)
        except json.JSONDecodeError as e:
            p, msg = e.pos, e.msg
            if msg.startswith("Extra data"):
                s = s[:p]
                continue
            st = open_stack(s, p)
            want = {"{": "}", "[": "]"}.get(st[-1]) if st else None
            nxt = s[p:p + 1]
            before = s[:p].rstrip()
            if msg.startswith("Expecting property name") and before.endswith(",") and nxt == "{" and want == "}":
                k = len(before) - 1
                s = s[:k] + "}" + s[k:]                  # an object closed one brace short: close it before the comma
            elif nxt in "}]" and want and nxt != want:
                s = s[:p] + want + s[p:]                 # "]" while an object is open: close the object first
            elif nxt in "}]" and not st:
                s = s[:p] + s[p + 1:]                    # a closer with nothing open
            elif p >= len(s.rstrip()) and want:
                s = s.rstrip() + want                    # cut off at the end
            else:
                return None
    return None
