#!/usr/bin/env python3
"""engine/preflight.py <slug> — the checks that need only carousel.json and notes.md, run BEFORE any picture is bought or any
slide rendered (Phase 7E, 2026-12-19: midday-2026-12-19 rendered, failed 7 gates, then spent repair rounds on mistakes a
spec read would have caught).

Checks (the same functions the final audit uses, so preflight PASS never contradicts the audit):
  · Edition copy        every figure on a slide comes from its cited fact; the affected group is named; terms explained (engine/edition.py)
  · Follow on slide 3   slot, carrier, the post's own follow line (carousel.follow3_problems)
  · Script rulebook     the notes' ## Structure sentences really are on the slides (script_check.rulebook)
  · Type case           no ALL-CAPS words beyond real acronyms, no letterSpacing / textTransform in the spec
  · Headline + dek      every dek there, ≤ its sentence and word limits (grammar.dek_problems, the audit's own check)
--visual adds the free draft render: the cover and slide pages measured with placeholder art (spacing, safe area, type
ladder) — run it once the pages are written and before any Seedream image is bought.
--fix corrects the mechanical ones in place first (type case: capitals that are not acronyms, letter-spacing / uppercase in the
spec; script rulebook: a HOOK / REHOOK line in notes.md that a slide says in other words is re-pointed to the slide's own
sentence). carousel.py runs `--fix` before every full render and refuses to render past a FINANCIAL line.
Exit 0 PASS · 1 problems (printed one per line, each with its gate) · 2 no carousel.json.
A figure problem ("numbers outside fact") is FINANCIAL: never render or publish past it (editor + GPT review 2026-12-19).
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))


def public_text(slide):
    import grammar
    return " ".join(grammar.words_of(slide))


def check(slug):
    d = ROOT / "studio/carousels" / slug
    cj = d / "carousel.json"
    if not cj.exists():
        return None
    spec = json.loads(cj.read_text())
    slides = spec.get("slides") or []
    notes = (d / "notes.md").read_text() if (d / "notes.md").exists() else ""
    out = {}
    daily_news = any(s.get("type") == "news" for s in slides)
    import edition
    import grammar
    if not daily_news and grammar.applies(slug, spec) and edition.applies(slug, spec):
        try:
            out["Edition copy"] = edition.problems(slug, spec, notes)
        except Exception as e:  # noqa: BLE001
            out["Edition copy"] = [f"couldn't be checked: {type(e).__name__} {str(e)[:100]}"]
    if not daily_news and grammar.applies(slug, spec):
        # token plan S5e (2026-12-22): the dek's length is in the spec, not the render. "Headline + dek" failed in 48 audit
        # runs from 19 Dec, 66 of its lines a dek sentence over the child-length limit, each found only after a full render.
        # The same grammar.dek_problems on the same slides the audit checks, without the rendered words (that part stays
        # in the audit).
        N = len(slides)
        dk = []
        for n, s in enumerate(slides, 1):
            if n < N - 1 and s.get("type") != "end":
                dk += grammar.dek_problems(n, s, None)
        out["Headline + dek"] = dk
    import carousel
    if not daily_news and slug not in carousel.FOLLOW3_GRANDFATHERED and len(slides) > 2:
        try:
            out["Follow on slide 3"] = carousel.follow3_problems(slug, slides)
        except Exception as e:  # noqa: BLE001
            out["Follow on slide 3"] = [f"couldn't be checked: {type(e).__name__} {str(e)[:100]}"]
    try:
        import script_check
        said = " ".join(public_text(s) for s in slides).replace("*", "")
        rb = script_check.rulebook(notes, said)
        if not spec.get("structure"):
            rb.append("carousel.json has no `structure` map {component: slide}")
        out["Script rulebook"] = rb
    except Exception as e:  # noqa: BLE001
        out["Script rulebook"] = [f"couldn't be checked: {type(e).__name__} {str(e)[:100]}"]
    caps = []
    for n, s in enumerate(slides, 1):
        if s.get("type") == "meme":
            continue
        for part in re.split(r"(?<=[.!?])\s+", public_text(s)):
            if carousel.allcaps(part.replace("*", ""), spec.get("acronyms", ())):
                caps.append(f"slide {n}: '{part[:40]}' (a real acronym? add it to carousel.json `acronyms`)")
        style = json.dumps(s)
        if re.search(r'"(letterSpacing|letter-spacing)"\s*:\s*"?(?!0(px|em)?")', style) or re.search(r'(?i)uppercase', style):
            caps.append(f"slide {n}: letter-spacing or uppercase in the spec")
    out["Type case"] = caps
    return {k: v for k, v in out.items() if v}


def _decap(text, extra):
    import carousel
    ok = carousel.ACRONYMS | set(extra)

    def one(m):
        w = m.group(0)
        if re.fullmatch(r"(?:fy|cy)(?:\d\d){1,2}", w):             # "FY2028-29" was once printed "fy2028-29" and saved so (E-454)
            return w.upper()
        if not w.isupper() or carousel.CAPS_OK.match(w) or w in ok or len(w) < 2:
            return w
        return w.capitalize() if m.start() == 0 or text[:m.start()].rstrip()[-1:] in ".!?:" else w.lower()
    return re.sub(r"(?<![A-Za-z])[A-Za-z]+\d*", one, re.sub(r"\b(?:NSE|BSE):\s*[A-Z0-9&-]+", lambda m: m.group(0).replace(" ", "\0"), text)).replace("\0", " ")


def notes_acronyms(notes):
    """the acronyms this post's own facts spell out ("Advanced Micro Devices (AMD)"), beside the house list — in brackets, so a
    shouted headline word never becomes one (rehearsal 2026-12-23: slide 2 printed "Amd shares sink 8%")"""
    rows = [ln for ln in notes.splitlines() if re.match(r"\s*\|?\s*[FS]\d+\b", ln)]
    said = [(ln.strip().strip("|").split("|") + [""])[1] for ln in rows]        # the fact itself, in its own sentence: "US PCE inflation"
    return sorted({w for ln in rows for w in re.findall(r"\(([A-Z]{3,6})\)", ln)}            # was printed "US pce prices" (E-202)
                  | {w for t in said if re.search(r"[a-z]{3}", t) and len(re.findall(r"\b[A-Z]{3,}\b", t)) <= 3 for w in re.findall(r"\b([A-Z]{3,5})s?\b", t)}        # "freezing of PANs" was printed "whose pan is flagged"
                  | {w for t in said if re.search(r"[a-z]{3}", t) for w in re.findall(r"\b[A-Z]{2}\b(?= [A-Z][a-z])", t)}        # "AE Group" was printed "Ae Group" (E-227)
                  | {w for t in said if re.search(r"[a-z]{3}", t) for w in re.findall(r"\b[A-Z][a-z]{2,} ([A-Z]{2})\b", t)})       # "Starnmeer BV" was printed "Starnmeer bv" (E-434)


def notes_names(notes):
    """names the facts print with a word in capitals: a bracketed one of several words ("(CP Plus)") or a hyphened one ("INDO-MIM").
    midday-2026-12-21-v2 had "the cp Plus maker" written over its repaired headline (E-192)"""
    rows = [ln for ln in notes.splitlines() if re.match(r"\s*\|?\s*[FS]\d+\b", ln)]
    found = {w for ln in rows for w in re.findall(r"\(([A-Z][\w&]*(?: [A-Z][\w&]*){1,3})\)|\b([A-Z]{2,}(?:-[A-Z]{2,})+)\b", ln) for w in w if w}
    return sorted(w for w in found if re.search(r"\b[A-Z]{2,}\b", w) and not w.isupper() or "-" in w)


def turn_line(spec, name):
    """the sentence that turns the reader to the next body block: the last body line of BODY 1's (for REHOOK 2: BODY 2's) last
    slide, else that slide's dek"""
    at = (spec.get("structure") or {}).get({"REHOOK 1": "BODY 1", "REHOOK 2": "BODY 2"}[name])
    at = at if isinstance(at, list) else [at]
    slides = spec.get("slides") or []
    if not at or not isinstance(at[-1], int) or not 0 < at[-1] <= len(slides):
        return ""
    s = slides[at[-1] - 1]
    body = [x for x in (s.get("copy") or s.get("bullets") or []) if isinstance(x, str) and len(x.split()) >= 4]
    return re.sub(r"\*[\^_]?([^*]+?)[\^_]?\*", r"\1", (body or [str(s.get("dek") or "")])[-1]).strip()


def set_again(slug, fixed):
    """slides whose words fix() just changed are set again: a render that starts at the review found the old words still in their
    pictures ("Tomorrow" on screen, "Monday" in the saved words, E-218) → "" or why not. Only pages of engine/compose.py"""
    import subprocess
    d = ROOT / "studio/carousels" / slug
    nums = sorted({int(m[1]) for x in fixed for m in [re.match(r"slide (\d+)\b", x)] if m and int(m[1]) > 1})
    page = d / "build/slides.html"
    if not nums or not page.is_file() or "engine/compose.py" not in page.read_text(errors="ignore")[:400]:
        return ""
    import art_direction
    art_direction.pages_now(slug, set(nums))
    r = subprocess.run([sys.executable, str(ROOT / "engine/compose.py"), slug, "--slides", ",".join(map(str, nums))], cwd=ROOT, capture_output=True, text=True)
    said = (r.stdout + r.stderr).strip()
    return "" if not r.returncode or "nothing to compose" in said else said[-200:]


def structure_lines(slug, spec=None):
    """the notes' HOOK and REHOOK lines name what the slides print now → what changed. A repair round needs it too: the review's own words
    took the rehook off a slide, the map still named it, and the whole repair was taken back (evening-2026-12-21-v5, E-399)"""
    import difflib
    import grammar
    import script_check
    d = ROOT / "studio/carousels" / slug
    np_, cj, done = d / "notes.md", d / "carousel.json", []
    if not np_.exists() or spec is None and not cj.exists():
        return []
    spec = spec if spec is not None else json.loads(cj.read_text())
    notes = np_.read_text()
    said = " ".join(public_text(sl) for sl in spec.get("slides") or []).replace("*", "")
    # line by line: a headline has no full stop, and joined to the paragraph under it the map named a sentence no slide prints (E-193)
    sentences = [x.strip() for sl in spec.get("slides") or [] for line in grammar.words_of(sl)
                 for x in re.split(r"(?<=[.!?])\s+|\n", line.replace("*", "")) if len(x.strip()) > 12]
    sn = script_check._norm(said)
    for k in ("HOOK", "REHOOK 1", "REHOOK 2"):
        m = re.search(rf"^({k}\b[^:\n]*:\s*)(.+)$", notes, re.M)
        if not m or script_check._norm(m.group(2).strip('"“”')) in sn:
            continue
        best = max(sentences, key=lambda x: difflib.SequenceMatcher(None, x.lower(), m.group(2).lower()).ratio(), default="")
        if best and difflib.SequenceMatcher(None, best.lower(), m.group(2).lower()).ratio() >= 0.55:
            notes = notes[:m.start(2)] + best + notes[m.end(2):]
            done.append(f"notes.md {k}: now the slide's own sentence “{best[:50]}”")
        elif k != "HOOK" and spec.get("plannedBy") == "editorial-coordinator" and (own_line := turn_line(spec, k)):
            # the plan's rehook sentence was on the slide until the slide-words call rewrote that slide (test 15's saved work,
            # rehearsed 2026-12-23): the map names the line that now stands in its place
            notes = notes[:m.start(2)] + own_line + notes[m.end(2):]
            done.append(f"notes.md {k}: now the turn printed on the slides “{own_line[:50]}”")
    if notes != np_.read_text():
        np_.write_text(notes)
    return done


def fix(slug):
    """the mechanical fixes, in place; returns what changed (one line each)"""
    import grammar
    d = ROOT / "studio/carousels" / slug
    cj = d / "carousel.json"
    if not cj.exists():
        return []
    spec = json.loads(cj.read_text())
    done = []
    own = notes_acronyms((d / "notes.md").read_text()) if (d / "notes.md").is_file() else []
    names = notes_names((d / "notes.md").read_text()) if (d / "notes.md").is_file() else []
    import carousel
    if new := sorted({*own, *(w for x in names for w in re.findall(r"\b[A-Z]{2,}\b", x))} - set(spec.get("acronyms") or ()) - carousel.ACRONYMS):
        spec["acronyms"] = sorted({*(spec.get("acronyms") or ()), *new})
        done.append("acronyms from the facts: " + ", ".join(new))
    if grammar.applies(slug, spec) and spec.get("slides"):
        import slide_build
        pack = slide_build.facts(slug)
        done += slide_build.plain_terms(slug, spec, pack, slide_build.layouts())
        # words written before engine/claims.py was there reach the render as they are: what code can put right never stops it (E-291)
        import claims
        done += claims.saved(spec, pack, lambda n: not slide_build.check_all(spec, [n], pack, slide_build.layouts()))
        import art_direction
        done += art_direction.fresh_copy(slug, spec, lambda n: slide_build.check_all(spec, [n], pack, slide_build.layouts()))
        done += slide_build.no_tags(spec)
        import deal_words
        done += deal_words.once(slug, spec, pack, lambda n: slide_build.check_all(spec, [n], pack, slide_build.layouts()).get(n))
        done += deal_words.mend(slug, spec, pack, None, lambda n: slide_build.check_all(spec, [n], pack, slide_build.layouts()).get(n))                       # saved words too: a lost “up to” stopped the render of a post code could mend (E-662)
    extra = spec.get("acronyms", ())

    def recap(text, extra):
        """…and a fact's acronym an earlier run took down goes back up ("Amd" → "AMD")"""
        text = _decap(text, extra)
        if own:
            text = re.sub(r"\b(" + "|".join(map(re.escape, own)) + r")\b", lambda m: m.group(0).upper(), text, flags=re.I)
        for name in names:
            text = re.sub(rf"\b{re.escape(name)}\b", name, text, flags=re.I)
        return text

    def walk(x, n, public=False):
        if isinstance(x, dict):
            for k in list(x):
                v = x[k]
                if k in ("letterSpacing", "letter-spacing") and str(v).strip() not in ("0", "0px", "0em", "normal"):
                    x.pop(k); done.append(f"slide {n}: letter-spacing {v} removed")
                elif k in ("textTransform", "text-transform") and "upper" in str(v).lower():
                    x.pop(k); done.append(f"slide {n}: uppercase removed")
                elif isinstance(v, str) and (k in grammar.PUBLIC or public and k == "text"):
                    new = recap(v, extra)
                    if new != v:
                        x[k] = new; done.append(f"slide {n}: '{v[:30]}' → '{new[:30]}'")
                else:
                    walk(v, n, public or k in grammar.PUBLIC)
        elif isinstance(x, list):
            for i, v in enumerate(x):
                if isinstance(v, str) and public:
                    new = recap(v, extra)
                    if new != v:
                        x[i] = new; done.append(f"slide {n}: '{v[:30]}' → '{new[:30]}'")
                else:
                    walk(v, n, public)
    for n, sl in enumerate(spec.get("slides") or [], 1):
        if sl.get("type") != "meme":
            walk(sl, n)
    import gift_nifty                    # a run that redoes only the render still starts with a new GIFT Nifty reading (test 16)
    was = json.dumps(spec)
    if gift_nifty.apply(slug, spec.get("slides") or []) and json.dumps(spec) != was:
        done.append("slide 2: GIFT Nifty is now this run's reading")
    if spec.get("plannedBy") == "editorial-coordinator" and spec.get("slides"):   # a cover finished before finish() did this (test 16)
        import cover_build
        if got := cover_build.hold_facts(spec["slides"][0], slug):
            done.append("slide 1 fact: now holds " + ", ".join(got))
    if done:
        cj.write_text(json.dumps(spec, indent=2, ensure_ascii=False) + "\n")
    return done + structure_lines(slug, spec)


def visual(slug):
    """the free visual preflight (Phase 7 P1): measure the slide and cover pages already written — with or without their art
    (a missing picture renders as an empty box, i.e. a placeholder) — for text outside the safe area, overlaps, gaps and the
    type ladder, before any Seedream image is bought. Slides the engine lays out itself are measured at the render."""
    import art_direction
    import carousel
    import spacing
    res = spacing.measure(slug)
    sp = [p for p in spacing.problems(res) if not re.search(r"(?i)broken|image|picture", p)]
    ladder = []
    for r in res:
        if "/posters/" not in str(r.get("source", "")):      # grammar slides have their own ladder (engine/grammar.py) at render
            continue
        items = [{"text": b["text"], "px": b["fs"]} for b in r["blocks"] if not b.get("svg") and not b.get("bleed")]
        bad = carousel.ladder_problems(items, art_direction.least_headline(slug)) if items else []
        if bad:
            ladder.append(f"slide {r['slide']}: " + ", ".join(bad[:4]))
    return {k: v for k, v in {"Spacing": sp, "Type ladder": ladder}.items() if v}


COPY_GATES = ("Edition copy", "Follow on slide 3", "Script rulebook", "Type case", "Headline + dek")


def copy_blockers(problems):
    """the copy problems that stop a full render (token plan S5b): every line of the copy gates, except a check that could
    not run ("couldn't be checked" never blocks — a broken checker must not stop a post)"""
    out = []
    for gate in COPY_GATES:
        for line in (problems or {}).get(gate) or []:
            if not str(line).startswith("couldn't be checked"):
                out.append(f"{gate}: {line}")
    return out


def financial(problems):
    return [p for v in problems.values() for p in v if re.search(r"numbers? outside fact|missing approved fact|cite must match|says more than its fact", p)]


def main():
    args = [x for x in sys.argv[1:] if x not in ("--fix", "--visual")]
    if len(args) != 1:
        sys.exit(__doc__)
    slug = args[0]
    if "--fix" in sys.argv:
        for line in fix(slug):
            print(f"fixed · {line}")
    got = check(slug)
    if got is not None and "--visual" in sys.argv:
        got.update(visual(slug))
    if got is None:
        print(f"preflight {slug}: no carousel.json yet")
        sys.exit(2)
    if not got:
        print(f"preflight {slug}: PASS (edition copy, follow slide 3, script rulebook, type case)")
        return
    for gate, items in got.items():
        for item in items:
            print(f"✗ {gate}: {item}")
    money = financial(got)
    print(f"preflight {slug}: {sum(map(len, got.values()))} problem(s)" +
          (f" — {len(money)} FINANCIAL: fix the copy or the facts before any render" if money else "") +
          " · fix in carousel.json / notes.md, then run preflight again (no render needed)")
    sys.exit(1)


if __name__ == "__main__":
    main()
