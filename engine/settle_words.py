#!/usr/bin/env python3
"""Findings on the slide words that name their own remedy, put right by code before the writer is asked again.

Six saved writing sessions, played again (carousel_replay.py, 2026-12-24), asked DeepSeek for: the bracket of a term whose plain words the
finding itself gave; "according to CME FedWatch", an abbreviation nobody needs; a kicker of another story; and a figure that stood in the
plan's fixed headline and again in its fixed dek, which the writer may not touch (E-231). slide_build.plan calls settle() after every answer.
A change stays only when it opens no new finding."""
import re

TERM = re.compile(r"^“(.+?)” is never explained: add “(.+?)” in the sentence that uses it")
ABBREVIATION = re.compile(r"^“([A-Z]{3,6})” is an abbreviation nobody explains")
KICKER = re.compile(r"^kicker “.+?” belongs to another story")
BODY = {"para": "copy", "bullets": "bullets", "numbered": "items"}


def cells(s):
    """the lines of a slide code may add to or cut: (box, key), the body before the dek"""
    body = s.get(BODY.get(s.get("block"), ""))
    return [(body, i) for i, x in enumerate(body) if isinstance(x, str)] * isinstance(body, list) + ([(s, "dek")] if isinstance(s.get("dek"), str) else [])


def bracket(s, term, plain):
    """"Brent rose" → "Brent (the world oil price) rose", at the first place that takes it"""
    import clear_copy
    for box, key in cells(s):
        hit = clear_copy.find(term, box[key])
        if hit and not box[key].startswith("GIFT Nifty"):
            end = hit.end() + len(re.match(r"(?: (?:crude|oil|futures|index)\b)*", box[key][hit.end():])[0])      # "Brent crude (…)"
            yield box, key, f"{box[key][:end]} ({plain}){box[key][end:]}"


def unsourced(s, ab):
    """"… stand at 85%, according to CME FedWatch." → "… stand at 85%." """
    says = re.compile(rf",?\s+(?:according to|as per|per)\s+(?:the\s+)?(?:[A-Z][\w&]*\s+)*{ab}\b(?:\s+[A-Z][\w&]*)*(?=\s*(?:[.,;]|$))")
    for box, key in cells(s):
        if says.search(box[key]):
            yield box, key, says.sub("", box[key])


def own_kicker(s):
    """the names a slide's headline opens on: "Advanced Micro Devices falls 8%" → "Advanced Micro Devices" """
    m = re.match(r"(?:[A-Z][\w&.-]*(?:['’]s)?\s+){1,4}", str(s.get("heading") or "") + " ")
    if m:
        yield s, "kicker", re.sub(r"['’]s$", "", m[0].strip())


def once(s):
    """a figure of the fixed headline that stands in the fixed dek too leaves the dek, with the words that hang on it"""
    import slide_build
    locked = s.get("lockedCopy") or {}
    if locked.get("heading") and locked.get("dek") and s.get("dek"):
        probe = {"heading": s.get("heading"), "block": "para", "copy": [s["dek"]]}
        if slide_build.heading_echo(probe) and probe.get("copy") and probe["copy"][0] != s["dek"]:
            yield s, "dek", probe["copy"][0]


def settle(spec, nums, found):
    """found(n) → slide n's findings, the ones that stop the stage and the ones that only steer. → [what changed]"""
    out = []
    for n in nums:
        s = spec["slides"][n - 1]
        for say in found(n):
            if m := TERM.match(say):
                tries, what = bracket(s, m[1], m[2]), f"{m[1]} explained in a bracket"
            elif m := ABBREVIATION.match(say):
                tries, what = unsourced(s, m[1]), f"the source line with {m[1]} left out"
            elif KICKER.match(say):
                tries, what = own_kicker(s), "a kicker of its own story"
            elif "appears in both" in say:
                tries, what = once(s), "a figure told once"
            else:
                continue
            before = set(found(n))
            if say not in before:                                           # an earlier change settled it
                continue
            for box, key, new in tries:
                was, box[key] = box[key], new
                now = set(found(n))
                if say in now or now - before:
                    box[key] = was
                    continue
                if key == "dek" and (s.get("lockedCopy") or {}).get("dek") == was:
                    s["lockedCopy"]["dek"] = new
                out.append(f"slide {n}: {what}")
                break
    return out
