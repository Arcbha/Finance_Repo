#!/usr/bin/env python3
"""engine/cover_build.py — the engine builds the cover options from the poster-artist's spec (editor 2026-12-18, Phase 4;
switch economics.budget.phases "4_cover_build", off until its measured report).

Why: on premarket-2026-12-18 the cover cost 614 DeepSeek worker turns (cover-options 316, cover-finish 57, fix-cover 241 that
still failed) — about $0.36 of the post's $0.77 — rebuilding by hand a page that is a picture, a date label, a claim and a dek.
The poster-artist (Opus) already decides every one of those in its one strategy call (cover-strategy.md: framing in px, type,
the Seedream prompt). Here it writes them once as data; the engine buys the pictures, sets the type, keeps the words off busy
art and renders the options. No DeepSeek call at all.

  studio/posters/<slug>-cover/cover-spec.json   (written by the poster-artist with its strategy)
  {"options": [{"id": "a", "kind": "same-art", "title": "…", "idea": "…", "beats": "…", "alt": "…",
                "art": {"prompt": "…", "ref": ["studio/editor-assets/…"], "size": "1280x1600", "position": "50% 0%"},
                         # or "src": an existing picture (the editor's art, upscaled) — no Seedream call
                "label": {"text": "18 December · Open", "x": 60, "y": 150, "size": 28},
                "claim": {"lines": ["Chips", "surged.", "Nifty", "may *rise*."], "x": 60, "y": 222, "w": 430, "size": 96,
                          "ink": "type", "emph": "loss"},
                "dek":   {"lines": ["Micron's outlook", "fell short."], "x": 60, "y": 960, "w": 400, "size": 44, "ink": "type"}},
               {"id": "c", "kind": "wild", …}],
   "chosen": "a", "why": "…"}
  Inks are color.json token NAMES (type, type_soft, loss, accent_text …), never hexes: the colorist's gate holds.

  python3 engine/cover_build.py check <slug>      the spec alone (zones, words, inks, label), no AI, no images
  python3 engine/cover_build.py preflight <slug>  the type set in a browser with its fonts (no picture bought: the editor's
                                                  picture if given, else a flat neutral stand-in) — overflow, frame, overlap
  python3 engine/cover_build.py options <slug>    pictures (Seedream, only those missing) → concepts/<id>.html → poster.py concepts
  python3 engine/cover_build.py finish <slug> [a|c]   the chosen option → poster.html → poster.py render
"""
import argparse
import html
import json
import math
import re
import shutil
import subprocess
import sys
import textwrap
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))

W, H, BAND, FOOT, SIDE = 1080, 1350, 124, 92, 54       # SIDE: poster.GRID_EDGE, the profile grid's crop
CLAIM_WORDS, CLAIM_MIN_PX, DEK_WORDS = 9, 80, 26      # 9: the claim becomes slide 1's title (edition.copy_errors)
KINDS = ("same-art", "wild")
DATE_LABEL = re.compile(r"^\d{1,2} (January|February|March|April|May|June|July|August|September|October|November|December) · (Open|Close)$")
BUSY = 0.075          # luminance spread (std, 0–1) above which a text box needs a plate: text never over busy art
EDGE, EDGES = 20, 0.004   # a pixel on a hard edge (0–255) and the share of them that means art runs under the words
HEX = re.compile(r"#[0-9A-Fa-f]{6}\b")


def folder(slug):
    return ROOT / "studio/posters" / (slug if slug.endswith("-cover") else f"{slug}-cover")


def post_slug(slug):
    return slug.removesuffix("-cover")


def load(slug):
    d = folder(slug)
    spec = json.loads((d / "cover-spec.json").read_text())
    short_dek(spec)
    only_what_happened(spec)
    target_once(spec)
    right_spans(spec, d.name)
    in_grid(spec)
    return d, spec, json.loads((d / "color.json").read_text())


def in_grid(spec):
    """text boxes end inside the profile grid's crop (gate "Grid crop"): a box from 60 with a width of 972 ended at 1032, and the
    render refused it after both pictures were bought (premarket-2026-12-23-v9, 2026-12-23). → [option ids changed]"""
    done = []
    for o in (spec or {}).get("options") or []:
        for k in ("label", "claim", "dek"):
            b = o.get(k)
            if not isinstance(b, dict) or not isinstance(b.get("x"), (int, float)):
                continue
            was = (b["x"], b.get("w"))
            b["x"] = max(b["x"], SIDE)
            if isinstance(b.get("w"), (int, float)):
                b["w"] = min(b["w"], W - SIDE - b["x"])
            if was != (b["x"], b.get("w")):
                done.append(o.get("id"))
    return sorted(set(done), key=str)


def short_dek(spec):
    """a dek of three short sentences becomes two, the last joined with a semicolon: the render refuses more than two (gate
    "Headline + dek"), and test 15's paid answer had three. No call, no new word. → [option ids changed]"""
    import grammar
    done = []
    for o in (spec or {}).get("options") or []:
        lines = (o.get("dek") or {}).get("lines") if isinstance(o.get("dek"), dict) else None
        if not isinstance(lines, list) or not all(isinstance(x, str) for x in lines):
            continue
        text = "\n".join(lines)
        ends = list(re.finditer(r"\.(?=\s+\S)", text))
        if len(ends) == grammar.DEK_SENTS and not re.search(r"[!?]\s", text):        # exactly one sentence too many
            i = ends[-1].start()
            o["dek"]["lines"] = (text[:i] + ";" + text[i + 1:]).split("\n")
            done.append(o.get("id"))
    return done


def only_what_happened(spec):
    """a dek sentence that tells what did not happen is left out when the rest of the dek stands alone: "Cheaper crude did not stop the
    slip." was refused by the render (gate "Say what happened") after both covers and six slide pictures, and the repair had no words for it
    (evening-2026-12-24-v4, E-490). → [option ids changed]"""
    from carousel import NEG
    done = []
    for o in (spec or {}).get("options") or []:
        lines = (o.get("dek") or {}).get("lines") if isinstance(o.get("dek"), dict) else None
        if not isinstance(lines, list) or not all(isinstance(x, str) for x in lines) or not NEG.search(" ".join(lines)):
            continue
        said = re.split(r"(?<=[.!?])\s+", " ".join(lines).strip())
        keep = [x for x in said if not NEG.search(x)]
        if not keep or len(" ".join(keep).split()) < 5 or keep[0] != said[0]:         # what follows may lean on the sentence before it
            continue
        n = len(" ".join(keep))
        out, at = [], 0
        for line in lines:                                                          # the lines keep their breaks
            if at >= n:
                break
            out.append(line[:n - at])
            at += len(line) + 1
        if " ".join(out).strip() != " ".join(keep):
            out = keep
        o["dek"]["lines"] = out
        done.append(o.get("id"))
    return done


def told_negatives(o):
    """the option's headline or dek still says what did not happen: asked again before a picture is bought, not at the render"""
    from carousel import NEG
    out = []
    for k in ("claim", "dek"):
        text = " ".join(str(x) for x in (o.get(k) or {}).get("lines") or []).replace("*", "")
        if NEG.search(text):
            out.append(f"{o.get('id')}: the cover {'headline' if k == 'claim' else 'dek'} \"{text}\" says what did not happen: say what happened, from a cited fact")
    return out


CLAUSE = re.compile(r",(\s)(while|and|but)(\s)(?=(?:(?:the|its|their|a|an|this|these)\s)?([A-Za-z][\w'’&-]*))")


def two_breaths(spec):
    """"A longer trade truce helped US shares, while markets largely expect a quarter-point rate hike in January." is one word over a
    sentence's limit, and it was the last call allowed (evening-2026-12-27-v6, E-612). Two whole clauses are told as two sentences: only
    where each side has five words or more and the joint is "while", or "and"/"but" before a named subject. → [option ids changed]"""
    import grammar
    done = []
    for o in (spec or {}).get("options") or []:
        lines = (o.get("dek") or {}).get("lines") if isinstance(o.get("dek"), dict) else None
        if not isinstance(lines, list) or not all(isinstance(x, str) for x in lines):
            continue
        text = "\n".join(lines)
        if len(re.split(r"(?<=[.!?])\s+", text.strip())) != 1 or len(text.split()) <= grammar.DEK_SENT_WORDS:
            continue
        m = next((m for m in CLAUSE.finditer(text) if len(text[:m.start()].split()) >= 5 and len(text[m.end():].split()) >= 5
                  and (m[2] == "while" and not m[4].endswith("ing") or m[2] != "while" and re.match(r"(?:the|its|their|an?|this|these)\s|[A-Z]", text[m.end():]))), None)
        if not m:
            continue
        gap = "\n" if "\n" in (m[1], m[3]) else " "
        rest = text[m.end():]
        new = text[:m.start()] + "." + gap + ("But " + rest if m[2] == "but" else rest[0].upper() + rest[1:])
        if max(len(x.split()) for x in re.split(r"(?<=[.!?])\s+", new)) <= grammar.DEK_SENT_WORDS:
            o["dek"]["lines"] = new.split("\n")
            done.append(o.get("id"))
    return done


def fed_named(spec):
    """"what markets expect the Fed to do" on the cover alone: the audit wants the Fed explained where it is first used, and the cover is that place
    (E-715). The dek says "the US central bank" when nothing else on the cover does and its sentence keeps its length. → [option ids changed]"""
    import grammar
    done = []
    for o in (spec or {}).get("options") or []:
        dek, claim = o.get("dek") if isinstance(o, dict) else None, o.get("claim") if isinstance(o, dict) else None
        lines = dek.get("lines") if isinstance(dek, dict) else None
        if not isinstance(lines, list) or not all(isinstance(x, str) for x in lines):
            continue
        text = "\n".join(lines)
        if re.search(r"(?i)central bank", text + " ".join(map(str, (claim or {}).get("lines") or []) if isinstance(claim, dict) else [])):
            continue
        new = re.sub(r"(?i)\bthe (US )?(?:Fed|Federal Reserve)\b", lambda m: ("The" if m[0][0] == "T" else "the") + " US central bank", text, count=1)
        if new != text and max(len(x.split()) for x in re.split(r"(?<=[.!?])\s+", new)) <= grammar.DEK_SENT_WORDS and words([new]) <= DEK_WORDS:
            dek["lines"] = new.split("\n")
            done.append(o.get("id"))
    return done


ROW = re.compile(r"(\d+)(\*?) (years?|months|weeks|days|quarters|sessions)(\*?)(\s+)in a row\b")


def undefined(spec):
    """a dek's own "Customs duty is a tax on goods." goes where another sentence stays: the audit refuses a textbook line on the cover after
    the pictures are bought (E-720). → [option ids changed]"""
    import editorial
    done, terms = [], editorial.glossary_terms()
    for o in (spec or {}).get("options") or []:
        b = o.get("dek")
        lines = b.get("lines") if isinstance(b, dict) else None
        if not isinstance(lines, list) or not all(isinstance(x, str) for x in lines):
            continue
        said = re.split(r"(?<=[.!?])\s+", " ".join(lines).strip())
        kept = [x for x in said if not editorial.definition_issues([(1, [x])], terms)]
        if kept and kept != said:
            b["lines"] = textwrap.wrap(" ".join(kept), max(map(len, lines)))
            done.append(o.get("id"))
    return done


def running(spec):
    """"Tata Consultancy Services paid dividends 10 years in a row" is one word over the cover's nine, in the last answer allowed
    (evening-2026-12-27-v4, E-712): "10 years running" says it in two words less. → [option ids changed]"""
    done = []
    for o in (spec or {}).get("options") or []:
        claim = o.get("claim")
        if not isinstance(claim, dict) or not isinstance(claim.get("lines"), list) or words(claim["lines"]) <= CLAIM_WORDS:
            continue
        text = "\n".join(map(str, claim["lines"]))
        new = ROW.sub(lambda m: f"{m[1]}{m[2]} {m[3]}{m[4]}{m[5]}running", text)
        if new != text:
            claim["lines"] = new.split("\n")
            done.append(o.get("id"))
    return done


def target_once(spec):
    """"still far above 2%" over "The US central bank wants 2%." prints one figure twice, and the render refuses that. The dek says
    whose figure it is, so the claim says "above target". Test 41 (premarket-2026-12-24-v2) stopped on it with both pictures bought
    (E-293). → [option ids changed]"""
    done = []
    for o in (spec or {}).get("options") or []:
        claim, dek = o.get("claim"), o.get("dek")
        if not all(isinstance(b, dict) and isinstance(b.get("lines"), list) and all(isinstance(x, str) for x in b["lines"]) for b in (claim, dek)):
            continue
        for m in re.finditer(r"\b(?:wants|target of|targets|goal of|aims for)\s+(\d+(?:\.\d+)?\s?%)", " ".join(dek["lines"]).replace("*", "")):
            text = "\n".join(claim["lines"])
            new = re.sub(rf"(?i)\b(above|below|over|under)(\s+\*?){re.escape(m[1])}(?=\W|$)", r"\1\2target", text)
            if new != text:
                claim["lines"] = new.split("\n")
                done.append(o.get("id"))
    return done


def fact_rows(slug):
    """the post's fact table as claims.py reads it, {} without one"""
    import slide_build
    s = post_slug(Path(slug).name)
    return slide_build.facts(s) if (ROOT / "studio/carousels" / s / "facts.json").is_file() else {}


def right_spans(spec, slug):
    """"down 33% since listing in June" for a fact that counts it over the year: said as the fact does, before a second call or a picture
    is paid for (E-320). → [option ids changed]"""
    import claims
    refs, done = [r.get("text") or "" for r in fact_rows(slug).values()], []
    for o in (spec or {}).get("options") or [] if refs else []:
        for b in (o.get("claim"), o.get("dek")):
            lines = b.get("lines") if isinstance(b, dict) else None
            if not isinstance(lines, list) or not all(isinstance(x, str) for x in lines):
                continue
            text = " ".join(lines)
            if (new := claims.right_span(text, refs)) != text:
                kept = [claims.LISTED.sub("this year", x) for x in lines]            # the line breaks stay when the words stood on one line
                b["lines"] = kept if " ".join(kept) == new else textwrap.wrap(new, max(map(len, lines)))
                done.append(o.get("id"))
    return done


def fact_words(o, slug):
    """what claims.py says of an option's words against the facts of the figures they print: before a picture is bought, not at the render"""
    import claims
    pack = fact_rows(slug)
    said = {k: " ".join(str(x) for x in (o.get(j) or {}).get("lines") or []).replace("*", "") for k, j in (("title", "claim"), ("dek", "dek"))}
    rows = [pack[x] for x in dict.fromkeys(cite_figures(o, slug)[0].values()) if x in pack]
    return claims.slide(said, rows, pack) + split_story(said["title"], said["dek"], cover_companies(slug))


def cover_companies(slug):
    try:
        spec = json.loads((ROOT / "studio/carousels" / post_slug(Path(slug).name) / "carousel.json").read_text())
    except (OSError, ValueError):
        return []
    return (spec.get("practical") or {}).get("companies") or []


def split_story(claim, dek, companies):
    """the headline is about one company and the line under it starts on another: "National Stock Exchange of India hits record ₹2,749"
    over "BSE Limited will cut share trading fees" was bought, filmed and reviewed twice, and the reader never joined them
    (evening-2026-12-18-v2, E-508) → [line]"""
    def named(text):
        found = set()
        for c in companies:
            brand = re.sub(r"(?i)\s+(?:ltd\.?|limited)$", "", c)
            letters = "".join(w[0] for w in brand.split() if w[0].isupper() and w not in ("India",))
            tries = [brand, brand.split()[0] if len(brand.split()[0]) > 3 else brand, *([letters] if len(letters) >= 3 else [])]
            if any(re.search(rf"\b{re.escape(t)}\b", text) for t in tries):
                found.add(brand)
        return found
    head, under = named(claim), named(re.split(r"(?<=[.!?])\s", dek.strip())[0])
    if head and under and not head & under:
        return [f"the headline is about {sorted(head)[0]} and the dek starts on {sorted(under)[0]}: tell one story, the dek explains the headline "
                "and names the same company"]
    return []


def cover_words(o):
    """what the carousel's own copy gates will say of this option once finish() makes its words slide 1's (the financial check on
    figures is cite_figures): found before a picture is bought"""
    import edition
    import editorial
    said = lambda b: " ".join(str(x) for x in (b or {}).get("lines") or []).replace("*", "").strip()  # noqa: E731
    claim, dek = said(o.get("claim")), said(o.get("dek"))
    lines = [str(x) for k in ("label", "claim", "dek") for b in [o.get(k) or {}] for x in b.get("lines") or [b.get("text")] if x]
    return [x.replace("slide 1: ", "") for x in edition.copy_errors(1, {"title": claim, "dek": dek, "fact": ""}) if "numbers outside" not in x] \
        + editorial.copy_issues(lines)                  # line by line, as poster.py reads the drawn cover (E-293)


def ink(color, name):
    """a color.json token by name → its hex (first of a list); None if the colorist never wrote it"""
    v = color.get(name)
    if isinstance(v, list):
        v = v[0] if v else None
    if isinstance(v, str) and HEX.fullmatch(v.strip()):
        return v.strip().upper()
    if name in ("black", "white"):
        return "#000000" if name == "black" else "#FFFFFF"
    return None


def words(lines):
    return len(re.findall(r"[\w₹$%.,'’+\-−]+", " ".join(lines).replace("*", "")))


def box(b, kind):
    """(x, y, w, h) of a text block: lines × size × line height"""
    size = int(b.get("size") or (28 if kind == "label" else 44))
    n = len(b.get("lines") or [b.get("text", "")])
    lh = 1.0 if kind == "claim" else 1.2
    longest = max((len(str(x).replace("*", "")) for x in (b.get("lines") or [b.get("text", "")])), default=0)
    # capitals are wider: "NSE: RICOAUTO" needed 220 px and got 211, wrapped, and would have bought a second Opus call (E-220)
    caps = max((sum(c.isupper() for c in str(t)) / max(1, len(str(t))) for t in b.get("lines") or [b.get("text") or ""]), default=0)
    w = int(b.get("w") or min(W - 2 * SIDE, round(longest * size * (0.58 + 0.12 * caps))))      # no width given: the text's own
    return int(b.get("x", 0)), int(b.get("y", 0)), w, int(n * size * lh)


def overlap(a, b):
    return a[0] < b[0] + b[2] and b[0] < a[0] + a[2] and a[1] < b[1] + b[3] and b[1] < a[1] + a[3]


def problems(spec, color, kind_of_post=""):
    out = []
    opts = spec.get("options") or []
    if sorted(o.get("kind") for o in opts) != sorted(KINDS):
        out.append(f"options {[o.get('kind') for o in opts]}: want one each of {', '.join(KINDS)} (COVER-PLAYBOOK §11)")
    for o in opts:
        oid = o.get("id", "?")
        art = o.get("art") or {}
        if not (art.get("src") or art.get("prompt")):
            out.append(f"{oid}: art needs a prompt (Seedream) or a src (the editor's picture)")
        if art.get("prompt") and re.search(r"\b(text|letters|words|logo|headline|caption)\b(?! *(?:free|less))", art["prompt"], re.I) \
                and not re.search(r"\bno (text|letters|words|logos?)\b", art["prompt"], re.I):
            out.append(f"{oid}: the picture must carry no letters — say \"no text, no letters, no logos\" in the prompt")
        claim, dek, label = o.get("claim") or {}, o.get("dek") or {}, o.get("label") or {}
        if not claim.get("lines"):
            out.append(f"{oid}: no claim lines")
        elif words(claim["lines"]) > CLAIM_WORDS:
            out.append(f"{oid}: claim {words(claim['lines'])} words (≤ {CLAIM_WORDS})")
        else:
            out += [f"{oid}: {x}" for x in cover_words(o)]
        if int(claim.get("size") or 0) < CLAIM_MIN_PX:
            out.append(f"{oid}: claim {claim.get('size')} px (≥ {CLAIM_MIN_PX}: huge type, COVER-PLAYBOOK)")
        if dek.get("lines") and words(dek["lines"]) > DEK_WORDS:
            out.append(f"{oid}: dek {words(dek['lines'])} words (≤ {DEK_WORDS})")
        if kind_of_post in ("premarket", "postmarket") and not DATE_LABEL.match(str(label.get("text", ""))):
            out.append(f"{oid}: date label {label.get('text')!r} — want \"<D Month> · Open|Close\"")
        boxes = []
        for kind, b in (("label", label), ("claim", claim), ("dek", dek)):
            if not (b.get("lines") or b.get("text")):
                continue
            x, y, w, h = box(b, kind)
            if y < BAND + 8 or y + h > H - FOOT or x < SIDE or x + w > W - SIDE:
                out.append(f"{oid}: {kind} box ({x},{y},{w}×{h}) leaves the safe frame (y {BAND + 8}–{H - FOOT}, x {SIDE}–{W - SIDE})")
            for name in (b.get("ink") or "type", b.get("emph")):
                if name and not ink(color, name):
                    out.append(f"{oid}: {kind} ink {name!r} is not a color.json token")
            for other_kind, ob in boxes:
                if overlap((x, y, w, h), ob):
                    out.append(f"{oid}: {kind} overlaps the {other_kind}")
            boxes.append((kind, (x, y, w, h)))
    if spec.get("chosen") not in [o.get("id") for o in opts]:
        out.append("chosen must name one option (the studio's pick, with why)")
    return out


def lum(rgb):
    r = [v / 255 for v in rgb]
    r = [v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4 for v in r]
    return 0.2126 * r[0] + 0.7152 * r[1] + 0.0722 * r[2]


def contrast_l(la, lb):
    a, b = max(la, lb), min(la, lb)
    return (a + 0.05) / (b + 0.05)


def placed(img_path, position="50% 50%"):
    """the picture as the page shows it: object-fit cover at `position`, 1080×1350"""
    from PIL import Image
    im = Image.open(img_path).convert("RGB")
    s = max(W / im.width, H / im.height)
    im = im.resize((max(W, round(im.width * s)), max(H, round(im.height * s))))
    px, py = (float(p.rstrip("%")) / 100 for p in (position.split() + ["50%"])[:2])
    left, top = round((im.width - W) * px), round((im.height - H) * py)
    return im.crop((left, top, left + W, top + H))


def ground_under(page, b, kind):
    """(dark, light, spread, edges) under a text box: 5th / 95th luminance percentile, the std, and the share of pixels on a
    hard edge — a thin antenna or outline crossing the words is art under text even when the box is mostly flat paper"""
    from PIL import ImageFilter
    x, y, w, h = box(b, kind)
    crop = page.crop((max(0, x - 8), max(0, y - 8), min(W, x + w + 8), min(H, y + h + 8)))
    region = crop.resize((64, 64))
    ls = sorted(lum(p) for p in (region.get_flattened_data() if hasattr(region, "get_flattened_data") else region.getdata()))
    mean = sum(ls) / len(ls)
    std = (sum((v - mean) ** 2 for v in ls) / len(ls)) ** 0.5
    g = crop.convert("L").filter(ImageFilter.GaussianBlur(1.5)).filter(ImageFilter.FIND_EDGES)   # blur: grain is not art
    g = g.crop((4, 4, g.width - 4, g.height - 4))                    # the filter's own border is not an edge
    hist = g.histogram()
    edges = sum(hist[EDGE:]) / max(1, sum(hist))
    return ls[len(ls) // 20], ls[-len(ls) // 20 - 1], std, edges


LIFT_GAPS = (32, 32)        # label → claim, claim → dek when the words move up (engine/spacing.py SCALE: 28 each, plus rounding)
SHIFT, SHIFT_STEP = 300, 12  # a picture moves down at most 22 % of the frame, and past CONTINUES only where its top goes on unbroken
CONTINUES, SEAM = 108, 0.12  # the strip that is always taken; the largest step in light, per 54 px column, that still reads as one ground
AIR = 40                    # calm ground kept under the last line: a subject that sways in the loop must not reach the words


def lowered(page, k):
    """the picture k px further down, the strip above it filled with its own top mirrored: what page() shows for art.shift"""
    from PIL import ImageOps
    out = page.copy()
    out.paste(page.crop((0, 0, W, H - k)), (0, k))
    out.paste(ImageOps.flip(page.crop((0, 0, W, k))), (0, 0))
    return out


def goes_on(page, k, taken=CONTINUES):
    """may the picture stand k px down: does the strip it is filled with (its own top, mirrored) read as more of the same ground? A plain
    sky or a chain that hangs from the edge does; a cloth's peak or a spring would show a second time, cut off, at the top of the cover"""
    if k <= taken:
        return True
    strip = page.crop((0, 0, W, k)).convert("L").resize((W // 54, max(1, k // 12)))
    px = strip.load()
    return all(abs(px[x, y] - px[x, 0]) <= SEAM * 255 for x in range(strip.width) for y in range(strip.height))


def standing(d, shown):
    """how far down this very picture stands on the page already built (px), or 0"""
    try:
        tag = next(x for x in re.findall(r"<img[^>]*>", (d / "poster.html").read_text()) if 'id="art"' in x and f'src="/{shown}"' in x)
        return int(re.search(r'style="top:(\d+)px', tag)[1])
    except (OSError, StopIteration, TypeError):
        return 0


def filmed_as_is(d, shown):
    """this very picture is on the page where it was placed, and its clip passed: moved now, the clip would no longer match (E-458)"""
    try:
        return json.loads((d / "loop.json").read_text()).get("ok") is True and not standing(d, shown) \
            and f'src="/{shown}"' in (d / "poster.html").read_text()
    except (OSError, ValueError, AttributeError):
        return False


def make_room(o, page):
    """words that run onto the subject move off it before a plate is laid over the picture. premarket-2026-12-23: the painter set the
    balloon a little higher than briefed, so the dek and its white box hid its top, and the cover animation was bought and refused
    ("the words sit over the moving part"). First the block moves up to the frame's edge, then the picture moves down where its top is
    plain. Nothing changes unless every block ends on calm ground. Where the picture stands on the finished page (art.shift, from
    standing()) comes first: the bought clip was filmed from that very frame, and new words that would do with 12 px less moved it, so the
    clip no longer matched and the clearer words were taken back (midday-2026-12-17-v2, E-343). With 108 px at most, 10 of 14 boxed covers
    of 17-25 December kept their boxes, and 3 of 4 clips filmed under a box were refused (E-458). → (the page as it will show, note or None)"""
    held = int((o.get("art") or {}).get("shift") or 0)
    if (o.get("art") or {}).get("stays"):
        return page, None
    if held:
        o["art"] = {k: v for k, v in o["art"].items() if k != "shift"}       # settled again below
    blocks = [k for k in ("label", "claim", "dek") if (o.get(k) or {}).get("lines") or (o.get(k) or {}).get("text")]

    def lines(k, y):
        """each printed line as a box of its own: the top of a balloon under one word is lost in the measure of the whole block"""
        said = o[k].get("lines") or [o[k]["text"]]
        step = box({**o[k], "y": y}, k)[3] / len(said)
        return [{**{x: v for x, v in o[k].items() if x not in ("lines", "w")}, "lines": [t], "y": round(y + i * step)} for i, t in enumerate(said)]

    def busy(at, pg):
        rows = [(k, b) for k in blocks for b in lines(k, at[k])]
        rows.append(("dek", {**rows[-1][1], "y": rows[-1][1]["y"] + AIR}))
        return any(g[2] > BUSY or g[3] > EDGES for g in (ground_under(pg, b, k) for k, b in rows))
    now = {k: o[k].get("y", 0) for k in blocks}
    if blocks != ["label", "claim", "dek"] or not now["label"] < now["claim"] < now["dek"] or not (held or busy(now, page)):
        return page, None
    ends = lambda k, y: y + box({**o[k], "y": y}, k)[3]  # noqa: E731
    up = {"label": BAND + 8}
    up["claim"] = min(now["claim"], ends("label", up["label"]) + LIFT_GAPS[0])
    up["dek"] = min(now["dek"], ends("claim", up["claim"]) + LIFT_GAPS[1])
    if now["label"] < up["label"]:
        return page, None
    for k in ([held] if held else []) + [k for k in range(0, SHIFT + 1, SHIFT_STEP) if k != held]:
        pg = lowered(page, k) if k else page
        if busy(up, pg) or not (k == held or goes_on(page, k)):
            continue
        for b in blocks:
            o[b]["y"] = up[b]
        if k:
            o["art"] = {**(o.get("art") or {}), "shift": k}
        return pg, f"{o.get('id')}: the words ran onto the subject → moved up" + (f", the picture {k} px down" if k else "")
    return page, None


def free_wordmark(o, page, pool, read):
    """a head or a hand under the wordmark leaves no ink that reads there. The render gate stopped the Sebi cover for that after seven
    slide pictures were bought, and no later stage could move the picture (midday-2026-12-25-v2, E-519). The words stay where they are and
    the picture goes down, only where its top goes on unbroken and every line keeps its calm ground → (page as it will show, note or None)"""
    from slide_fields import REGIONS
    x0, y0, x1, y1 = REGIONS["wm"]

    def seen(pg):
        small = pg.crop((x0, y0, x1, y1)).convert("RGB").resize((108, 21))
        tones = sorted(lum(small.getpixel((x, y))) for x in range(108) for y in range(21))
        return max((min(contrast_l(read(n), tones[len(tones) // 20]), contrast_l(read(n), tones[-len(tones) // 20 - 1])) for n in pool), default=9)

    if (o.get("art") or {}).get("stays") or (o.get("art") or {}).get("shift") or seen(page) >= 3:
        return page, None
    blocks = [k for k in ("label", "claim", "dek") if (o.get(k) or {}).get("lines") or (o.get(k) or {}).get("text")]
    calm = lambda pg: {k for k in blocks if (g := ground_under(pg, o[k], k))[2] <= BUSY and g[3] <= EDGES}  # noqa: E731
    was = calm(page)
    for k in range(SHIFT_STEP, SHIFT + 1, SHIFT_STEP):
        if not goes_on(page, k, 0):          # a head mirrored at the edge is worse than one near the wordmark
            break
        pg = lowered(page, k)
        if seen(pg) >= 4.5 and was <= calm(pg):
            o["art"] = {**(o.get("art") or {}), "shift": k}
            return pg, f"{o.get('id')}: the picture stood under the wordmark → {k} px down"
    return page, None


def settle(o, page, color):
    """per text block: keep the planned ink if it reads on the art under it; else the approved ink that reads; busy or no ink
    reads → a flat plate of the colorist's plate/base token behind it (text never over busy art, E-091)"""
    page, moved = make_room(o, page)
    notes = [moved] if moved else []
    pool = [n for n in ("type", "type_soft", "accent_text", "loss", "gain", "counter_hi", "plate", "base", "black", "white")
            if ink(color, n)]
    page, freed = free_wordmark(o, page, pool, lambda n: lum(tuple(int(ink(color, n)[i:i + 2], 16) for i in (1, 3, 5))))
    notes += [freed] if freed else []
    def inked():
        for kind in ("label", "claim", "dek"):
            b = o.get(kind) or {}
            if not (b.get("lines") or b.get("text")):
                continue
            size = int(b.get("size") or 28)
            need = 3.0 if size >= 48 else 4.5          # poster.py reads small type at 4.5:1
            dark, light, spread, edges = ground_under(page, b, kind)
            def reads(name):
                li = lum(tuple(int(ink(color, name)[i:i + 2], 16) for i in (1, 3, 5)))
                return min(contrast_l(li, dark), contrast_l(li, light))
            want = b.get("ink") or ("type_soft" if kind == "label" else "type")   # the ink page() renders it in
            if spread > BUSY or edges > EDGES:
                b["plate"] = "plate" if ink(color, "plate") else "base"
                notes.append(f"{o['id']} {kind}: art under the words (spread {spread:.2f}, edges {edges:.3f}) → {b['plate']} plate")
            elif reads(want) < need + (0.25 if size < 48 else 0):
                # small type a hair over the line passes on one machine and fails the pixel gate on another: 4.6:1 on
                # premarket-2026-12-23's date label stopped run 5 and passed in the same second look (E-155)
                best = "type" if reads(want) >= need and "type" in pool and reads("type") >= need + 0.7 else max(pool, key=reads)
                if reads(best) >= need:
                    notes.append(f"{o['id']} {kind}: {want} reads {reads(want):.1f}:1 on the art → {best} ({reads(best):.1f}:1)")
                    b["ink"] = best
                else:
                    b["plate"] = "plate" if ink(color, "plate") else "base"
                    notes.append(f"{o['id']} {kind}: no approved ink reads on the art → {b['plate']} plate")
            # the emphasised word is drawn in its own ink (md()): it must read too, or the gate fails the cover (premarket-2026-12-22
            # test 2: `accent_text` on fuchsia silk 2.9:1). A plate makes the ground the plate token, so measure on that.
            e = b.get("emph")
            if e and ink(color, e):
                if b.get("plate"):
                    pl = lum(tuple(int(ink(color, b["plate"])[i:i + 2], 16) for i in (1, 3, 5)))
                    dark = light = pl
                if reads(e) < need:
                    main = b.get("ink") or want
                    alt = [n for n in pool if n not in (main, b.get("plate")) and reads(n) >= need]
                    if alt:
                        best = max(alt, key=reads)
                        notes.append(f"{o['id']} {kind}: emphasis {e} reads {reads(e):.1f}:1 → {best} ({reads(best):.1f}:1)")
                        b["emph"] = best
                    else:
                        notes.append(f"{o['id']} {kind}: emphasis {e} reads {reads(e):.1f}:1 and no other approved ink does → bold only")
                        b["emph"] = None
            o[kind] = b
    light = lambda n: lum(tuple(int(ink(color, n)[i:i + 2], 16) for i in (1, 3, 5)))
    if ink(color, "type") and isinstance(got := step_in(o, page, light, first=True), str):
        notes.append(got)
    inked()
    got = step_in(o, page, light)
    if isinstance(got, list):
        for kind in got:
            o[kind]["plate"] = "plate" if ink(color, "plate") else "base"
            notes.append(f"{o['id']} {kind}: a word stands on the art → {o[kind]['plate']} plate")
        inked()                                    # the emphasis is read on the plate now
    elif got:
        notes.append(got)
    return notes


SIDESTEP, SIDESTEP_STEP = 84, 6     # how far the words may move in from the frame's edge, all of them together
FAINT = 0.2                 # share of a word's ground that may miss the contrast; editorial.py refuses the cover at a quarter


def set_width(b, kind):
    """how wide each line of a block sets, in the page's own type; an estimate where no font can be read"""
    from compose import text_px
    size, weight = int(b.get("size") or (28 if kind == "label" else 44)), {"label": 700, "claim": 800}.get(kind, 500)
    said = [str(x).replace("*", "") for x in b.get("lines") or [b["text"]]]
    return [round(text_px(x, size, weight, -0.03 if kind == "claim" else 0) or len(x) * size * 0.55) for x in said]


def faint_words(b, kind, light_of, dx=0):
    """the worst share of ground, word by word, on which this block's ink misses the render gate's contrast (editorial.contrast_issues).
    light_of: (the picture's light as an array, the ink's light)"""
    import numpy as np
    ground, ink_l = light_of
    x, y, _, h = box(b, kind)
    size, wide = int(b.get("size") or (28 if kind == "label" else 44)), set_width(b, kind)
    step, tile, least = h / len(wide), max(32, round(size * 1.5)), 3 if size >= 72 else 4.5
    worst = 0
    for i, width in enumerate(wide):
        end = min(W, x + dx + width)
        for left in range(x + dx, end, tile):
            if end - left < tile / 4 and left > x + dx:
                continue
            part = ground[round(y + i * step):round(y + (i + 1) * step), left:min(end, left + tile)]
            if part.size:
                worst = max(worst, float(((np.maximum(part, ink_l) + 0.05) / (np.minimum(part, ink_l) + 0.05) < least).mean()))
    return worst


def step_in(o, page, light, first=False):
    """one word on a leaf at the frame's edge is lost in the measure of its block: "to $700.87 billion" passed settle(), and the render gate
    stopped the post after both pictures were bought (evening-2026-12-27-v2, E-606). All the words move in together, as far as the lines
    fit → note; where no such place is clear → [the blocks that need a plate]; None: every word reads. light: a token's light;
    first: before the inks are settled, when the label may still take the headline's"""
    import numpy as np
    blocks = [k for k in ("label", "claim", "dek") if (o.get(k) or {}).get("lines") or (o.get(k) or {}).get("text")]
    open_ = [k for k in blocks if not o[k].get("plate")]
    a = np.asarray(page.convert("RGB")).astype(float) / 255
    ground = np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4) @ [0.2126, 0.7152, 0.0722]
    inks = lambda k: {o[k].get("ink") or ("type_soft" if k == "label" else "type")} | ({"type"} if first else set())  # noqa: E731
    seen = lambda k, dx=0: min(faint_words(o[k], k, (ground, light(n)), dx) for n in inks(k))  # noqa: E731
    lost = [k for k in open_ if seen(k) > FAINT]
    if not lost:
        return None
    if first and any(o[k].get("plate") for k in blocks):
        return lost
    widths = {k: max(set_width(o[k], k)) for k in blocks}
    if open_ == blocks:
        at = {dx: max(seen(k, dx) for k in blocks) for dx in range(SIDESTEP_STEP, SIDESTEP + 1, SIDESTEP_STEP)
              if all(int(o[k].get("x", 0)) + dx + widths[k] + 8 <= W - SIDE for k in blocks)}
        if at and min(at.values()) <= FAINT * 0.6:
            dx = next(dx for dx, worst in at.items() if worst <= min(at.values()) + 0.02)
            for k in blocks:
                o[k]["x"] = int(o[k].get("x", 0)) + dx
                if o[k].get("w"):
                    o[k]["w"] = min(int(o[k]["w"]), W - SIDE - o[k]["x"])
            return f"{o.get('id')}: a word stood on the art at the edge → the words {dx} px in"
    return lost


def md(text, color, emph):
    t = html.escape(text)
    e = ink(color, emph) if emph else None
    return re.sub(r"\*([^*]+)\*", (lambda m: f'<em style="color:{e}">{m.group(1)}</em>') if e else r"<b>\1</b>", t)


def art_html(o, art_src):
    """the picture; with art.shift it sits lower, and its own top, mirrored, continues the plain ground above it"""
    alt = html.escape(o.get('alt') or o.get('title') or '')
    k = int((o.get("art") or {}).get("shift") or 0)
    if not k:
        return f'<img class="art" id="art" src="/{art_src}" alt="{alt}">'
    return (f'<img class="art" src="/{art_src}" alt="" aria-hidden="true" style="top:{k - H}px;bottom:auto;transform:scaleY(-1)">\n'
            f'  <img class="art" id="art" src="/{art_src}" alt="{alt}" style="top:{k}px;bottom:auto">')


def page(o, color, art_src, title):
    ground = ink(color, "base") or ink(color, "ground") or "#FFFFFF"
    parts = []
    for kind, cls, weight, lh in (("label", "lab", 700, 1.2), ("claim", "hl", 800, 1.0), ("dek", "dk", 500, 1.2)):
        b = o.get(kind) or {}
        lines = b.get("lines") or ([b["text"]] if b.get("text") else [])
        if not lines:
            continue
        x, y, w, h = box(b, kind)
        size = int(b.get("size") or (28 if kind == "label" else 44))
        col = ink(color, b.get("ink") or ("type_soft" if kind == "label" else "type"))
        plate = ink(color, b["plate"]) if b.get("plate") else None
        pad = 18 if plate else 0
        style = (f"left:{x - pad}px;top:{y - pad}px;width:{w + 2 * pad}px;padding:{pad}px;color:{col};"
                 + (f"background:{plate};" if plate else ""))
        t = "headline" if kind == "claim" else "copy"
        sub = " data-sub" if kind == "dek" else ""
        inner = "".join(f'<div data-t="{t}"{sub} style="font-size:{size}px;line-height:{round(size * lh)}px;font-weight:{weight}">'
                        f"{md(line, color, b.get('emph'))}</div>" for line in lines)
        parts.append(f'<div class="{cls}" data-bleed style="{style}">{inner}</div>')
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>{html.escape(title)} · The Rupee Magazine</title>
<link rel="stylesheet" href="/engine/runtime/fonts/library.css">
<style>
  * {{ box-sizing: border-box; }}
  body {{ margin: 0; }}
  main {{ position: relative; isolation: isolate; width: {W}px; height: {H}px; overflow: hidden; background: {ground};
         font-family: Inter, Arial, sans-serif; }}
  .art {{ position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; object-position: {(o.get('art') or {}).get('position', '50% 50%')}; }}
  .lab, .hl, .dk {{ position: absolute; }}
  .hl div {{ letter-spacing: -.03em; white-space: nowrap; }}
  em, .hl b, .dk b {{ font-style: normal; display: inline-block; line-height: inherit; }}  /* an inline box is the font's own height (1.21 × the
     size), taller than the line: a claim line that is all emphasis read as overlapping the next (Spacing gate, rehearsal 2026-12-23) */
</style>
</head>
<body>
<main>
  {art_html(o, art_src)}
  {chr(10).join('  ' + p for p in parts)}
</main>
</body>
</html>
"""


PREFLIGHT_JS = """() => [...document.querySelectorAll('.lab,.hl,.dk')].map(el => {
  const r = el.getBoundingClientRect();
  const lines = [...el.children].map(c => {
    const h = c.getBoundingClientRect().height, lh = parseFloat(getComputedStyle(c).lineHeight) || h;
    const ws = c.style.whiteSpace; c.style.whiteSpace = 'nowrap'; c.style.display = 'inline-block';
    const natural = c.getBoundingClientRect().width; c.style.whiteSpace = ws; c.style.display = '';
    return {w: c.scrollWidth, h, lh, natural};
  });
  return {kind: {lab: 'label', hl: 'claim', dk: 'dek'}[el.className], x: r.left, y: r.top, w: r.width, h: r.height,
          inner: el.clientWidth - parseFloat(getComputedStyle(el).paddingLeft) - parseFloat(getComputedStyle(el).paddingRight),
          widest: Math.max(0, ...lines.map(l => Math.max(l.w, l.natural))),
          wrapped: lines.filter(l => l.h > l.lh * 1.4).length, nlines: lines.length};
})"""


MIN_SIZE = {"label": 22, "claim": 64, "dek": 30}
CLAIM_SHARE = 0.32          # poster.py cover_type_problems: the headline ≤ 32 % of the cover height


def set_height(lines, size):
    """how tall poster.py measures a headline: the last line counts with the font's own height, 1.21 × its size. Three lines of 140 px passed
    here as 420 px and were refused as 449 after both pictures were bought (evening-2026-12-27-v7, E-607)"""
    return math.ceil(size * (lines - 1 + 1.215))


def preflight(spec, color, slug=None, fit=False):
    """the options' type as the browser sets it (real fonts, real widths), before any picture is bought: a line wider than its
    block, a block outside the safe frame, two blocks overlapping. The editor's picture is used when the option names one
    (so settle() can also put plates where the art is busy); otherwise a flat neutral stand-in. → [problems]; [] when the
    browser is not installed (the spec check still ran)."""
    import tempfile
    from PIL import Image
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        return []
    from poster import serve
    out, fitted = [], []
    (ROOT / "out").mkdir(exist_ok=True)                  # ignored by git; the page server serves the repo root
    tmp = Path(tempfile.mkdtemp(prefix="preflight-", dir=ROOT / "out"))
    try:
        Image.new("RGB", (W, H), (128, 128, 128)).save(tmp / "stand-in.png")
        stand_in = tmp.relative_to(ROOT).as_posix() + "/stand-in.png"
        pages = {}
        for o in json.loads(json.dumps(spec.get("options") or [])):
            src = (o.get("art") or {}).get("src")
            src = src if src and (ROOT / src).is_file() else stand_in
            if src != stand_in:
                settle(o, placed(ROOT / src, (o.get("art") or {}).get("position", "50% 50%")), color)
            (tmp / f"{o.get('id', 'x')}.html").write_text(page(o, color, src, "preflight"))
            pages[o.get("id", "x")] = tmp / f"{o.get('id', 'x')}.html"
        port = serve()
        with sync_playwright() as p:
            try:
                b = p.chromium.launch()
            except Exception:  # noqa: BLE001 — cloud sessions ship their own Chromium
                import glob, shutil
                exe = next(iter(sorted(glob.glob("/opt/pw-browsers/chromium-*/chrome-linux*/chrome"))), None) or shutil.which("chromium")
                if not exe:
                    return []
                b = p.chromium.launch(executable_path=exe, args=["--no-sandbox"])
            pg = b.new_page(viewport={"width": W, "height": H})
            for oid, f in pages.items():
                pg.goto(f"http://127.0.0.1:{port}/{f.relative_to(ROOT).as_posix()}")
                pg.wait_for_load_state("networkidle")
                pg.evaluate("async () => { await document.fonts.ready; }")
                blocks = pg.evaluate(PREFLIGHT_JS)
                if fit:             # the type is fitted by code, never by a model loop (test 6 of premarket-2026-12-22: a dek
                    # wrapped "a / cheaper / global"; a headline over 32 % of the cover failed poster.py concepts → 40 Flash calls)
                    opt = next((x for x in spec.get("options") or [] if x.get("id") == oid), None)
                    for k in blocks:
                        b_ = (opt or {}).get(k["kind"]) or {}
                        size = int(b_.get("size") or (28 if k["kind"] == "label" else 44))
                        need = math.ceil(k["widest"]) + 4
                        if opt is not None and not b_.get("w") and k["widest"] > k["inner"] - 1 and int(b_.get("x", 0)) + need <= W - SIDE:
                            b_["w"] = need          # no width was asked for: our estimate was short, and a smaller size only shrank it too (E-380)
                            opt[k["kind"]] = b_
                            fitted.append(f"{oid} {k['kind']} width {k['inner']:.0f}→{need} px")
                            k["inner"] = need
                        scale = min(1.0, k["inner"] / k["widest"]) if k["widest"] > k["inner"] + 1 else 1.0
                        if k["kind"] == "claim":
                            scale = min(scale, H * CLAIM_SHARE / max(1, set_height(k["nlines"], size), k["h"]))      # as it sets: line height and plate too
                        if scale < 0.999 and opt is not None:
                            new = max(MIN_SIZE[k["kind"]], int(size * scale * 0.98))
                            if new < size:
                                b_["size"] = new
                                opt[k["kind"]] = b_
                                fitted.append(f"{oid} {k['kind']} {size}→{new} px")
                    continue
                import spacing                       # the carousel's Spacing gate on the same page, before a picture is bought
                found = pg.evaluate(spacing.JS, None) if blocks else []
                out += [f"{oid}: " + x.replace("slide 1: ", "") for x in spacing.problems(
                    [{"slide": 1, "blocks": found, "gaps": spacing.blocks_to_gaps(found), "layout": ""}])]
                for k in blocks:
                    if k.get("wrapped"):
                        out.append(f"{oid}: {k['kind']} — {k['wrapped']} line(s) wrap in the browser: shorten the line, give it "
                                   "width or a smaller size")
                    own = next((o for o in spec.get("options") or [] if o.get("id") == oid), {}).get("claim") or {}
                    tall = max(k["h"], set_height(k["nlines"], int(own.get("size") or 44)))
                    if k["kind"] == "claim" and tall > H * CLAIM_SHARE:
                        out.append(f"{oid}: claim sets {tall:.0f} px tall, over {CLAIM_SHARE:.0%} of the cover")
                    if k["widest"] > k["inner"] + 2:
                        out.append(f"{oid}: {k['kind']} — a line sets {k['widest']:.0f} px wide in a {k['inner']:.0f} px block "
                                   f"(measured in the browser): shorten the line, give it width or a smaller size")
                    right = max(k["x"] + k["w"], k["x"] + k["widest"])
                    if k["y"] < BAND + 8 or k["y"] + k["h"] > H - FOOT or k["x"] < SIDE - 18 or right > W - SIDE + 18:
                        out.append(f"{oid}: {k['kind']} sets at ({k['x']:.0f},{k['y']:.0f}) {right - k['x']:.0f}×{k['h']:.0f} px, "
                                   f"outside the safe frame (y {BAND + 8}–{H - FOOT}, x {SIDE}–{W - SIDE})")
                for i, a in enumerate(blocks):
                    for c in blocks[i + 1:]:
                        if overlap((a["x"], a["y"], max(a["w"], a["widest"]), a["h"]), (c["x"], c["y"], max(c["w"], c["widest"]), c["h"])):
                            out.append(f"{oid}: {a['kind']} and {c['kind']} overlap as set ({a['kind']} ends at y "
                                       f"{a['y'] + a['h']:.0f}, {c['kind']} starts at y {c['y']:.0f})")
            b.close()
    finally:
        import shutil
        shutil.rmtree(tmp, ignore_errors=True)
    if fit:
        for f in fitted:
            print(f"· fitted {f}")
        again = fit is True and fitted              # a plate's padding does not shrink with the type: one more pass at most
        return preflight(spec, color, slug, fit="last") if again else preflight(spec, color, slug)     # measured as fitted
    return out


FIG = re.compile(r"[+−-]?[₹$€]\s?\d(?:[\d,]*\d)?(?:\.\d+)?\s?(?:Cr|cr|crore|lakh|bn|B|M|k|T)?|[+−-]?\d(?:[\d,]*\d)?(?:\.\d+)?\s?%|\d+[\d,]*\.\d+")
# the figures poster.py's "Figures cited" gate reads (poster.NUM); kept in step by test_dead_runs


def cover_figures(o):
    """every figure the option prints (label, claim, dek)"""
    out = []
    for kind in ("label", "claim", "dek"):
        b = o.get(kind) or {}
        for line in b.get("lines") or ([b["text"]] if b.get("text") else []):
            out += [t.strip().rstrip(",") for t in FIG.findall(str(line).replace("*", ""))]
    return out


def cite_figures(o, slug):
    """{figure: fact id} from the post's CONFIRMED notes facts (the coordinator's fact index), and [figures with no fact].
    A figure matches a fact whose line holds the same digits (₹8,000 cr ↔ "₹8,000 crore")."""
    import editorial_coordinator as ec
    notes_p = ROOT / "studio/carousels" / post_slug(Path(slug).name) / "notes.md"
    notes = notes_p.read_text() if notes_p.is_file() else ""
    idx, status = ec.fact_index(ec.numbered(notes)), ec.fact_status(ec.numbered(notes))
    facts = {k: v for k, v in idx.items() if status.get(k, "confirmed") == "confirmed"}
    cited, missing = {}, []
    for fig in cover_figures(o):
        core = re.search(r"\d(?:[\d,]*\d)?(?:\.\d+)?", fig).group(0)
        # a percentage is only backed by a percentage: "8%" once took "8 crore shares" as its fact (rehearsal 2026-12-23)
        unit = r"\s?(?:%|per ?cent)" if "%" in fig else r"(?![\d,]|\.\d|\s?%)"
        pat = re.compile(r"(?<![\d.,])" + re.escape(core) + unit)
        hit = next((k for k, line in facts.items() if pat.search(line)), None)
        if hit:
            cited[fig] = hit
        else:
            missing.append(fig)
    return cited, missing


_MONTH = r"(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*"
DAY = re.compile(rf"(?<![\d.,₹$€])(\d{{1,2}})(?:st|nd|rd|th)? ({_MONTH})\b|\b({_MONTH}) (\d{{1,2}})(?![\d.,]*\d|%)")


COUNTED = re.compile(r"(?<![\d.,₹$])(\d{1,2}) ([a-z]{4,})\b")


def hold_facts(s1, slug):
    """slide 1's `fact` holds the facts of every figure it prints: the financial check reads one against the other, and the plan's
    fact alone stopped test 16 after eight pictures ("numbers outside fact ['8%']", a figure notes.md confirms). Only a confirmed
    fact is added; a figure with none stays an error. → [fact ids added]"""
    import editorial_coordinator as ec
    import repair
    d = ROOT / "studio/carousels" / post_slug(Path(slug).name)
    if not (d / "notes.md").is_file():
        return []
    cited, _ = cite_figures({"claim": {"lines": [s1.get("title") or ""]}, "dek": {"lines": [s1.get("dek") or ""]}}, slug)
    held, added = str(s1.get("fact") or ""), []
    # a year is no figure of the cover, but the financial check reads it as one: "An IPO could follow in early 2027" stopped PhonePe's
    # post although a confirmed fact dates the listing (evening-2026-12-24-v2, E-435)
    notes = ec.numbered((d / "notes.md").read_text())
    status = ec.fact_status(notes)
    for year in dict.fromkeys(re.findall(r"(?<![\d.,₹$])20[2-4]\d(?![\d,.]*\d|%)", f"{s1.get('title') or ''} {s1.get('dek') or ''}")):
        if year not in held:
            cited.update({year: k for k, line in list(ec.fact_index(notes).items())[::-1]
                          if status.get(k, "confirmed") == "confirmed" and re.search(rf"(?<!\d){year}(?!\d)", line)})
    # nor is the day in "bids close on December 30", dated by another confirmed fact than the cover's own (midday-2026-12-26-v5, E-512)
    for m in DAY.finditer(f"{s1.get('title') or ''} {s1.get('dek') or ''}".replace("*", "")):
        day, month = m[1] or m[4], (m[2] or m[3])[:3].title()
        same = re.compile(rf"(?i)(?<![\d.,]){day}(?:st|nd|rd|th)? {month}[a-z]*\b|\b{month}[a-z]* {day}(?![\d.]*\d|%)")
        if not same.search(held):
            cited.update({m[0]: k for k, line in list(ec.fact_index(notes).items())[::-1]
                          if status.get(k, "confirmed") == "confirmed" and same.search(line)})
    # nor is a small count: "paid dividends 10 years running" stands in the post's first fact, the plan's line cited the share price, and the
    # render would have refused it with eight pictures bought (evening-2026-12-27-v4, E-718)
    for m in COUNTED.finditer(f"{s1.get('title') or ''} {s1.get('dek') or ''}".replace("*", "")):
        same = re.compile(rf"(?i)(?<![\d.,₹$]){m[1]}[ -]{re.escape(m[2].rstrip('s'))}s?\b")
        if not same.search(held):
            cited.update({m[0]: k for k, line in list(ec.fact_index(notes).items())[::-1]
                          if status.get(k, "confirmed") == "confirmed" and same.search(line)})
    # every figure the cover prints is another fact's: the plan's own fact is not what it tells, and the year in it was held against the cover's
    # ten (E-718)
    own = ec.fact_line(d, str(s1.get("cite") or "")) or ""
    shown = repair.numbers(f"{s1.get('title') or ''} {s1.get('dek') or ''}".replace("*", ""))
    if cited and own and s1["cite"] not in cited.values() and shown and not shown & repair.numbers(own.split("|")[1] if "|" in own else own):
        s1["cite"] = next(iter(cited.values()))
        held = ""
    for fid in dict.fromkeys(cited.values()):
        line = ec.fact_line(d, fid)
        if line and line not in held:
            held = f"{held} · {ec.fact_with_values(line)}".strip(" ·")
            added.append(fid)
    if added:
        s1["fact"] = held
    return added


def sharpen(src, scale=2, slug=None):
    """a bought picture smaller than the render (1080×1350 × scale) is upscaled once (engine/upscale.py; gate "Picture
    resolution"); the upscaled copy sits beside it and is the one used. Switch 14_fast_cover_upscale: a Seedream picture that
    needs less than ×2 is enlarged with Lanczos in seconds (test 16: Real-ESRGAN took 12 of the art stage's 14 minutes for ×1.69);
    the editor's art, photos and anything smaller keep Real-ESRGAN (studio/UPSCALE.md)"""
    from PIL import Image
    p = ROOT / src
    with Image.open(p) as im:
        short = min(im.size)
    need = round(min(W, H) * scale)
    if short >= need:
        return src
    out = p.with_name(p.stem + f"-x{need}.png")
    if out.is_file():                                    # an older one-pass copy short of the size is made again (E-232)
        with Image.open(out) as im:
            if min(im.size) < need:
                out.unlink()
    if not out.is_file():
        import post_budget
        fast = "/assets/seedream/" in str(src) and need < 2 * short and post_budget.phase_on("14_fast_cover_upscale", slug)
        r = subprocess.run([sys.executable, str(ROOT / "engine/upscale.py"), str(p), "-o", str(out), "--min-short", str(need),
                            *(["--lanczos"] if fast else [])],
                           capture_output=True, text=True, cwd=ROOT)
        if r.returncode or not out.is_file():
            print(f"· upscale failed for {src}: {(r.stderr or r.stdout or "").strip()[-200:]} — the picture stays as it is")
            return src
    return out.relative_to(ROOT).as_posix()


BOUGHT = []          # this process's Seedream calls (step_result rows) for the step ledger


def step_row(slug, step, rc, problems=(), outputs=()):
    import step_result as sr
    try:
        sr.record(post_slug(Path(slug).name), sr.StepResult(step, "done" if rc == 0 else "failed", calls=list(BOUGHT),
                                                            problems=list(problems), outputs=list(outputs)))
    except (OSError, ValueError) as exc:
        print(f"(step row not written: {exc})", file=sys.stderr)
    BOUGHT.clear()
    return rc


def picture(slug, o):
    """the option's picture: its given src, a picture already bought, or one Seedream call"""
    art = o.get("art") or {}
    if art.get("src") and (ROOT / art["src"]).exists():
        return art["src"]
    d = folder(slug)
    # the picture bought for THIS brief (2026-12-23: a new creative call used to get the old option-a.png whatever it asked for)
    import seedream
    refs = [r for r in art.get("ref") or [] if (ROOT / r).exists()]
    name = seedream.asset_name(ROOT, d / "assets/seedream", f"option-{o['id']}",
                               {"target": "cover", "prompt": art.get("prompt") or "", "refs": refs, "size": art.get("size", "1280x1600")})
    have = d / "assets/seedream" / f"{name}.png"
    if have.exists():
        return have.relative_to(ROOT).as_posix()
    import cover_trial
    if cover_trial.active(slug):
        # The marker survives restarts. The provider may have billed a request even on timeout.
        try:
            with (d / "cover-trial-attempt.json").open("x") as marker:
                json.dump({"option": o["id"]}, marker)
        except FileExistsError:
            raise SystemExit("Cover trial already attempted one purchase. Check the saved receipt before continuing.")
    cmd = [sys.executable, str(ROOT / "engine/seedream.py"), "cover", name, "--prompt", art["prompt"],
           "--size", art.get("size", "1280x1600")] + sum((["--ref", r] for r in art.get("ref") or [] if (ROOT / r).exists()), [])
    r = subprocess.run(cmd, capture_output=True, text=True, cwd=ROOT)
    if r.returncode:
        raise SystemExit(f"option {o['id']}: Seedream failed — {(r.stderr or r.stdout).strip()[-300:]}")
    reply = json.loads(r.stdout.strip().splitlines()[-1])
    import step_result as sr
    BOUGHT.append(sr.call("seedream", f"cover option {o['id']}", model=str(reply.get("model") or ""),
                          usd=0 if reply.get("reused") else (reply.get("usage") or {}).get("spend")))
    # Separate the cover trial from slide costs. The provider ledger already counts the purchase.
    usage = reply.get("usage") or {}
    with (d / "cover-image-trial.jsonl").open("a") as log:
        print(json.dumps({"option": o["id"], "path": reply["path"], "model": reply.get("model"),
                          "reused": bool(reply.get("reused")), "estimated_usd": 0 if reply.get("reused")
                          else usage.get("spend")}), file=log)
    return reply["path"]


def kind_of(slug):
    m = re.match(r"(premarket|postmarket|midday|evening)", post_slug(Path(slug).name))
    return m.group(1) if m else ""


BOOKMARK_ART = re.compile(r"studio/artwork/bm-(\d{8}-\d{6}-[a-z0-9-]+)/([^/]+)")


def shelve(slug, spec):
    """The creative call names the editor's pictures by a shelf path (studio/artwork/bm-<bookmark>/01.jpg) that exists only once
    someone shelves the picture. Nobody did on the controller: a reference was dropped silently, and a base picture would have
    crashed the stage (rehearsal 2026-12-23, E-131). Copies each one into this post's editor-assets and points the spec there.
    A base picture is reserved for the post; a taste reference, and any -vN rehearsal, reserves nothing. → [problems]"""
    import schedule
    post = post_slug(slug)
    dst, bad = ROOT / "studio/editor-assets" / post, []

    def local(path, base):
        m = BOOKMARK_ART.fullmatch(str(path))
        if not m or (ROOT / path).is_file():
            return path
        bid, img = m[1], m[2]
        source = ROOT / "bookmarks" / bid / img
        if not source.is_file():
            bad.append(f"the editor's picture {path} is not on the bookmarks shelf")
            return path
        edition = re.fullmatch(r"(premarket|postmarket|midday|evening)-(\d{4}-\d{2}-\d{2})", post)
        if base and edition:
            have = next(iter(sorted(dst.glob(f"cover-bm-{bid}-*"))), None)
            if not have:
                try:
                    schedule.art_use(schedule.art_choose(bid, edition[2], edition[1], img, "chosen as the cover's base"), post)
                except SystemExit as exc:
                    bad.append(str(exc))
                    return path
                have = next(iter(sorted(dst.glob(f"cover-bm-{bid}-*"))))
            return have.relative_to(ROOT).as_posix()
        dst.mkdir(parents=True, exist_ok=True)
        copy = dst / f"{'cover' if base else 'taste'}-{bid}-{img}"
        shutil.copyfile(source, copy)
        return copy.relative_to(ROOT).as_posix()

    for o in spec["options"]:
        art = o.get("art") or {}
        if art.get("src"):
            old, art["src"] = art["src"], local(art["src"], True)
            record = (o.get("coverTest") or {}).get("artwork")
            if isinstance(record, dict) and record.get("chose") == old:
                record["chose"] = art["src"]
        if art.get("ref"):
            art["ref"] = [local(r, False) for r in art["ref"]]
    return bad


def provenance(slug, src):
    if (ROOT / src).resolve().is_relative_to((folder(slug) / "assets/seedream").resolve()):
        return {"seedreamAsset": src}
    return {"artworkReference": src}


CLAIM_SETS = ((140, 3), (128, 3), (118, 3), (140, 2), (128, 2), (118, 2), (96, 4), (96, 3))      # sizes the type ladder allows: a hero ≥ 118, or 96


def broken(lines, n):
    """the same words, in the same order, on n lines as even as they go (each word of a marked phrase keeps its mark)"""
    from itertools import combinations
    words = re.sub(r"\*([^*]+)\*", lambda m: " ".join(f"*{w}*" for w in m[1].split()), " ".join(lines)).split()
    if len(words) < n:
        return None
    rows = lambda cuts: [" ".join(words[a:b]) for a, b in zip((0, *cuts), (*cuts, len(words)))]      # noqa: E731
    best = min((rows(c) for c in combinations(range(1, len(words)), n - 1)), key=lambda r: max(len(x.replace("*", "")) for x in r))
    return [x.replace("* *", " ") for x in best]


def lifted(o):
    """the option with its words moved up together when the lowest line runs out of the safe frame: the gaps stay, nothing else moves. 36 px
    too low bought a second creative call (rehearsal of evening-2026-12-24-v4, E-483)"""
    kinds = [k for k in ("label", "claim", "dek") if isinstance(o.get(k), dict) and (o[k].get("lines") or o[k].get("text"))]
    at = sorted(((box(o[k], k), k) for k in kinds), key=lambda x: x[0][1])
    over = max((b[1] + b[3] for b, _ in at), default=0) - (H - FOOT)
    if over <= 0:
        return o
    over += 6                       # set for real, three lines came out 1 px taller than counted
    move = [at[-1][1]]
    for (b, k), (lower, _) in zip(reversed(at[:-1]), reversed(at)):
        if lower[1] - (b[1] + b[3]) - over >= 60:         # room enough above the ones that move
            break
        move.append(k)
    if min(box(o[k], k)[1] for k in move) - over < BAND + 8:
        return o
    out = json.loads(json.dumps(o))
    for k in move:
        out[k]["y"] = int(out[k]["y"]) - over
    print(f"· {o.get('id')} words moved up {over} px, back inside the safe frame")
    return out


def lift(spec, color, kind):
    """lifted() on every option, kept only when it leaves fewer problems"""
    bad = problems(spec, color, kind)
    if any("leaves the safe frame" in x for x in bad):
        up = {**spec, "options": [lifted(o) for o in spec["options"]]}
        if len(problems(up, color, kind)) < len(bad):
            spec["options"] = up["options"]


def fit_type(spec, color, slug, check):
    """the creative answer's type set by code before it is judged: first smaller sizes, then the claim's own words on fewer lines at a
    size the ladder allows, in its block or, failing that, across the free width. premarket-2026-12-23 (live, 07:13) died on "claim
    sets 620 px tall": five lines at 124 px. A setting counts only when the browser and `check` both pass it; otherwise the spec
    stays as it was. → the problems left"""
    bad = preflight(spec, color, slug)
    if not bad:
        return []
    trial = json.loads(json.dumps(spec))
    if not preflight(trial, color, slug, fit=True) and not check(trial):
        spec["options"] = trial["options"]
        return []
    # a dek 22 px wider than the box Opus gave it, too small once shrunk, beside 400 free px: the box grows, no second call (E-520)
    trial, freed = json.loads(json.dumps(spec)), False
    for o in trial["options"]:
        for k in ("label", "dek"):
            if (o.get(k) or {}).get("w") and any(b.startswith(f"{o.get('id')}: {k} ") for b in bad):
                freed = bool(o[k].pop("w"))
    if freed and not preflight(trial, color, slug, fit=True) and not check(trial):
        spec["options"] = trial["options"]
        return []
    # a dek line a few px too long at the ladder's size, in a box already as wide as the page: the same words on lines broken elsewhere.
    # midday-2026-12-26-v5 asked Opus, who shrank the type below the ladder, and the post stopped (E-530)
    trial, again = json.loads(json.dumps(spec)), False
    for i, o in enumerate(trial["options"]):
        said = (o.get("dek") or {}).get("lines") or []
        for n in (len(said), len(said) + 1) if any(b.startswith(f"{o.get('id')}: dek ") for b in bad) else ():
            if (lines := broken(said, n)) and lines != said:
                one = json.loads(json.dumps({**trial, "options": [{**o, "dek": {**o["dek"], "lines": lines}}]}))
                if not [x for x in check(one) if x.startswith(f"{o.get('id')}:")] and not preflight(one, color, slug):
                    trial["options"][i], again = one["options"][0], True
                    print(f"· {o.get('id')} dek's words set on {n} lines")
                    break
    if again:
        spec["options"] = trial["options"]
        bad = preflight(spec, color, slug)
        bad += [x for x in check(spec) if x not in bad]
        if not bad:
            return []
    trial = json.loads(json.dumps(spec))
    for i, o in enumerate(trial["options"]):
        if not any(b.startswith(f"{o.get('id')}: claim") for b in bad) or not (o.get("claim") or {}).get("lines"):
            continue
        claim, first = dict(o["claim"]), json.loads(json.dumps(o))
        done = False
        for w in dict.fromkeys((claim.get("w"), W - SIDE - int(claim.get("x") or SIDE))):
            for size, n in CLAIM_SETS:
                lines = broken(claim["lines"], n)
                if not lines:
                    continue
                for cand in restacked(first, {**claim, "lines": lines, "size": size, **({"w": w} if w else {})}):
                    one = json.loads(json.dumps({**trial, "options": [cand]}))
                    if not [x for x in check(one) if x.startswith(f"{o.get('id')}:")] and not preflight(one, color, slug):
                        o = trial["options"][i] = one["options"][0]
                        print(f"· {o.get('id')} claim set again: {len(claim['lines'])} lines at {claim.get('size')} px → {n} at "
                              f"{o['claim']['size']} px")
                        done = True
                        break
                if done:
                    break
            if done:
                break
    if trial["options"] == spec["options"]:
        return bad
    # an option set again is kept even when another one still fails: the repair then asks about that one alone, and the good
    # setting is not thrown away (test 50, midday-2026-12-17-v2: both refused although one had passed alone, E-242)
    left = preflight(trial, color, slug)
    left += [x for x in check(trial) if x not in left]
    spec["options"] = trial["options"]
    return left


def restacked(o, claim):
    """the option with its claim set again (more or fewer lines), the blocks stacked on it moved with it so the gaps Opus gave
    stay: first as it is, then the blocks under the claim pushed down, then the claim and the blocks above it pulled up. Test 50
    (midday-2026-12-17-v2): "Manappuram Finance lends / against a moving / gold price" fits only on 4 lines at 96 px, and the
    fourth line ran into the dek 36 px under it."""
    old, new = box(o["claim"], "claim"), box(claim, "claim")
    grow = new[3] - old[3]
    yield {**o, "claim": claim}
    if grow <= 0:
        return
    kinds = [k for k in ("label", "dek") if isinstance(o.get(k), dict) and "y" in o[k]]
    below = [k for k in kinds if int(o[k]["y"]) >= old[1] + old[3] - 4]
    above = [k for k in kinds if k not in below]
    if below:
        down = json.loads(json.dumps({**o, "claim": claim}))
        for k in below:
            down[k]["y"] = int(down[k]["y"]) + grow
        if all(box(down[k], k)[1] + box(down[k], k)[3] <= H - FOOT for k in below):
            yield down
    up = json.loads(json.dumps({**o, "claim": {**claim, "y": int(claim.get("y") or 0) - grow}}))
    for k in above:
        up[k]["y"] = int(up[k]["y"]) - grow
    if min([up["claim"]["y"]] + [up[k]["y"] for k in above]) >= BAND:
        yield up


def fit_and_check(d, spec, color, slug):
    """preflight with the type fitted by code: sizes that wrap or overfill are scaled down and saved to cover-spec.json"""
    before = json.dumps(spec, sort_keys=True)
    bad = preflight(spec, color, slug, fit=True)
    if json.dumps(spec, sort_keys=True) != before:
        (d / "cover-spec.json").write_text(json.dumps(spec, indent=2, ensure_ascii=False) + "\n")
    return bad


def link_cover(slug):
    """slide 1 of carousel.json names the cover's poster. Only the old planner wrote it, so a brand-new post bought both covers and
    then "no cover options" (rehearsal 3, 2026-12-23, E-133)"""
    cj = ROOT / "studio/carousels" / post_slug(slug) / "carousel.json"
    if not cj.is_file():
        return
    spec = json.loads(cj.read_text())
    if spec.get("slides") and spec["slides"][0].get("type") == "cover" and not spec["slides"][0].get("poster"):
        spec["slides"][0]["poster"] = f"{post_slug(slug)}-cover"
        cj.write_text(json.dumps(spec, indent=2, ensure_ascii=False) + "\n")


def ensure_poster(slug, d):
    """the cover's poster.json, which poster.py concepts reads and only the old planner wrote (rehearsal 2026-12-23: a brand-new
    post stopped after both cover pictures were bought). An existing file only gets the keys it lacks. → True when written"""
    from datetime import date
    pj, post = d / "poster.json", post_slug(d.name)
    p = {}
    if pj.is_file():
        try:
            p = json.loads(pj.read_text())
        except ValueError:
            p = {}
    before = json.dumps(p, sort_keys=True)
    m = re.search(r"\d{4}-\d{2}-\d{2}", post)
    want = {"slug": d.name, "title": "", "story": post, "mode": "learn", "for": "carousel-cover", "carousel": post,
            "size": [W, H], "scale": 2, "created": m.group(0) if m else date.today().isoformat(), "references": [], "concepts": [],
            "moves": [], "newMove": "", "fonts": {"display": "Inter", "body": "Inter"}, "layers": [], "html": "poster.html", "facts": []}
    for k, v in want.items():
        p.setdefault(k, v)
    if p.get("for") != "carousel-cover":             # `poster.py new` alone writes a standalone post
        p["for"] = "carousel-cover"
    if json.dumps(p, sort_keys=True) == before:
        return False
    d.mkdir(parents=True, exist_ok=True)
    pj.write_text(json.dumps(p, indent=1, ensure_ascii=False) + "\n")
    return True


def before_purchase(slug, d):
    """every check poster.py concepts makes that needs no picture, run BEFORE the two cover pictures are bought, all reported
    together (test 15, 2026-12-22: two pictures paid, then concepts stopped on the leader rule; a fresh post also stopped on a
    missing poster.json). The rendered-type checks stay in concepts."""
    import poster
    out = []
    pj = d / "poster.json"
    if not pj.is_file():
        out.append(f"no {pj.relative_to(ROOT)} — the cover poster record (for carousel-cover, carousel, created) is missing")
    else:
        try:
            pspec = json.loads(pj.read_text())
        except ValueError:
            pspec = {}
        if str(pspec.get("created") or "") < poster.TWO_COVER_SINCE:
            out.append(f"poster.json `created` is missing or before {poster.TWO_COVER_SINCE}: concepts would want 3 covers, not 2")
    import leaders
    pd = leaders.post_dir(slug)
    if pd and leaders.applies(slug):
        ok, why = leaders.strategy(pd)
        if not ok:
            out.append(why)
    return out


def options(slug):
    d, spec, color = load(slug)
    before = json.dumps(spec)
    spec = json.loads(before)
    lost = shelve(slug, spec)
    if json.dumps(spec) != before:
        (d / "cover-spec.json").write_text(json.dumps(spec, indent=2, ensure_ascii=False) + "\n")
    bad = lost or problems(spec, color, kind_of(slug)) or fit_and_check(d, spec, color, slug)   # the type set for real, before any purchase
    ensure_poster(slug, d)
    link_cover(slug)
    bad += before_purchase(slug, d)
    if bad:
        print("✗ cover-spec.json:\n  " + "\n  ".join(bad))
        return 3                                  # never buy a picture for a spec that fails (2026-12-18 review)
    import cover_trial
    if cover_trial.active(slug):
        import seedream
        for option in spec["options"]:
            src = (option.get("art") or {}).get("src")
            if src:
                seedream.require_cover_art(ROOT, provenance(slug, src), d / "assets/seedream", slug)
        missing = [o for o in spec["options"] if not ((o.get("art") or {}).get("src") and
                   (ROOT / o["art"]["src"]).is_file()) and not (d / "assets/seedream" / f"option-{o['id']}.png").is_file()]
        if len(missing) > 1:
            print("Trial needs an approved existing image for one option before any purchase.")
            return 3
    cd = d / "concepts"
    cd.mkdir(exist_ok=True)
    concepts, notes = [], []
    for o in spec["options"]:
        src = picture(slug, o)
        notes += settle(o, placed(ROOT / src, (o.get("art") or {}).get("position", "50% 50%")), color)
        (cd / f"{o['id']}.html").write_text(page(o, color, src, " ".join(o["claim"]["lines"]).replace("*", "")))
        concepts.append({"id": o["id"], "kind": o["kind"], "from": "art" if o["kind"] == "same-art" else "story",
                         "title": o.get("title", ""), "idea": o.get("idea", ""), "beats": o.get("beats", ""),
                         "html": f"{o['id']}.html", **provenance(slug, src), "builtBy": "cover_build"})
        if o["id"] == spec["chosen"]:            # the studio's pick is the poster until the editor picks (finish)
            (d / "poster.html").write_text((cd / f"{o['id']}.html").read_text())
    (cd / "concepts.json").write_text(json.dumps({"concepts": concepts, "chosen": spec["chosen"], "why": spec.get("why", "")},
                                                 indent=1, ensure_ascii=False) + "\n")
    (d / "cover-settled.json").write_text(json.dumps(spec, indent=1, ensure_ascii=False) + "\n")   # the spec stays the artist's
    for n in notes:
        print("·", n)
    r = subprocess.run([sys.executable, str(ROOT / "engine/poster.py"), "concepts", d.name], cwd=ROOT)
    if r.returncode:
        print(f"COVER OPTIONS FAILED: poster.py concepts exit {r.returncode}")
        return 1
    return 0


def reference_for(src):
    """the cover's picture as a Seedream reference for slide 3, when Seedream takes it (its own size and folder rules); else ''"""
    import seedream
    try:
        seedream.reference(ROOT, src)
        return src
    except (seedream.ImageError, OSError):
        return ""


def held_still(o, was):
    """the clip's "what stays still", with the space of the words named. The clip model gets the picture without its words, and its order
    never said that this space must stay empty: 10 of 29 first clips from 20 to 26 December moved behind the words, and each of those
    posts stopped there (E-560). A clip already bought keeps the order it was bought with (seedance.bought), so it is never bought twice"""
    said = str((o.get("motion") or {}).get("still") or "").strip()
    if was.get("still") is not None and was.get("action") == o["motion"]["action"]:
        return was["still"]
    rows = [box(o[k], k) for k in ("label", "claim", "dek") if isinstance(o.get(k), dict)]
    if not rows:
        return said
    where = "at the top of the picture" if max(y + h for _, y, _, h in rows) <= .62 * H else \
        "at the bottom of the picture" if min(y for _, y, _, _ in rows) >= .5 * H else "around the moving subject"
    empty = f"The empty area {where} stays empty from the first second to the last: nothing rises, leans, swings or grows into it"
    return f"{said.rstrip('.')}. {empty}" if said else empty


def finish(slug, pick=None):
    d, spec, color = load(slug)
    # A direct finish can buy artwork without going through options().
    bad = problems(spec, color, kind_of(slug)) or fit_and_check(d, spec, color, slug)   # the type set for real, before any purchase
    if bad:
        print("✗ cover-spec.json:\n  " + "\n  ".join(bad))
        return 3
    pick = pick or spec.get("chosen")
    o = next((x for x in spec["options"] if x["id"] == pick), None)
    if not o:
        raise SystemExit(f"no option {pick!r} in cover-spec.json")
    cj = d / "concepts/concepts.json"
    src = next((c.get("seedreamAsset") or c.get("artworkReference") for c in json.loads(cj.read_text())["concepts"] if c["id"] == pick), None) if cj.exists() else None
    src = src or picture(slug, o)
    shown = sharpen(src, slug=post_slug(d.name))      # the page shows the upscaled copy; provenance keeps the bought file
    if down := standing(d, shown):
        o["art"] = {**(o.get("art") or {}), "shift": down}
    elif filmed_as_is(d, shown):
        o["art"] = {**(o.get("art") or {}), "stays": True}
    notes = settle(o, placed(ROOT / shown, (o.get("art") or {}).get("position", "50% 50%")), color)
    (d / "poster.html").write_text(page(o, color, shown, " ".join(o["claim"]["lines"]).replace("*", "")))
    pj = d / "poster.json"
    p = json.loads(pj.read_text()) if pj.exists() else {}
    if o.get("coverTest"):
        # the creative call's record replaces the old one whole (dry run 2026-12-19: a merged-in coverTest.artwork.chose from an
        # earlier version failed "Editor art kept" on a cover that used no editor picture)
        p["coverTest"] = json.loads(json.dumps(o["coverTest"]))
    ct = p.setdefault("coverTest", {})
    ct["base"] = shown
    if (o.get("motion") or {}).get("action"):              # the cover loop (poster.py loop, Seedance, E-090) from the creative call
        was = p.get("motion") or {}                        # a second take was told why the first was refused: the same brief again
        told = {"avoid": was["avoid"]} if was.get("avoid") and was.get("action") == o["motion"]["action"] else {}
        told.update({"refusals": was["refusals"]} if was.get("refusals") else {})      # clips refused so far: never a third (E-202)
        p["motion"] = {"engine": "seedance", **{k: v for k, v in o["motion"].items() if k in ("action", "still", "loop")}, **told}
        p["motion"]["still"] = held_still(o, was)
    cited, _ = cite_figures(o, slug)
    if cited:                                             # gate "Figures cited": the cover's figures point at notes.md facts
        keep = [f for f in p.get("facts") or [] if f.get("text") not in cited]
        p["facts"] = keep + [{"text": fig, "cite": f"notes.md {fid}"} for fig, fid in cited.items()]
    p.pop("artworkReference", None)
    p.pop("seedreamAsset", None)
    p.update(provenance(slug, src))
    p["chosenOption"] = pick
    pj.write_text(json.dumps(p, indent=1, ensure_ascii=False) + "\n")
    # the carousel's slide-1 coverTest is read OVER poster.json by the audit (carousel.artwork_problems): an older run's record
    # there ("taste-sheet.jpg was not in the post folder") outlived the creative call's own (test 6 of premarket-2026-12-22)
    cj = ROOT / "studio/carousels" / slug / "carousel.json"
    if cj.is_file():
        cs = json.loads(cj.read_text())
        s1 = (cs.get("slides") or [{}])[0]
        before = json.dumps(s1, sort_keys=True)
        if o.get("coverTest") and s1.get("coverTest"):
            s1["coverTest"] = json.loads(json.dumps(p["coverTest"]))
        # the words the audit looks for on slide 1 are the cover's own (test 7 of premarket-2026-12-22: the plan's heading and
        # dek were checked against a cover that printed the creative call's "India's cushion gets fatter" → Headline + dek)
        said = lambda b: " ".join(str(x) for x in (b or {}).get("lines") or [(b or {}).get("text", "")]).replace("*", "").strip()
        if said(o.get("claim")):
            s1["title"] = said(o["claim"])
            if "heading" in s1:
                s1["heading"] = s1["title"]
        if said(o.get("dek")):
            s1["dek"] = said(o["dek"])
            if "sub" in s1:
                s1["sub"] = s1["dek"]
        hold_facts(s1, d.name)                          # …and so are its facts
        s1.setdefault("poster", d.name)                  # the audit and the render read slide 1's picture from its poster
        import slide_fields
        echoed = slide_fields.cover_echo(cs, o, reference_for(src))
        if cs.get("slides") and (echoed or json.dumps(s1, sort_keys=True) != before):
            cj.write_text(json.dumps(cs, indent=2, ensure_ascii=False) + "\n")
            # the structure map's HOOK is the cover's sentence, read word for word by script_check (test 8: it still held the
            # plan's "India's foreign exchange reserves rise" after the cover printed its own words)
            nm = cj.parent / "notes.md"
            if nm.is_file() and s1.get("title"):
                t = nm.read_text()
                t2 = re.sub(r"^(## Structure\s*\n(?:(?!^## ).*\n)*?)HOOK:[^\n]*", lambda m: m.group(1) + "HOOK: " + s1["title"], t,
                            count=1, flags=re.M)
                if t2 != t:
                    nm.write_text(t2)
        slide_fields.fill(post_slug(d.name))            # a post whose creative stage was reused never had the newer fields filled
    for n in notes:
        print("·", n)
    r = subprocess.run([sys.executable, str(ROOT / "engine/poster.py"), "render", d.name], cwd=ROOT)
    if r.returncode:
        print(f"COVER RENDER FAILED: poster.py render exit {r.returncode} — see {d.relative_to(ROOT)}/audit.txt")
    return r.returncode


def can_lower(slug, pick):
    """would the picture on the finished cover go down for the wordmark (free_wordmark, E-519)? Nothing is written or bought"""
    d, spec, color = load(slug)
    o = next((json.loads(json.dumps(x)) for x in spec["options"] if x["id"] == pick), None)
    m = re.search(r'<img[^>]*id="art"[^>]*src="/([^"]+)"', (d / "poster.html").read_text())
    if not o or not m or not (ROOT / m[1]).is_file() or filmed_as_is(d, m[1]) or standing(d, m[1]):
        return False
    return any("under the wordmark" in x for x in settle(o, placed(ROOT / m[1], (o.get("art") or {}).get("position", "50% 50%")), color))


def main():
    import post_budget
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["check", "preflight", "options", "finish"])
    ap.add_argument("slug")
    ap.add_argument("pick", nargs="?")
    ap.add_argument("--force", action="store_true", help="run although the 4_cover_build switch is off (benchmarks, tests)")
    a = ap.parse_args()
    if a.cmd in ("check", "preflight"):
        _, spec, color = load(a.slug)
        bad = problems(spec, color, kind_of(a.slug))
        if a.cmd == "preflight" and not bad:
            bad = preflight(spec, color, a.slug)
        print("\n".join("✗ " + b for b in bad) or f"✓ cover-spec.json ({a.cmd})")
        sys.exit(3 if bad else 0)
    import cover_trial
    if not (a.force or post_budget.phase_on("4_cover_build", a.slug) or cover_trial.active(a.slug)):
        sys.exit("Phase 4 is off (studio/model-routing.json economics.budget.phases \"4_cover_build\"); --force to run anyway")
    if a.cmd == "options":
        rc = options(a.slug)
        sys.exit(step_row(a.slug, "cover-options", rc, outputs=[f"{folder(a.slug).relative_to(ROOT)}/concepts/concepts.json"]))
    rc = finish(a.slug, a.pick)
    sys.exit(step_row(a.slug, "cover", rc, outputs=[f"{folder(a.slug).relative_to(ROOT)}/poster.png"]))


if __name__ == "__main__":
    main()
