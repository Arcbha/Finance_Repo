"""engine/concept_check.py — remarks on a creative answer before its pictures are bought: what a picture claims, how unlike the two
covers are, and what the saved artwork really lent.

ADVISORY, NO CALLER, NO MODEL. It never refuses an answer: a remark is for the review that already reads the post.
"""
import re

# a picture that shows one of these says it happened. Karur Vysya Bank, 28 December 2026: a customer walking in "shows access
# returning", and the only fact that said so was held
DONE = {"return": "return|normal", "restor": "restor|normal", "reopen": "reopen|normal", "resum": "resum", "recover": "recover",
        "approv": "approv", "complet(?!ely)": "complet", "walks through": "return|restor|reopen|resum|normal", "arriv": "arriv", "in force": "in force|took effect"}
REAL = re.compile(r"\b(photo\w*|documentary|archive\b|archive-style|newsreel)\b", re.I)
NAMED = re.compile(r"\b(?:NSE|BSE|RBI|SEBI|Parliament|Commission|[A-Z][a-z]+ (?:Bank|Exchange|Airport|Court|Ministry))(?:'s|’s)? (?:building|headquarters|office|hall|tower|branch|chamber|floor)\b")
LENT = ("concept", "composition", "technique", "detail")


def claims(text, facts):
    """outcomes a picture shows that no confirmed fact holds"""
    held = " ".join(f.get("text") or "" for f in facts if f.get("status") == "OK").lower()
    return [f"the picture shows ‘{m[0].lower()}’; no confirmed fact says it happened" for key, needs in DONE.items()
            if (m := re.search(rf"\b{key}\w*", text, re.I)) and not re.search(rf"\b(?:{needs})", held)
            and not re.search(r"\b(?:not|no|yet|still|pending|before|would|until)\b[^.;]{0,40}$", text[:m.start()], re.I)]


def real_place(text):
    """a made picture that would pass for a photograph of a real, named place"""
    m = NAMED.search(text)
    return [f"{m[0]}: a real place in a photographic look; draw, build or engrave it"] if m and REAL.search(text) else []


def arrangement(o):
    """how a cover is laid out, from the answer's own boxes and words"""
    c = o.get("claim") or {}
    lines = c.get("lines") or [c.get("text") or ""]
    end = (c.get("y") or 0) + len(lines) * (c.get("size") or 96)
    lang = (o.get("coverTest") or {}).get("language") or {}
    medium = next((k for k, words in (("collage", "collage|cut-?paper"), ("engraving", "engrav|print|riso|woodcut"), ("3D", "3d|render|model"), ("craft", "craft|clay|stitch|origami"),
                                      ("photograph", "photo"), ("illustration", "illustrat|paint|gouache|anime|cel")) if re.search(words, lang.get("medium") or "", re.I)), "other")
    return {"words": "column" if (c.get("w") or 984) <= 700 else "above" if end <= 675 else "below", "type": "hero" if (c.get("size") or 96) >= 118 else "standard",
            "view": lang.get("view") or "", "medium": medium}


def alike(a, b):
    """the two covers should differ in at least two of: where the words stand, the size of the type, the view, the medium"""
    x, y = arrangement(a), arrangement(b)
    differ = [k for k in x if x[k] != y[k] and x[k] and y[k]]
    return [] if len(differ) >= 2 else [f"the two covers differ only in {differ[0] if differ else 'subject'}"]


def lent(o):
    """what the saved picture lent, as the answer says it: only a concept, a composition or a technique counts as influence"""
    how = ((o.get("coverTest") or {}).get("artwork") or {}).get("taste", {}).get("how") or []
    how = [h for h in ([how] if isinstance(how, str) else how) if h in LENT]
    return {"counts": bool(set(how) - {"detail"}), "how": how}
