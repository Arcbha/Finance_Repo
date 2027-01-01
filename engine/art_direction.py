#!/usr/bin/env python3
"""engine/art_direction.py — three creative approaches inside the ONE existing creative call, and what code does with the answer.

Four switches in studio/model-routing.json economics.budget.phases, all off. Off, every caller below gets what it has today, byte for byte
(engine/test_art_direction.py, engine/test_art_direction_off.py). One post at a time: name it in phase_slugs.
  30_creative_approaches   the call sees six readable references instead of every saved picture, answers with an approach for each cover and
                           each inner picture, and gives its orders as data (picture_orders.py). picture_limits.py caps the purchases
  31_inner_settings        a scale, chart, list of steps or type-only slide is drawn by code (inner_slides.py)
                           BEFORE any picture is bought, and a full-page picture gets its page. Needs 30: it reads that answer's lines
  32_cover_placement       the words of the cover stand on calm ground, a box is the last resort (cover_place.py)
  33_attribution           prints where a line makes an authority do more than its fact says (attribution.py). Advisory

No switch adds a model call, a retry or a picture. An order that cannot be used falls back to the picture the plan already has.

    python3 engine/art_direction.py show <slug>            each picture order as it would be bought, the drawn slides, and the estimate
"""
import copy
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))
import picture_orders as orders  # noqa: E402

APPROACHES, INNER, PLACE, ATTRIBUTION = "30_creative_approaches", "31_inner_settings", "32_cover_placement", "33_attribution"
OPEN = "37_open_direction"                                                     # needs 30 and 31: engine/open_direction.py, engine/open_pages.py
WORDS = {"a": ("reference", "hybrid"), "c": ("direction", "hybrid")}          # option a is led by a saved picture, option c by the story

CHOICE = '''- First decide how this news should FEEL to the person it touches, before any object, and put one word in cover_spec "mood": triumph, gain, strain, alarm
  (people's money, jobs or access hurt), inquiry (something hidden or not proven), ruling, contest, accord, wait or explain. "Losses fell" is good news.
  Light, faces, weather, distance and energy of both options serve that feeling, and so does the personality of a reference you use: a festive or funny one
  never carries a loss, a probe or somebody's savings, and a grim one never a routine filing. None of the six fits: say none, and let the story lead.
- "approach" of each option, never the same for both. "reference": one of the six is sent and lends its arrangement, crop and way of making.
  "direction": nothing is sent, your words carry it all. "hybrid": one of the six is sent for materials, colours and light only; subject, view and
  arrangement are yours. Option a is reference or hybrid, option c direction or hybrid. Choose what tells this story best.
- A picture is ordered as data. "shows": the things and where each stands. "relations": 1 to 4 that a person can count or measure in the picture
  ("the ramp is four times as long as the stair is wide", "four cushions, only one of them wine"); an image model cannot follow steep, thin or huge.
  "visible": what must be whole and recognisable. "never": what the picture must not imply, with "so": what stands in the picture to rule it out
  ({"implies": "money already arriving", "so": "a wide band of dry floor lies between every closed door and its basin"}). An order about something
  only asked for, proposed or awaited has at least one. Code adds the space for the words, the colours and "no text".
- Never more than six of one thing (image models miscount), nor a percentage shown by a number of things. The telling detail stands far from the claim.
'''
FEELING = '''
Also add one top-level key: "feeling": {{"mood": "…", "second": "… or empty", "because": "<at most 10 words>"}}. How should this news feel to the person it
touches? One word of: {moods}. Judge what happened to somebody, not single words: losses that fell are good news, a rate cut can hurt a saver. Pictures are
chosen from it before anybody designs. A roundup takes the feeling of its lead story.
'''
MANY = '''- No feeling has one look. A serious story can be a documentary photograph, an engraving, one small thing in a large calm space, a collage or an object
  made by hand; not dark by default. Take the way of showing that fits THIS story; the two options differ in it.
- Tone, technique and idea are three separate decisions. The tone never picks the technique; a technique is no idea. The idea is what the
  reader did not expect and still understands at once: a metaphor that explains the fact, a surprising scale, two things that never stand together, an
  unusual crop or viewpoint, a small scene caught halfway. It says this story's own fact. Where the plain thing is itself the surprise, show it plainly.
'''
SHAPE = '''"approach": "reference|direction|hybrid", "art": {"order": {"medium": "…", "view": "…", "shows": "<≤ 60 words>", "relations": ["…"], "visible": ["…"],
        "never": [{"implies": "…", "so": "…"}]}, "ref": ["<one of the six paths, or empty for direction>"], "size": "1280x1600", "position": "50% 50%"},'''
SLIDES = ''' "orders": [{"slide": n, "approach": "…", "at": "upper|lower|full page", "medium": "…", "view": "…", "shows": "<≤ 50 words>", "relations": ["…"], "visible": ["…"],
   "never": [{"implies": "…", "so": "…"}], "teaches": "<what the reader learns that the words do not say>"}],
   one for each slide 2 to 7 that needs a new picture. Its approach: "reference" sends the finished cover for the same world and nearly the same view;
   "hybrid" sends it for materials and light only, from another view at eye level or close; "direction" sends nothing: name the subject, its materials and
   its setting in full. A new medium, or a view from above or far away, is always "direction".
   Each has its own composition, never the cover's; "at" varies. No warehouse, market, port or office as a stand-in: show the one thing the fact changes.
'''


def on(name, slug):
    import post_budget
    return post_budget.phase_on(name, slug)


def is_open(slug):
    return on(OPEN, slug) and on(APPROACHES, slug) and on(INNER, slug)


# ---------------------------------------------------------------- the creative call
def brief(slug, text, sheets, out=None):
    """today's brief and sheets → the brief with six references, three approaches and orders as data. Anything unexpected in today's brief
    keeps today's brief, and says so: a creative call is never lost to this"""
    import artwork_brief as ab
    try:
        got = ab.both(slug, *ab.shortlist.history(slug), out=out, today=(text, sheets), **({"span": True} if is_open(slug) else {}))
        if not got["shortlist"]["pictures"]:
            return text, sheets
        new = got["new"][0]
        new = ab.swap(new, "- The two options differ in at ", "least two of", CHOICE + "- The two options differ in at ")
        new = ab.swap(new, '"art": {"prompt"', "\n", SHAPE)
        hint = got["shortlist"].get("mood") or {}
        if hint.get("mood"):
            new = new.replace("- First decide how", feeling_line(hint) + "- First decide how", 1)
        if line := surprise(slug):
            new = new.replace("- First decide how", line + "- First decide how", 1)
        if line := covers_line(slug):
            new = new.replace("- A figure keeps its owner", line + "- A figure keeps its owner", 1)
        # a cover without a second line is the editor's wish (28 December) but no gate takes it yet, so it is not offered: offered on the 29th, it was
        # chosen, refused, and its repair refused too
        new = re.sub(r'"headline" \(no dek,.*?unless the claim says so\) · ', "", new, count=1, flags=re.S)
        new = new.replace("""- "approach" of each option""", MANY + """- "approach" of each option""", 1)
        new = new.replace("<the cover loop: one sentence naming what physically moves in THIS picture", "<the cover loop: one sentence naming what physically moves, a fifth of the picture or more "
                          "(arms alone are too little), in THIS picture", 1)
        a, b = new.index("   `SLIDE n: PICTURE |"), new.index("   `SLIDE n: SCALE |")      # pictures are orders; PAGE, a crop of the cover, is refused by a gate
        new = new[:a] + new[b:]
        new = ab.swap(new, "Then one line for each slide 2 to 8, in one of these forms", ", each figure", "Then, only for a slide that needs NO new picture, one line in one of these forms")
        new = ab.swap(new, 'a line `CHECK slide n: …`>"', "}", 'a line `CHECK slide n: …`>",\n' + SLIDES)
        new = new.replace("keys exactly color,\ncover_spec and strategy at the top level", "keys exactly color,\ncover_spec, strategy and orders at the top level")
        # the trial allowed headlines from 80 px (the editor, 28 December, "subject to later validation"); today's "Type ladder" gate refuses them, so
        # until that gate is changed a size it refuses is not offered: the answer would be sent back and paid for twice
        for was, now in (("headline size (80 to 96, or a hero of 118 to 140 for few words)", "headline size (96, or a hero of 118 to 140 for few words)"),
                         ("claim 80 to 96 px (96 where there is room) or ONE hero", "claim 96 px or ONE hero"), ("<80 to 96, or 118 to 140>", "<96, or 118 to 140>")):
            if was not in new:
                raise ValueError(f"no ‘{was[:40]}’")
            new = new.replace(was, now)
        if is_open(slug):
            import open_direction
            new = open_direction.brief(new, slug)
        import cover_assess
        import marks
        import told_pages
        if line := told_pages.ask(slug):                  # what each slide has to make plain, before how it looks (switch 41)
            new = new.replace("EXAMPLE color.json", line + "\nEXAMPLE color.json", 1)
        if line := marks.ask(slug):                       # the post's own companies as they are (switch 42)
            new = new.replace("EXAMPLE color.json", line + "\nEXAMPLE color.json", 1)
        if line := cover_assess.ask(slug):                # the two ideas are judged in the same answer (switch 39)
            new = new.replace("EXAMPLE color.json", line + "\nEXAMPLE color.json", 1)
        (Path(out or ROOT / "studio/carousels" / slug) / "artwork-shortlist.json").write_text(json.dumps(got["shortlist"], indent=1, ensure_ascii=False) + "\n")
        return new, got["new"][1]
    except (ValueError, OSError, KeyError) as e:
        print(f"art direction: today's brief is sent ({type(e).__name__}: {e})", file=sys.stderr)
        return text, sheets


def surprise(slug):
    """the plan's surprise for the creative call, in its own words. "" while its switch is off or the plan found none"""
    at = ROOT / "studio/carousels" / slug / "carousel.json"
    got = json.loads(at.read_text()).get("surprise") if on(ANGLE, slug) and at.is_file() else None
    return (f"- What a reader would not expect here, checked against the facts: \"{got['line']}\" One cover option may be built on it, in its picture and its claim. "
            f"Keep its certainty.\n") if got else ""


def recent_covers(slug):
    """→ ([{post, medium, view, shows, ground}] for the covers that won in the last posts, newest first, [posts whose cover has no order in words])"""
    import sameness
    rj = lambda p: json.loads(p.read_text()) if p.is_file() else {}  # noqa: E731
    reg, rows, unread = rj(sameness.PALETTE_REG), [], []
    for p in reversed(sameness.recent(slug, sameness.WINDOW)):
        spec, poster = rj(ROOT / f"studio/posters/{p}-cover/cover-spec.json"), rj(ROOT / f"studio/posters/{p}-cover/poster.json")
        o = next((x for x in spec.get("options") or [] if x.get("id") == (poster.get("chosenOption") or spec.get("chosen"))), {})
        order = (o.get("art") or {}).get("order") or {}
        if order.get("medium"):
            import likeness
            rows.append({"post": p, "words": likeness.ways(ROOT, p).get(1, {}).get("words", ""), **{k: str(order.get(k) or "") for k in ("medium", "view", "shows")}, "ground": next((r.get("ground") for r in reg.get(p, []) if r.get("slide") == 1), "")})
        else:
            unread.append(p)
    return rows, unread


def covers_line(slug):
    """the last covers in words, so that BOTH options are held against them before a picture is bought. The two options were only ever compared with each other,
    and all four covers of 29 and 30 December had a pink to lilac ground (E-638)"""
    rows, _ = recent_covers(slug)
    if not rows:
        return ""
    cut = lambda s, n: " ".join(s.split()[:n])  # noqa: E731
    return ("- RECENT COVERS that won. Hold BOTH options against each of these, not only against each other:\n"
            + "".join(f"  · {cut(r['medium'], 9)} | {cut(r['view'], 9)} | {cut(r['shows'], 16)}…" + (f" | ground {r['ground']}" if r["ground"] else "") + (f" | words at the {r['words']}" if r.get("words") and is_open(slug) else "") + "\n" for r in rows)
            + "  Each option tells its story in another way than they do, and differs from each in at least two of medium, view, scale and where the picture stands. A new object in the "
              "same kind of staged scene is no difference, and a ground of the same colour family is seen as the same post. Where the story is truly best told their way, keep it and say so in that option's \"why\". "
              "Facts and readable words come first.\n")


def like_a_recent_cover(slug, options):
    """[line] for an option whose medium AND view are those of a cover that won lately: a remark in the log, never a refusal or a second purchase"""
    rows, out = recent_covers(slug)[0], []
    angle = lambda o: {w for w, r in (("above", r"above|overhead|top[- ]down|bird"), ("close", r"\bclose\b|macro"), ("far", r"\bfar\b|\bwide\b|distan"), ("cut", r"cutaway|cross[- ]section"),  # noqa: E731
                                      ("level", r"straight on|straight-on|eye level|side view|side profile")) if re.search(r, str(o.get("view") or "").lower())}
    for o in options or []:
        order = (o.get("art") or {}).get("order") or {}
        for r in rows:
            if medium(order) and medium(order) == medium(r) and angle(order) & angle(r):
                out.append(f"option {o.get('id')}: {medium(order)}, {', '.join(sorted(angle(order) & angle(r)))}, as the cover of {r['post']}")
    return out


def feeling_line(hint):
    """what the six references were chosen for, and what a picture for it must not suggest"""
    import artwork_tone
    if hint.get("from") != "plan":
        return f"- The facts' words suggest {hint['mood']}; words are often wrong about this, so judge it yourself.\n"
    also = f", with some {hint['second']}" if hint.get("second") else ""
    why = f" ({hint['because']})" if hint.get("because") else ""
    return (f"- The plan calls this news {hint['mood']}{also}{why}, and the six references were chosen for that. Check it against the facts and write your own word "
            f"in \"mood\": the plan can be wrong. If yours differs, a reference that does not suit yours is left out.\n"
            f"- For {hint['mood']}: {artwork_tone.NEVER[hint['mood']]}.\n")


ANGLE = "36_story_surprise"
SURPRISE = '''
Also add "surprise": {{"facts": ["F..", "F.."], "line": "<at most 16 words>"}} and "visuals": ["…"]. For the surprise, lay the confirmed facts side by side
before you choose the angle: which two would a reader expect to move together, and don't? Sales up with tonnes flat, profit up with costs up, a price falling
on good news. The cover question, the insight and the first body slide then follow that pair. Its line keeps each fact's own certainty (a forecast stays
expected, a proposal proposed) and says that both are so, never that one causes the other unless a fact does. No such pair: leave "surprise" out, never
force one. The body then owes the reader two things more, where the facts hold them: the mechanism (what made the pair possible, as one slide) and
the other side (a confirmed cost, delay or risk that cuts against the headline, as one slide). No slide only tells the cover's figures again: slides 2 and 3
each add a comparison or the mechanism. Keep every word that limits a fact: scheduled, currently, reported, estimated. Cases reported in a year are not cases that
happened in it, and an amount reported or involved is not a loss. "visuals" = four to six plain nouns, in the singular, of things a camera could find in THIS story: its goods, its places, its tools, and for the two main ones
the everyday family each belongs to (basmati, food; container ship, ship).
'''


def fresh_copy(slug, spec, wrong):
    """a slide whose only body line says its own second line again: "The RBI said older frauds were re-reported." above "The RBI said older frauds were
    re-examined and reported again." (evening-2026-12-29-v4 slide 2, E-627). The closing line the plan wrote for that slide takes its place, when it
    has no figure, stands nowhere else and nothing is refused for it → notes"""
    if not on(ANGLE, slug):
        return []
    key = lambda x: {w[:6] for w in re.findall(r"[a-z]{4,}", re.sub(r"\bre-", "", str(x).lower()))}  # noqa: E731
    slides, out = spec.get("slides") or [], []
    for n, s in enumerate(slides[1:-1], 2):
        copy_, line = s.get("copy"), " ".join(str(s.get("openLine") or "").split())
        if not isinstance(copy_, list) or len(copy_) != 1 or not 4 <= len(line.split()) <= 16 or re.search(r"\d", line):
            continue
        said = key(copy_[0])
        if not said or max((len(said & key(x)) / len(said) for x in re.split(r"(?<=[.?!])\s+", str(s.get("dek") or ""))), default=0) < .7:
            continue
        printed = " ".join(str(v) for x in slides for k in ("heading", "title", "dek", "copy", "items", "rows") if (v := x.get(k)))
        if line.rstrip(".") in printed:
            continue
        before = set(map(str, wrong(n) or []))
        s["copy"] = [line]
        if set(map(str, wrong(n) or [])) - before:
            s["copy"] = copy_
            continue
        out.append(f"slide {n}: its body repeated its second line, the plan's own closing line stands there: {line}")
    return out


def insight_dek(slug, spec, todo, wrong):
    """the plan's own best line is asked for, checked for being there and printed nowhere: "Building an airport and keeping it on an airline's timetable are
    different things." stood in the file while slide 3 said "Indian retail investors … can't count every completed airport" (evening-2026-12-29-v3, E-624).
    It becomes that slide's second line, unless it carries a figure, says what another line says, or anything is refused that was not before"""
    got, slides = spec.get("insight") if isinstance(spec.get("insight"), dict) else {}, spec.get("slides") or []
    n, line = got.get("slide"), " ".join(str(got.get("line") or "").split())
    if not on(ANGLE, slug) or n not in todo or n not in (2, 3) or n >= len(slides) or not 5 <= len(line.split()) <= 16 or re.search(r"\d", line):
        return []
    s = slides[n - 1]
    was = str(s.get("dek") or "")
    key = lambda x: {w for w in re.findall(r"[a-z]{5,}", str(x).lower())}  # noqa: E731
    others = [x.get(k) for i, x in enumerate(slides, 1) for k in ("heading", "dek") if x.get(k) and (i, k) != (n, "dek")]
    if not was or was == line or re.search(r"\d", was) or any(len(key(line) & key(x)) > .6 * len(key(line)) for x in others):
        return []
    before, old = set(map(str, wrong(n) or [])), (s.get("dek"), dict(s.get("lockedCopy") or {}), s.get("whoTold"))
    s["dek"] = line if line[-1] in ".?!" else line + "."
    if "dek" in old[1]:
        s["lockedCopy"]["dek"] = s["dek"]
    if len(str(s.get("who") or "").split()) > 4:
        s["whoTold"] = True                          # the desk's own long note about the reader is no line for a slide (E-623)
    if set(map(str, wrong(n) or [])) - before:
        s["dek"], s["lockedCopy"] = old[0], old[1]
        s.pop("whoTold", None)
        if old[2] is not None:
            s["whoTold"] = old[2]
        if not old[1]:
            s.pop("lockedCopy")
        return []
    return [f"slide {n}: its second line is the plan's own insight: “{s['dek']}”"]


def ask_angle(slug):
    """two more keys in the answer the planner gives anyway"""
    if not on(ANGLE, slug):
        return ""
    import deal_words
    said = limits_said(slug)
    return deal_words.ask(slug) + SURPRISE.replace("{{", "{").replace("}}", "}") + ("The source limits its own figures. The slide whose figure one of these touches says so in its dek or body, in a few words and " + (f"with the date that {' or '.join(dated(slug))} gives" if dated(slug) else "without the limit's own dates or figures") + ", and the slide "
                                                             "before the last answers what the reader may and may not conclude:\n" + "".join(f"- {x}\n" for x in said) if said else "")


LIMIT_SAID = re.compile(r"(?i)\b(?:not|never) (?:be )?(?:directly |strictly |fully )?comparable\b|\bdo(?:es)? not (?:represent|include|reflect|mean|account for|cover)\b|\b(?:figures?|data|numbers?) (?:cover|exclude|include|are provisional)\b|"
                        r"\bdid not (?:provide|give|disclose|share|specify)\b[^.]*\b(?:break-?(?:up|down)|split)\b|\bbased (?:the|its|these) (?:figures?|data|numbers?) on\b|\bhad also included\b|\bprovisional (?:figures?|data|estimates?)\b|\bchange in (?:the )?(?:reporting|accounting|definition|methodology|base year)\b|\bsubject to (?:revision|audit)\b")


def limits_said(slug):
    """the sentences in which the sources limit their own figures, at most four. "Do not represent actual losses" and "may not be comparable" both stood in the
    article of evening-2026-12-29-v4 and reached no fact, so no slide could keep them (E-630)"""
    return [x for _, x in limits_from(slug)]


def limits_from(slug):
    """[(source id, sentence)]"""
    out = []
    for f in sorted((ROOT / "studio/carousels" / slug / "sources").glob("S*.md")):
        for x in re.split(r"(?<=[.!?])\s+", " ".join(f.read_text().split())):
            if LIMIT_SAID.search(x) and x not in [y for _, y in out]:
                out.append((f.stem, x if len(x) <= 260 else x[:257].rsplit(" ", 1)[0] + "…"))
    return out[:4]


def dated(slug):
    """the keys of the limits that stand in the facts with their dates (source_notes.py): a slide that needs one names its date"""
    at = ROOT / "studio/carousels" / slug / "facts.json"
    return [f["id"] for f in (json.loads(at.read_text()).get("facts") or [] if at.is_file() else []) if f.get("limits") and f.get("status") == "OK"]


def keep_angle(slug, plan, spec):
    """a pair stands on two confirmed facts, and its line is no surer than they are; anything else is dropped, never a reason to ask again"""
    if not on(ANGLE, slug):
        return
    import story_line
    if story_line.on(slug) and (line := story_line.closing(plan)):
        spec["closing"] = line                               # what comes next, for the slide words to be held against (E-686)
    if story_line.on(slug):
        import worth
        worth.keep(plan, spec)                               # what the reader asks, and which slides answer it (E-696)
    spec["visuals"] = [str(v).strip().lower()[:30] for v in plan.get("visuals") or [] if isinstance(v, str) and v.strip()][:6]
    got = plan.get("surprise") if isinstance(plan.get("surprise"), dict) else {}
    path = ROOT / "studio/carousels" / slug / "facts.json"
    pack = {f.get("id"): f for f in (json.loads(path.read_text()).get("facts") or [] if path.is_file() else []) if f.get("status") == "OK"}
    ids, line = list(dict.fromkeys(got.get("facts") or [])), " ".join(str(got.get("line") or "").split())
    if len(ids) == 2 and all(i in pack for i in ids) and line:
        import claims
        ahead = any(claims.FORECAST.search(str(pack[i].get("text"))) for i in ids)
        if not ahead or claims.HEDGE.search(line):
            spec["surprise"] = {"facts": ids, "line": line}


def ask_feeling(slug):
    """one more key in the answer the planner gives anyway: no call of its own, and never a reason to ask the planner again"""
    if not on(APPROACHES, slug):
        return ""
    import artwork_tone
    return FEELING.format(moods=", ".join(f"{k} ({v[0]})" for k, v in artwork_tone.MOODS.items()))


def keep_feeling(slug, plan, spec):
    """the plan's feeling into carousel.json, where artwork_tone.known reads it before the six references are chosen"""
    if on(APPROACHES, slug):
        import artwork_tone
        if said := artwork_tone.sound(plan.get("feeling")):
            spec["feeling"] = said


def felt(slug, reply):
    """the creative call's word beside the plan's → (what is recorded, the references that are wrong for the creative call's word)"""
    import artwork_tone
    was = artwork_tone.known(slug)
    said = str((reply.get("cover_spec") or {}).get("mood") or "").strip().lower()
    row = {"plan": was["mood"] if was["from"] == "plan" else "", "words": was["mood"] if was["from"] == "words" else "", "creative": said}
    if said not in artwork_tone.MOODS or said == was["mood"]:
        return {**row, "agree": said == was["mood"]}, {}
    facts = ROOT / "studio/carousels" / slug / "facts.json"
    text = " ".join(artwork_tone.confirmed(json.loads(facts.read_text()).get("facts") or [])) if facts.is_file() else ""
    m, cards, wrong = {**was, "mood": said, "second": ""}, artwork_tone.cards(), {}
    for o in (reply.get("cover_spec") or {}).get("options") or []:
        for r in ((o.get("art") or {}).get("ref") or []) if isinstance(o, dict) and isinstance(o.get("art"), dict) else []:
            pid = Path(str(r)).parent.name
            pid = next((i for i in (pid, pid.removeprefix("bm-")) if i in cards), None)
            if pid and artwork_tone.fit(cards[pid], m, text) == 0:
                wrong[r] = pid
    return {**row, "agree": False, "left_out": sorted(wrong.values())}, wrong


MIDDLE = 34                    # % of the cover left for the picture between the words above and the words below


def empty_side(o):
    """("top"|"bottom", %) of the cover its words need, from the boxes the answer itself placed; ("both", top %, foot %) when they stand at both
    ends; None when they leave the picture less than MIDDLE % (E-618: a headline above and one line below used to ask for no space at all)"""
    import cover_build as cb
    rows = [cb.box(o[k], k) for k in ("label", "claim", "dek") if isinstance(o.get(k), dict) and (o[k].get("lines") or o[k].get("text"))]
    if not rows:
        return None
    low, high = max(y + h for _, y, _, h in rows), min(y for _, y, _, _ in rows)
    top, foot = round(100 * (low + 40) / cb.H), round(100 * (cb.H - high + 40) / cb.H)
    if min(top, foot) <= 66:
        return ("top", top) if top <= foot else ("bottom", foot)
    rows.sort(key=lambda r: r[1])
    gaps = [(rows[i + 1][1] - max(y + h for _, y, _, h in rows[:i + 1]), i) for i in range(len(rows) - 1)]
    gap, i = max(gaps, default=(0, 0))
    if gap <= 0:
        return None
    top, foot = round(100 * (max(y + h for _, y, _, h in rows[:i + 1]) + 40) / cb.H), round(100 * (cb.H - rows[i + 1][1] + 40) / cb.H)
    return ("both", top, foot) if 100 - top - foot >= MIDDLE else None


def on_ladder(opt):
    """the cover's sizes on the gate's own steps (label 28, dek 44, claim 96 or a hero from 118): a repair that wrote the missing line at 40 px and
    set the claim to 100 was refused whole, and with it a good answer of 38,084 tokens (evening-2026-12-29-v3)"""
    out = []
    for k, want in (("label", lambda px: 28), ("dek", lambda px: 44), ("claim", lambda px: px if px >= 118 else 118 if px > 112 else 96)):
        b = opt.get(k)
        px = b.get("size") if isinstance(b, dict) else None
        if isinstance(px, (int, float)) and px != want(px) and (k != "claim" or px > 80):
            b["size"] = want(px)
            out.append(f"{opt.get('id')}: {k} {px} px is set at {b['size']}, the nearest step the type gate takes")
    return out


def answer(reply, slug):
    """before the answer is checked: each cover order becomes the prompt the engine buys with. → [what was settled]; nothing here fails an answer
    that today's checks would take, except an order that says nothing"""
    color, done = reply.get("color") if isinstance(reply.get("color"), dict) else {}, []
    used = set()
    import cover_assess
    if cover_assess.on(slug):
        cover_assess.take(reply)
    row, wrong = felt(slug, reply)
    if row["creative"]:
        reply["feeling"] = row
    if row["creative"] and not row["agree"]:
        done.append(f"the plan's feeling was {row['plan'] or row['words'] or 'not given'}, the creative call's is {row['creative']}")
    for opt in (reply.get("cover_spec") or {}).get("options") or []:
        if not isinstance(opt, dict):
            continue
        done += on_ladder(opt)
        dek = opt.get("dek") if isinstance(opt.get("dek"), dict) else {}
        if isinstance(dek.get("lines"), list) and dek["lines"] and isinstance(dek["lines"][0], str):
            import repair_round
            if (new := repair_round.plural(dek["lines"][0])) != dek["lines"][0] and len(new) <= max(41, *map(len, map(str, dek["lines"]))):
                dek["lines"][0] = new
                done.append(f"{opt.get('id')}: the second line says which things it counts: “{new}”")
        if not isinstance((opt.get("art") or {}).get("order"), dict):
            continue
        art, may = opt["art"], WORDS.get(opt.get("id"), orders.APPROACHES)
        wanted = opt.get("approach")
        if gone := [r for r in art.get("ref") or [] if r in wrong]:
            art["ref"] = [r for r in art["ref"] if r not in wrong]
            done.append(f"{opt.get('id')}: {', '.join(wrong[r] for r in gone)} does not suit {row['creative']}: the story leads, nothing is sent")
        if is_open(slug):                                  # either option may borrow a technique, and says where it will be seen
            done += keeps_scope(slug, opt)
            done += open_order(slug, opt, color)
            continue
        approach = next((x for x in (wanted, *may) if x in may and x not in used), may[0])
        if not art.get("ref") and approach != "direction":
            approach = "direction"
        if approach == "direction":
            art["ref"] = []
        used.add(approach)
        if approach != wanted:
            done.append(f"{opt.get('id')}: approach {wanted} → {approach}")
        o, notes, lacks = orders.tidy({**art["order"], "approach": approach}, inner=False)
        opt["approach"], art["order"] = approach, o
        if isinstance(opt.get("coverTest"), dict):
            opt["coverTest"]["approach"] = approach        # a story-led cover may say that no saved picture helped (carousel.artwork_problems)
        done += [f"{opt.get('id')}: {x}" for x in notes]
        if "shows" in lacks:
            continue                                   # no prompt: cover_build.problems names it, as it does today
        if lacks:
            done.append(f"{opt.get('id')}: the order has no {', '.join(lacks)}")
        space = empty_side(opt)
        if not space:
            done.append(f"{opt.get('id')}: its words leave no clear room for the picture: they may cover the subject")
        art["prompt"] = orders.text(o, color, orders.own_ground(color, opt.get("id")) or ground(color, 1), space)
    import marks
    return done + marks.cover(slug, reply)                 # the companies' own marks, switch 42


def keeps_scope(slug, opt):
    """a cover on the planned cover's figure keeps whose forecast it is, that it was reported, and the period compared. The plan's own second line, which the desk
    has passed, comes back for one that dropped them; what even that does not give is a fault of the option (cover_quality.problems), never a silent loss (E-646)"""
    import word_parity
    at = ROOT / "studio/carousels" / slug / "carousel.json"
    planned = (json.loads(at.read_text()).get("slides") or [{}])[0] if at.is_file() else {}
    opt.pop("leavesOut", None)
    import deal_words
    import headline
    import slide_build
    mended = [x for x in [headline.cover(slug, opt)] if x] + deal_words.cover(slug, opt, slide_build.facts(slug)) if deal_words.on(slug) else []
    lost, line, claim = word_parity.scope(planned, opt), " ".join(str(planned.get("dek") or "").split()), opt.get("claim")
    if not lost or not isinstance(claim, dict):
        return mended
    rows = [""]
    for w in line.split():
        rows = rows[:-1] + [f"{rows[-1]} {w}".strip()] if len(rows[-1]) + len(w) < 40 else rows + [w]
    size, tall = claim.get("size") or 96, len(claim.get("lines") or [])
    old = opt.get("dek") if isinstance(opt.get("dek"), dict) else {"x": claim.get("x", 60), "y": round(claim.get("y", 200) + tall * size * (claim.get("lineHeight") or 1.04) + 40), "w": claim.get("w", 960), "size": 44, "ink": claim.get("ink") or "type"}
    new = {**opt, "dek": {**{k: v for k, v in old.items() if k != "emph"}, "lines": rows}}
    left = word_parity.scope(planned, new)
    if line and len(left) < len(lost):
        opt["dek"] = new["dek"]
    else:
        left = lost
    if left:
        opt["leavesOut"] = left
    return mended + [f"{opt.get('id')}: its words left out {', '.join(lost)}" + (f": the plan's second line stands there: “{line}”" if opt.get("dek") == new["dek"] else "")]


def open_order(slug, opt, color):
    """a cover order of switch 37 → its prompt, its borrowed picture and what was settled"""
    import cover_build as cb
    import open_direction as od
    art = opt["art"]
    o, notes, lacks = od.tidy({**art["order"], "approach": opt.get("approach") if opt.get("approach") in orders.APPROACHES else "direction"}, inner=False)
    b = o.get("borrow") or {}
    ref = od.lend(slug, b["from"], od.six(slug)) if b else None
    if b and not ref:
        notes.append(f"{b['from']} is not one of the six: nothing is borrowed")
        o.pop("borrow")
    art["ref"] = [ref] if ref else []
    opt["approach"] = o["approach"] = ("hybrid" if o["approach"] == "direction" else o["approach"]) if ref else "direction"
    art["order"] = o
    opt["inkOn"] = "picture"                              # the palette's first ground stands under no word of a picture that fills the page
    if isinstance(opt.get("coverTest"), dict):
        opt["coverTest"]["approach"] = o["approach"]
    if "shows" in lacks:
        return [f"{opt.get('id')}: {x}" for x in notes]
    ink = cb.ink(color, (opt.get("claim") or {}).get("ink") or "type")
    dark = od.lightness(ink) > 60 if isinstance(ink, str) and re.fullmatch(r"#[0-9A-Fa-f]{6}", ink) else None
    art["prompt"] = od.text(o, color, orders.own_ground(color, opt.get("id")) or ground(color, 1), empty_side(opt), dark=dark)
    return [f"{opt.get('id')}: {x}" for x in notes + ([f"the order has no {', '.join(lacks)}"] if lacks else [])]


def ground(color, n):
    import compose
    try:
        return compose.tokens(color, {}, n)["ground"]
    except (KeyError, TypeError, ValueError, IndexError):
        return None


def keep(slug, reply):
    """after a sound answer is saved: the inner orders beside it, for the art stage"""
    d = ROOT / "studio/carousels" / slug
    for line in like_a_recent_cover(slug, (reply.get("cover_spec") or {}).get("options")):
        print("cover like a recent one:", line)
    import cover_assess
    try:
        cover_assess.keep(slug, reply)
    except (ValueError, KeyError, TypeError, AttributeError, OSError) as e:      # observing never costs a post its cover
        print(f"cover assessment not written ({type(e).__name__}: {e})", file=sys.stderr)
    got = [o for o in reply.get("orders") or [] if isinstance(o, dict)]
    (d / "picture-orders.json").write_text(json.dumps({"orders": got, **({"feeling": reply["feeling"]} if reply.get("feeling") else {})}, indent=1, ensure_ascii=False) + "\n")


# ---------------------------------------------------------------- the inner slides, before a picture is bought
KEPT = ("art", "artRefs", "artSize", "drawn", "pictureOrder", "chromeColors")


def chosen(slug):
    """the cover the slides belong to → (its option, its picture's path or None)"""
    pdir = ROOT / "studio/posters" / f"{slug}-cover"
    rj = lambda p: json.loads(p.read_text()) if p.is_file() else {}  # noqa: E731
    spec, poster = rj(pdir / "cover-spec.json"), rj(pdir / "poster.json")
    pick = poster.get("chosenOption") or spec.get("chosen")
    o = next((x for x in spec.get("options") or [] if x.get("id") == pick), {})
    src = poster.get("seedreamAsset") or poster.get("artworkReference") or (o.get("art") or {}).get("src")
    return o, src if src and (ROOT / src).is_file() else None


def reference_copy(slug, src):
    """the cover's picture as a JPEG no wider than 1280 px: the bought PNG can pass the provider's limit for a reference"""
    from PIL import Image
    out = ROOT / "studio/carousels" / slug / "assets/cover-reference.jpg"
    out.parent.mkdir(parents=True, exist_ok=True)
    if not out.is_file() or out.stat().st_mtime < (ROOT / src).stat().st_mtime:
        im = Image.open(ROOT / src).convert("RGB")
        im.thumbnail((1280, 1600))
        im.save(out, "JPEG", quality=92)
    return out.relative_to(ROOT).as_posix()


def prepare(slug, spec, nums=None):
    """called by slide_build.art before it buys: which slides code draws, and the order of each picture that is left. Runs again on a resumed
    post without changing what is settled: a slide that has its picture or its order keeps it. → [what was done]"""
    d, done = ROOT / "studio/carousels" / slug, []
    rj = lambda p: json.loads(p.read_text()) if p.is_file() else {}  # noqa: E731
    color, slides = rj(d / "color.json"), spec["slides"]
    facts = rj(d / "facts.json").get("facts") or []
    _, cover = chosen(slug)
    done += told_first(slug, spec, color, facts, nums)
    drawn = settings(slug, spec, color, facts, cover) if on(INNER, slug) else {}
    for n, g in sorted(drawn.items()):
        s = slides[n - 1]
        if s.get("seedreamAssets") or nums and n not in nums:
            continue
        if g.get("html") and s.get("drawn") != g["job"]:
            s["drawn"], s["medium"] = g["job"], "chart"
            if n == 3 and not s.get("art") and is_open(slug):          # gate "Follow on slide 3" asks what stands behind its words; no picture is ordered for this page
                s["art"] = f"No picture: code draws the slide's own {'figures' if g['job'] in ('SCALE', 'CHART', 'NUMERAL') else 'words'} as the page"
            s["labels"] = g["labels"] if "labels" in g else drawn_words(g["html"])          # what the drawing prints is part of the slide's script (gate "Script words only")
            done.append(f"slide {n}: {g['job']} drawn by code, no picture is bought")
        elif g.get("why"):
            s["undrawn"] = g["job"]                       # the slide writer's own picture line is no answer to a drawing (evening-2026-12-29-v2, slide 6)
            done.append(f"slide {n}: {g['job']} not drawn: {g['why']}")
    if not on(APPROACHES, slug):
        return done
    for o in rj(d / "picture-orders.json").get("orders") or []:
        n = o.get("slide")
        if not isinstance(n, int) or not 2 <= n < len(slides) or nums and n not in nums:
            continue
        s = slides[n - 1]
        if s.get("drawn") or s.get("toldBy") or s.get("seedreamAssets") or s.get("pictureOrder"):
            continue
        opened = is_open(slug)
        if opened:
            import open_direction as od
            import open_pages
            page = str(o.get("page") or "").strip().lower()
            o, notes, lacks = od.tidy(o)
            o["page"] = page if page in open_pages.PICTURE else ""
            if o["page"] == "bleed" and s.get("block") == "rows":      # open_pages.bleed never sets a table on a picture: a tall one was bought and cut to a strip (E-676)
                notes.append("the bleed page is not used: a table needs an even ground")
                o["page"], o["at"] = "", "lower"
            if o["page"] and o["page"] != "bleed":          # its words are tried on the page before the picture is bought in that shape
                _, why = open_pages.make(o["page"], n, slides, color, d, "none.png")
                if why:
                    notes.append(f"the {o['page']} page is not used: {why}")
                    o["page"] = ""
        else:
            o, notes, lacks = orders.tidy(o)
        done += [f"slide {n}: {x}" for x in notes] + [f"slide {n}: more than an image model counts right, the review looks: {x}" for x in orders.uncountable(o)]
        if lacks:
            done.append(f"slide {n}: its order has no {', '.join(lacks)}: the planned picture is bought instead" if not (why := refuse(slug, spec, n, color, facts)) else
                        f"slide {n}: its order has no {', '.join(lacks)}, and the planned picture is not bought: {why}")
            continue
        import deal_words
        if deal_words.on(slug) and (note := deal_words.counted(o, str(s.get("fact") or ""))):
            done.append(f"slide {n}: {note}")
        if deal_words.on(slug):
            done += [f"slide {n}: “{x}” is in no fact: several, not a count" for x in orders.loosen(o, str(s.get("fact") or ""))]
        if o["at"] == "full page" and not on(INNER, slug):
            o["at"] = "upper"
        full = o["at"] == "full page"
        refs = [reference_copy(slug, cover)] if cover and o["approach"] != "direction" else []
        if opened and o.get("borrow"):
            lent = od.lend(slug, o["borrow"]["from"], od.six(slug))
            if lent:
                refs = [lent]                             # one reference at a time: two pull a picture both ways
            else:
                o.pop("borrow")
        if not refs or opened and o.get("borrow"):
            o["approach"] = "direction"
        if opened:
            many = len(s.get(slide_list(s)) or []) >= 3
            shape = o["page"] if o["page"] == "rail" else None if full else "strip" if many else "band"
            s["art"] = od.text(o, color, ground(color, n), ("top", words_need(s)) if full else None, shape)
            s["artRefs"], s["pictureOrder"] = refs, o
            s["artSize"] = open_pages.PICTURE.get(o["page"]) or orders.PLACES[o["at"]]
            s["composition"] = {"upper": "top", "lower": "bottom"}.get(o["at"], "top")
            if kind := medium(o):
                s["medium"] = kind
            done.append(f"slide {n}: {o['page'] or o['at']}" + (", borrows: " + o["borrow"]["technique"][:60] if o.get("borrow") else ""))
            continue
        s["art"] = orders.text(o, color, ground(color, n), ("top", words_need(s)) if full else None,
                               wide=False if full else "strip" if len(s.get(slide_list(s)) or []) >= 3 else True)
        s["artRefs"], s["artSize"], s["pictureOrder"] = refs, orders.PLACES[o["at"]], o
        s["composition"] = {"upper": "top", "lower": "bottom"}.get(o["at"], "top")
        if kind := medium(o):
            s["medium"] = kind
        done.append(f"slide {n}: {o['approach']}, {o['at']}")
    import told_pages
    if told_pages.on(slug):
        for n, s in enumerate(slides, 1):
            if s.get("pictureOrder") and not s.get("seedreamAssets"):
                s["artFor"] = told_pages.stands_on(s, facts, next((o for o in orders_of(d) if isinstance(o, dict) and o.get("slide") == n), None) or s["pictureOrder"])
    done += unrelated(slug, spec, color, facts, cover, nums)
    waits = open_facts(slides, facts)
    done += [f"slide {n}: its fact is only asked for, proposed or awaited, and its order does not say what the picture must not imply"
             for n in waits if slides[n - 1].get("pictureOrder") and not slides[n - 1]["pictureOrder"]["never"]]
    return done


def refuse(slug, spec, n, color, facts):
    """switch 41: the last question before money, for an order, the plan's own picture, a resumed and a corrected slide alike. A picture that is refused is cleared and the slide gets a page of its
    own words → "" or why"""
    import told_pages
    if not told_pages.on(slug) or not 1 < n < len(spec["slides"]):
        return ""
    asked = orders_of(ROOT / "studio/carousels" / slug)
    if not (why := told_pages.may_buy(slug, spec, n, facts, asked)):
        return ""
    s = spec["slides"][n - 1]
    if not s.get("toldBy"):
        s["toldBy"] = {"held": True, "why": why}
        g = told_pages.settings(slug, spec, color, facts, asked, [n]).get(n)
        s.pop("toldBy")
        told_pages.settle(s, g or {"job": "TYPE ONLY", "reason": why, "moved": ()}, facts, next((o for o in asked if isinstance(o, dict) and o.get("slide") == n), None), held=True)
    return why


def told_first(slug, spec, color, facts, nums=None):
    """switches 41 and 42, before any order is written out: a slide whose point is exact gets its page, one whose picture would say nothing of it gets none, and the post keeps to
    its own few grounds. A slide that has its picture already is not touched. → what was done"""
    import marks
    import told_pages
    d, out = ROOT / "studio/carousels" / slug, []
    if marks.on(slug):
        who = marks.subjects(spec, facts)
        out += [f"no mark: {x}" for x in who["gaps"]]
        if moved := marks.carry(color, spec, who):
            out += moved
            (d / "color.json").write_text(json.dumps(color, indent=1, ensure_ascii=False) + "\n")
    if not told_pages.on(slug):
        return out
    at = d / "picture-orders.json"
    asked = json.loads(at.read_text()).get("orders") or [] if at.is_file() else []
    slides = spec["slides"]
    out += [f"slide {n}: its words, its fact or its order changed since: judged anew" for n in told_pages.reopen(slides, facts, asked, nums)]
    by = {o.get("slide"): o for o in asked if isinstance(o, dict)}
    for n, g in sorted(told_pages.settings(slug, spec, color, facts, asked, nums).items()):
        told_pages.settle(slides[n - 1], g, facts, by.get(n), (slides[n - 1].get("toldBy") or {}).get("held"))
        out.append(f"slide {n}: no picture is ordered: {g['reason']}" + (f" ({g['job'].lower()} page)" if g.get("html") else ""))
    return out


def slide_list(s):
    return next((k for k in ("rows", "bullets", "items") if isinstance(s.get(k), list) and s[k]), "")


GENERIC = re.compile(r"(?i)\btrading (?:screen|floor|desk|terminal|hall|room|workstation|phone)s?\b|\b(?:price|equity|share|stock)[- ](?:price )?(?:market )?(?:screen|ticker)s?\b|"
                     r"\b(?:dealing|broker(?:'s|’s)?) desks?\b|\bskyline\b|\bticker boards?\b|\boffice (?:building|exterior|tower|district|block|entrance)s?\b|"
                     r"\b(?:staff|employees|worker|workers|team)\b[^:]{0,40}\b(?:office|desk|screens?|meeting)\b|\bmeeting (?:table|room)\b|"
                     r"\b(?:warehouses?|godowns?|loading (?:bay|dock)s?|(?:market|factory|shop|mill) (?:floor|interior|hall)s?|(?:container|cargo) (?:port|yard|terminal)s?|gantry cranes?)\b")
HOUSE = re.compile(r"(?i)\b(?:stock exchange|exchange(?:'s|’s)?|bse(?:'s|’s)?|nse(?:'s|’s)?) (?:building|facade|headquarters|exterior|entrance|tower)")


def stock_scene(s):
    """the plan's picture for this slide when it could stand on any market story, else "". The exchange's own house is no stock scene where the
    slide is about the exchange; a named institution's building never is"""
    subject = str(s.get("artFact") or s.get("art") or "").split(":")[0][:160]
    said = json.dumps([s.get(k) for k in ("kicker", "heading")], ensure_ascii=False)
    m = GENERIC.search(subject) or not re.search(r"(?i)\b(?:BSE|NSE|exchange)\b", said) and HOUSE.search(subject)
    return " ".join(subject.split()) if m else ""


def unrelated(slug, spec, color, facts, cover, nums=None):
    """a slide the creative call ordered nothing for would get the plan's own picture. When that is a trading screen, an office or a skyline it
    teaches nothing: the slide is set in type instead, three a post at most. → what was done"""
    out, slides = [], spec["slides"]
    for n, s in enumerate(slides, 1):
        if not 2 <= n < len(slides) or nums and n not in nums or s.get("type") == "end" or not s.get("art") or s.get("drawn") or s.get("seedreamAssets") or s.get("pictureOrder"):
            continue
        scene = stock_scene(s) or (f"a {s['undrawn'].lower()} that could not be drawn" if s.get("undrawn") else "")
        if not scene:
            continue
        got, why = {}, "the drawn pages are switched off"
        if on(INNER, slug):
            s["drawn"], s["unrelated"] = "TYPE ONLY", scene
            got = settings(slug, spec, color, facts, cover).get(n) or {}
            why = got.get("why") or "no page came"
        if got.get("html"):
            s["labels"] = drawn_words(got["html"])
            out.append(f"slide {n}: “{scene[:60]}” could stand on any market story: set in type, no picture is bought")
        else:
            s.pop("drawn", None); s.pop("unrelated", None)
            out.append(f"slide {n}: LOOK AT THIS: “{scene[:60]}” could stand on any market story and is bought all the same: {why}")
    return out


# ---------------------------------------------------------------- what the one existing review is told about the pictures
def tells_limit(slug, lines):
    """do these words carry one of the limits the source puts on its own figures? Three shared words, on a post of switch 30 only"""
    if not lines or not on(APPROACHES, slug):
        return False
    key = lambda x: {w[:6] for w in re.findall(r"[a-z]{5,}", str(x).lower())}  # noqa: E731
    said = [key(x) for x in limits_said(slug)]
    return any(len(key(x) & k) >= 3 for x in (lines if isinstance(lines, list) else [lines]) for k in said)


def review_notes(slug, spec):
    """lines for the desk pack: what every bought picture had to show, and the points the creative call left open. The review looks at the slides
    anyway, so this costs its input tokens and no call. [] while the switch is off"""
    if not on(APPROACHES, slug):
        return []
    import attribution
    import picture_limits
    rows = [r["slide"] for r in picture_limits.bought(ROOT, slug)]
    again, out = len([n for n in rows if n != 1]) - len({n for n in rows if n != 1}), []
    for n, s in enumerate(spec.get("slides") or [], 1):
        o = s.get("pictureOrder")
        if not o or s.get("drawn"):
            continue
        out.append(f"- slide {n}{' (already corrected once: it stays as it is)' if rows.count(n) > 1 else ''}: {'; '.join(told(o))}" + (f". It should teach: {o['teaches']}" if o.get("teaches") else ""))
    lent = [n for n, s in enumerate(spec.get("slides") or [], 1) if (s.get("pictureOrder") or {}).get("borrow") and not s.get("drawn")]
    if is_open(slug) and (cover := ((chosen(slug)[0] or {}).get("art") or {}).get("order")):
        out.insert(0, f"- slide 1, the cover (look only: never ask for a new cover picture here): {'; '.join(told(cover))}")
        lent = [1, *lent] if cover.get("borrow") else lent
    if out:
        out = ["", *([f"Slides {', '.join(map(str, lent))} borrow a technique from a saved picture: give their rows below one more key, \"borrowed\": \"clear\", \"faint\" or \"absent\", for "
                      "whether a reader would see that technique in the finished picture. It is a record, never a fix."] if lent else []), "## What each picture was ordered to show", "Add to \"desk\" a key \"pictures\": one row for each line below whose slide you are shown, {\"slide\": n, \"saw\": "
               "\"<the things in the order, counted as they stand in the picture, at most 14 words>\", \"match\": \"match, mismatch or unknown\", \"point\": \"kept or lost\"}. Count first, then judge: \"lost\" when the "
               "difference hides or changes what the picture was there to teach. Also \"lost\": a counted ratio a reader would take for a statistic that no fact gives. "
               "Compare each slide's picture with its line and count what can be counted. Differences that still tell the same fact are fine and are not "
               "named. A thing cut off by the edge of its frame, so that it can no longer be told, counts as missing. A picture is WRONG when a missing or miscounted thing makes it tell another fact, contradicts a figure on the slide, or loses the one change it was there "
               "to show. " + ("The post has had all its corrected pictures: name no other." if again >= picture_limits.AGAIN_POST else
               f"Name at most {picture_limits.AGAIN_POST - again}, the worst first, among your fixes, as {{\"slide\": n, \"change\": \"Regenerate the picture with <what has to stand in it, counted, and where>\"}}. "
               "A wrong word or figure comes before a wrong picture."), *out]
    out += ["", "## Two house rules that differ for this post", "The editor has retired the return of the cover's character on the third slide: do not ask for it and do not name its absence. "
            "A `who` of more than four words is the desk's own note: it need not stand on a slide, and no line you write repeats it."]
    facts = ROOT / "studio/carousels" / slug / "facts.json"
    facts = [f for f in (json.loads(facts.read_text()).get("facts") or [] if facts.is_file() else []) if f.get("status") == "OK"]
    odd = []
    for n, s in enumerate(spec.get("slides") or [], 1):
        for x in attribution.sentences(s):
            if any(len((w := str(f.get("who") or "")).split()) > 4 and w.lower() in x.lower() for f in facts):
                odd.append(f"- slide {n} prints the desk's own note about who the reader is, which is no sentence for a reader: “{x}”")
            if re.search(r"\b(?:yet to (?:start|begin|open|launch)|never (?:started|began|opened|had))\b", x) and any(re.search(r"\b(?:discontinued|currently|no longer|ended|stopped)\b", f["text"]) for f in facts):
                odd.append(f"- slide {n} says that something never began, where the facts say it is not there now or was ended: “{x}”")
    slides = spec.get("slides") or []
    odd += [f"- slide {n}: {why}: “{x}”" for n, x, why in attribution.unlimited(slides, {f["id"]: f for f in facts if f.get("id")})]
    odd += repeats_cover(slug, slides) + drawn_unsaid(slides)
    if odd:
        out += ["", "## Lines code found that need a fix", *odd]
    if said := limits_said(slug):
        out += ["", "## What the source says its own figures do not show", "Where a slide prints a figure that one of these limits, and no slide says so, that is a fix: its body line takes the limit in at most "
                "14 plain words, in place of its weakest line.", *(f"- {x}" for x in said)]
    said = ROOT / "studio/carousels" / slug / "cover-strategy.md"
    left = [x.strip() for x in said.read_text().splitlines() if re.match(r"CHECK\b", x.strip())] if said.is_file() else []
    if left:
        out += ["", "## Points the creative director left open", "Settle each against the confirmed facts and their background above: where neither holds the line on the slide, that line gets a fix.",
                *(f"- {x}" for x in left)]
    return out


def told(o):
    if not o.get("borrow"):
        return orders.reviewer(o)
    import open_direction
    return open_direction.reviewer(o)


DERIVED = re.compile(r"(?i)\b(average|per|share|ratio|each|typical)\b")
SIZES = re.compile(r"(?i)\bhalf again\b|\btwice\b|\btimes as\b|\bas (?:tall|wide|long|big|large|high|thick) as\b|\b(?:taller|wider|longer|bigger|larger|thicker) than\b")


def drawn_unsaid(slides):
    """two suitcases for the average reported case, 41 % apart, over words that give only the totals, 14 % apart: a reader takes the picture for an
    exaggeration (evening-2026-12-29-v4 slide 6, E-629). The measure a picture draws is printed on its slide"""
    out = []
    for n, s in enumerate(slides, 1):
        o = s.get("pictureOrder") or {}
        m = DERIVED.search(str(o.get("teaches") or ""))
        said = json.dumps([s.get(k) for k in ("heading", "dek", "copy", "bullets", "items", "rows", "caption")], ensure_ascii=False)
        if m and not s.get("drawn") and any(SIZES.search(r) for r in o.get("relations") or []) and not re.search(rf"(?i)\b{m[1]}\b", said):
            out.append(f"- slide {n}'s picture compares sizes for a thought no line on the slide says, so its sizes look wrong beside the printed figures: “{o['teaches']}”. "
                       "Its body must say in at most 14 words what the two sizes stand for, without a new figure")
    return out


def repeats_cover(slug, slides):
    """slide 2 or 3 whose every figure the cover has told already → what the review is told. The bars of a drawn slide are a comparison"""
    import repair
    out, (option, _) = [], chosen(slug)
    told = repair.numbers([(option.get(k) or {}).get("lines") or [] for k in ("claim", "dek")]) if isinstance(option, dict) else set()
    for n, s in enumerate(slides[:3], 1):
        now = repair.numbers([s.get(k) for k in ("heading", "dek", "copy", "bullets", "rows") if s.get(k)])
        if n > 1 and told and now and now <= told and not s.get("drawn"):
            out.append(f"- slide {n} prints no figure the cover has not told: its dek or body must add a comparison or the mechanism from the confirmed facts, not the same thought again")
    return out


def medium(o):
    """the medium an order really asks for, in the audit's own words: a clay cutaway was counted as a photo (evening-2026-12-29-v3)"""
    text = str(o.get("medium") or "").lower()
    for name, words in (("collage", r"collage|cut[- ]paper"), ("engraving", r"engrav|etching|woodcut|linocut"), ("3d", r"\b3d\b|\bcgi\b|clay render|render with"),
                        ("riso", r"riso|screen ?print"), ("photo", r"photo")):
        if re.search(words, text):
            return name
    return ""


def order_again(slug, spec, n):
    """a picture that is bought once more is ordered from the creative call's own saved answer, read by today's code: what an older rule left out of the order
    comes back without anybody writing it in (slide 3 of evening-2026-12-30-v2, E-657) → True when the order changed"""
    s, at = spec["slides"][n - 1], ROOT / "studio/carousels" / slug / "picture-orders.json"
    if not on(APPROACHES, slug) or not s.get("pictureOrder") or not at.is_file():
        return False
    was = json.loads(json.dumps(s))
    for k in ("pictureOrder", "seedreamAssets"):
        s.pop(k, None)
    prepare(slug, spec, [n])
    if not s.get("pictureOrder"):
        s.clear()
        s.update(was)
        return False
    if was.get("seedreamAssets"):
        s["seedreamAssets"] = was["seedreamAssets"]
    return s["pictureOrder"] != was["pictureOrder"]


def redraw(o, r):
    """the order's own relations first, since a lost point is nearly always one of them; one sentence, or its end is taken for a fix of the words (E-655)"""
    low = lambda x: (lambda y: y[:1].lower() + y[1:])(str(x).strip(" .").replace(". ", ", "))
    must = [low(x) for k in ("relations", "visible") for x in o.get(k) or []] + [f"nothing that suggests {low(x['implies'])}" for x in o.get("never") or [] if x.get("implies")]
    return f"Regenerate the picture with {'; '.join(must)[:300]}; the last one showed {low(r.get('saw') or 'something else')[:120]}"


def picture_fixes(slug, desk):
    """a picture the review itself counted and called lost, and then left out of its fixes, becomes one, within what may still be bought → the desk's answer. A fix of its
    words is another matter: slide 3 of evening-2026-12-30-v2 lost its one gap, and three word fixes, one of them its own, kept it from being drawn again (E-655)"""
    if not isinstance(desk, dict) or not isinstance(desk.get("pictures"), list) or not on(APPROACHES, slug):
        return desk
    import picture_limits
    spec = json.loads((ROOT / "studio/carousels" / slug / "carousel.json").read_text())
    rows = [r["slide"] for r in picture_limits.bought(ROOT, slug)]
    again = len([n for n in rows if n != 1]) - len({n for n in rows if n != 1})
    fixes = [f for f in desk.get("fixes") or [] if isinstance(f, dict)]
    redrawn = [f.get("slide") for f in fixes if "egenerate" in str(f.get("change"))]
    room = picture_limits.AGAIN_POST - again - len(redrawn)
    for r in desk["pictures"]:
        n = r.get("slide") if isinstance(r, dict) else None
        o = spec["slides"][n - 1].get("pictureOrder") if isinstance(n, int) and 1 < n <= len(spec["slides"]) else None
        if room < 1 or not o or str(r.get("point")).strip().lower() != "lost" or rows.count(n) > 1 or n in redrawn:
            continue
        fixes.append({"slide": n, "change": redraw(o, r)})
        redrawn.append(n)
        room -= 1
    return desk if len(fixes) == len(desk.get("fixes") or []) else {**desk, "fixes": fixes, "verdict": "FIX"}


# ---------------------------------------------------------------- a cover whose subject came up under its words
def under_words(o, picture, color=None):
    """how much of the picture's drawing lies under the headline: the share of edges in its box, as the page shows the picture"""
    import cover_build as cb
    import cover_place
    x, y, w, h = cb.box(o["claim"], "claim")
    g = cover_place.Ground(cb.placed(picture, (o.get("art") or {}).get("position", "50% 50%")))
    return float(g.edge[max(0, y):y + h, max(0, x):x + w].mean())


def clear_cover(slug, asked, settled, src, color, picture, set_down):
    """the chosen cover needs a box, so its subject stands under the words: one more picture of the same order, told first where the words are.
    It counts among the three cover pictures a post may buy, and is kept only when it is better. → (picture, notes) with `settled` rewritten, or None"""
    boxed = lambda o: [k for k in ("claim", "dek") if (o.get(k) or {}).get("plate")]  # noqa: E731
    art = asked.get("art") or {}
    space = empty_side(asked)
    if not boxed(settled) or "claim" not in boxed(settled) or not space or not art.get("prompt") or art.get("src") or any((asked.get(k) or {}).get("plate") for k in ("claim", "dek")):
        return None
    was = under_words(settled, ROOT / src)
    if was < .02:                                         # even ground under the box: nothing of the idea is hidden
        return None
    top, foot = {"top": (space[1], 0), "bottom": (0, space[1])}.get(space[0]) or space[1:]
    where = " and ".join(x for x in (f"the upper {top} percent" if top else "", f"the lowest {foot} percent" if foot else "") if x)
    new = copy.deepcopy(asked)
    new["id"] = f"{asked['id']}2"
    new["art"]["prompt"] = (f"MOST IMPORTANT: large words will be printed over {where} of this picture, so that part is one plain, even, empty surface. Draw the whole subject small enough "
                            f"to stand completely inside the remaining {100 - top - foot} percent of the height, its highest point included. {art['prompt']}")[:orders.LONGEST]
    try:
        second = picture(slug, new)
        new["id"] = asked["id"]
        notes = set_down(new, ROOT / second, color, slug)
    except (SystemExit, OSError, ValueError) as e:
        print(f"cover: no second picture, the box stays: {str(e)[:200]}")
        return None
    now = under_words(new, ROOT / second)
    better = "claim" not in boxed(new) or now < was * .5
    print(f"cover {asked['id']}: drawing under the headline {was:.1%} in the first picture, {now:.1%} in the second: the {'second' if better else 'first'} is kept")
    if not better:
        return None
    prompt = asked["art"]["prompt"]
    settled.clear()
    settled.update(copy.deepcopy(new))
    settled["art"]["prompt"] = prompt                     # the artist's order stays the record; the picture's receipt holds the one it was bought with
    return second, notes


# ---------------------------------------------------------------- the first picture or the corrected one
CHOICE_ASK = """

THE PICTURE TO KEEP. Slide(s) {slides} had a first picture, refused for the reason below, and got a new one, which is what you see on the slide.{shown}
{why}
A newer picture is not always the better one. Keep "first" only when it tells the slide's fact better, its fault is the smaller one and it may be published as it is;
otherwise "new". Judge the slide in every other part of this answer as it will be printed, with the picture you keep.
Key: "picture_choice": [{{"slide": 4, "keep": "new or first", "why": "one sentence"}}]"""
SEEN_BEFORE = re.compile(r"(?i)\brecent posts?\b|\bresting\b|\balready (?:seen|shown)\b")


def choice_file(slug):
    return ROOT / "studio/carousels" / slug / "picture-choice.json"


def remember(slug, n, old, refused):
    """a slide got its corrected picture: where the first one is, for the look that is bought anyway. A picture refused because recent posts
    showed the same thing never comes back"""
    if not on(APPROACHES, slug) or not old.get("seedreamAssets") or SEEN_BEFORE.search(refused or ""):
        return
    at = choice_file(slug)
    rows = json.loads(at.read_text()) if at.is_file() else {}
    rows[str(n)] = {"first": {k: old[k] for k in ("art", "seedreamAssets", "pictureOrder", "composition", "artRefs", "artSize") if k in old}, "refused": " ".join(refused.split())[:400]}
    at.write_text(json.dumps(rows, indent=1, ensure_ascii=False) + "\n")


def to_choose(slug, pictures):
    """{slide: its first picture's row} for the new pictures this look judges"""
    if not on(APPROACHES, slug) or not choice_file(slug).is_file():
        return {}
    rows = json.loads(choice_file(slug).read_text())
    return {n: rows[str(n)] for n in pictures if str(n) in rows and not rows[str(n)].get("kept") and (ROOT / rows[str(n)]["first"]["seedreamAssets"][0]).is_file()}


def ask_choice(slug, pictures, attached):
    """→ (the question, [(label, picture)]), or ("", [])"""
    rows = to_choose(slug, pictures)
    if not rows:
        return "", []
    files = [(f"Slide {n}, first picture", ROOT / r["first"]["seedreamAssets"][0]) for n, r in sorted(rows.items())]
    shown = " The first is attached as " + ", ".join(f"“{a}”" for a, _ in files) + ", without its words." if attached else \
        " Read the first, without its words: " + ", ".join(p.relative_to(ROOT).as_posix() for _, p in files) + "."
    return CHOICE_ASK.format(slides=", ".join(map(str, sorted(rows))), shown=shown, why="\n".join(f"- slide {n} was refused: {r['refused']}" for n, r in sorted(rows.items()))), files


def choose(slug, said, pictures):
    """the look's answer → what was done. "first" puts the first picture back, composes and renders again; a row that opens in the audit, or
    anything that breaks, puts the new one back. No answer keeps the new one"""
    rows = to_choose(slug, pictures)
    said = [x for x in said or [] if isinstance(x, dict) and x.get("slide") in rows and x.get("keep") in ("new", "first")]
    if not said:
        return []
    import cold_read
    import repair_round
    import slide_build
    d, at = ROOT / "studio/carousels" / slug, choice_file(slug)
    held, kept = json.loads(at.read_text()), {x["slide"]: x for x in said}
    back, done = sorted(n for n, x in kept.items() if x["keep"] == "first"), [f"slide {n}: the new picture stays" for n, x in sorted(kept.items()) if x["keep"] == "new"]
    if back:
        spec = slide_build.load(slug)
        before = json.dumps(spec)
        for n in back:
            s = spec["slides"][n - 1]
            for k in ("art", "seedreamAssets", "pictureOrder", "composition", "artRefs", "artSize"):
                s.pop(k, None)
            s.update(copy.deepcopy(rows[n]["first"]))
        why = ""
        try:
            slide_build.save(slug, spec)
            why = repair_round.compose_slides(slug, back) or ""
            if not why:
                repair_round.render(slug)
                why = "; ".join(cold_read.audit_gate(d))
        except Exception as e:  # noqa: BLE001: the slide keeps the picture it had
            why = f"{type(e).__name__} {str(e)[:120]}"
        if why:
            slide_build.save(slug, json.loads(before))
            repair_round.compose_slides(slug, back)
            repair_round.render(slug)
        for n in back:
            done.append(f"slide {n}: the first picture is better and could not go back: {why[:160]}" if why else f"slide {n}: the first picture is back: {str(kept[n].get('why') or '')[:160]}")
            kept[n]["keep"] = "new" if why else "first"
    for n, x in kept.items():
        held[str(n)]["kept"], held[str(n)]["why"] = x["keep"], str(x.get("why") or "")[:300]
    at.write_text(json.dumps(held, indent=1, ensure_ascii=False) + "\n")
    return done


def words_need(s):
    """% of a full page its words need: heading, dek and body, set by the page builder's own sizes"""
    import slide_build
    n = sum(slide_build.words(s.get(k)) for k in ("heading", "dek", "copy", "bullets", "items", "rows") if s.get(k))
    return min(62, max(44, 30 + round(n * .62)))


def open_facts(slides, facts):
    import attribution
    held = {f.get("id"): f.get("text") or "" for f in facts}
    cites = lambda s: re.findall(r"F\d+", json.dumps(s.get("cite") or ""))  # noqa: E731
    return [n for n, s in enumerate(slides, 1) if any(attribution.undecided(held.get(c, "")) for c in cites(s))]


def settings(slug, spec, color, facts, cover):
    """what inner_slides.py draws for this post's strategy lines → {n: {"job", "html"?, "why"?}}. A page made here before is not a page of its own"""
    import inner_slides
    d = ROOT / "studio/carousels" / slug
    said = d / "cover-strategy.md"
    if not said.is_file():
        return {}
    ours = [n for n, s in enumerate(spec["slides"], 1) if s.get("drawn")]
    # never the cover's own picture: the gate "One picture, one slide" refuses a crop of it (the editor, 14 December), found by the rehearsal of 29 December
    own = "".join(f"SLIDE {n}: TYPE ONLY\n" for n, s in enumerate(spec["slides"], 1) if s.get("unrelated"))          # the first line for a slide counts
    got = inner_slides.plan(own + said.read_text(), {**spec, "slug": slug}, color, facts, None, d, ours=ours)
    got = {n: g for n, g in got.items() if g["job"] not in ("PICTURE", "CLOSE")}
    if is_open(slug):
        open_settings(slug, spec, color, facts, got, own + said.read_text())
    import told_pages
    if told_pages.on(slug) and any(s.get("toldBy") for s in spec["slides"]):
        got = {n: g for n, g in got.items() if not spec["slides"][n - 1].get("toldBy")}
        got.update({n: g for n, g in told_pages.settings(slug, {**spec, "slides": spec["slides"]}, color, facts, orders_of(d)).items() if spec["slides"][n - 1].get("toldBy")})
    return got


def orders_of(d):
    at = d / "picture-orders.json"
    return json.loads(at.read_text()).get("orders") or [] if at.is_file() else []


def open_settings(slug, spec, color, facts, got, said):
    """switch 37: a scale's figures become the page, and the two pages that need no picture. Whatever can't be set keeps what `got` holds"""
    import compose
    import inner_slides
    import open_direction as od
    import open_pages
    slides, d, lines = spec["slides"], ROOT / "studio/carousels" / slug, {}
    for n, job, rest in inner_slides.read(said):
        lines.setdefault(n, (job, rest))
    for n, g in got.items():
        s = slides[n - 1] if 1 < n < len(slides) else {}
        if g["job"] == "SCALE" and s and not s.get("scaleAs"):
            try:
                g["html"], _, g["labels"] = open_pages.data(lines[n][1], facts, n, s, slides, compose.tokens(color, s, n), color)
                g["buys"] = False
                g.pop("why", None)
            except ValueError:
                pass                                      # the plain bars stand, or their reason does
            if g.get("why") and not g.get("html"):        # refused figures left a slide of small words on an empty page: a page its own words can fill, before anything is bought
                for kind in open_pages.NONE[::-1]:
                    page, _ = open_pages.make(kind, n, slides, color, d)
                    if page:
                        got[n] = {"job": kind.upper(), "html": page, "labels": [], "buys": False, "instead": g["why"]}
                        break
    for n, kind in od.asked(slug).items():
        if n in got or not 2 <= n < len(slides) or slides[n - 1].get("unrelated"):
            continue
        page, why = open_pages.make(kind, n, slides, color, d)
        got[n] = {"job": kind.upper(), "buys": not page, **({"html": page, "labels": []} if page else {"why": why})}


def drawn_words(html):
    """the words a scale, a chart or steps print beside the slide's own, one entry for each block"""
    import html as h
    part = re.search(r"<div data-inner=.*?(?=<div class=\"cz-text\")", html, re.S)
    return [" ".join(h.unescape(x).split()) for x in re.findall(r">([^<>]+)<", part[0]) if x.strip()] if part else []


def upright(at):
    """a picture clearly taller than wide"""
    from PIL import Image
    if not at.is_file():
        return False
    with Image.open(at) as im:
        return im.height >= 1.15 * im.width


def second_sheet(slug, slides, color, d):
    """two slides of one post whose lines stand on a sheet look like one slide twice: the second is set as slips where its lines fit (E-723)"""
    import open_pages
    import told_pages
    sheets = [n for n, s in enumerate(slides, 1) if s.get("drawn") == "DOCUMENT"] if told_pages.on(slug) else []
    plain = not any(slides[n - 1].get("setAs") for n in sheets)
    if plain and sheets:                                      # the first one drops its sheet where it has an answer and a reason: a white card says nothing by itself, and two posts had one in the same place
        s = slides[sheets[0] - 1]
        s["setAs"] = "lines"
        if not open_pages.make("document", sheets[0], slides, color, d)[0]:
            s.pop("setAs")
        else:
            return
    for n in sheets[1:] if plain else ():
        s = slides[n - 1]
        s["setAs"] = "slips"
        if not open_pages.make("document", n, slides, color, d)[0]:
            s.pop("setAs")
        else:
            break


def pages(slug, spec):
    """the pages code owns, written where compose.py takes a slide's own page from (build/custom-<n>.html). Called whenever carousel.json is
    saved, so a repaired word reaches them. → the slides written"""
    slides = spec.get("slides") or []
    ours = [n for n, s in enumerate(slides, 1) if s.get("drawn") or ((s.get("pictureOrder") or {}).get("at") == "full page" or (s.get("pictureOrder") or {}).get("page")) and s.get("seedreamAssets")]
    d = ROOT / "studio/carousels" / slug
    if is_open(slug) and on(INNER, slug):                      # a tall picture under a small table was cut to a band that lost half of what it shows: it is tried beside the words (E-691)
        ours = sorted({*ours, *(n for n, s in enumerate(slides, 1) if s.get("block") == "rows" and s.get("seedreamAssets") and s.get("pictureOrder") and not s["pictureOrder"].get("page") and not s.get("drawn")
                                and upright(ROOT / s["seedreamAssets"][0]))})
    if not ours or not on(INNER, slug):
        return []
    import compose
    import inner_slides
    rj = lambda p: json.loads(p.read_text()) if p.is_file() else {}  # noqa: E731
    color, facts = rj(d / "color.json"), rj(d / "facts.json").get("facts") or []
    _, cover = chosen(slug)
    # compose.section hands back a page that is already there: the old one goes first, or a repaired word and a corrected drawing never reach it (E-622)
    old = {n: at.read_text() for n in ours if (at := d / "build" / f"custom-{n}.html").is_file()}
    for n in old:
        (d / "build" / f"custom-{n}.html").unlink()
    second_sheet(slug, slides, color, d)
    drawn = settings(slug, spec, color, facts, cover) if any(slides[n - 1].get("drawn") for n in ours) else {}
    (d / "build").mkdir(exist_ok=True)
    out = []
    for n in ours:
        s, at = slides[n - 1], d / "build" / f"custom-{n}.html"
        chrome, page = None, (s.get("pictureOrder") or {}).get("page") if is_open(slug) else None
        if s.get("drawn"):
            html = (drawn.get(n) or {}).get("html")
        elif is_open(slug) and not page and s.get("block") == "rows" and s["pictureOrder"].get("at") != "full page":
            import open_pages
            html, _ = open_pages.make("rail", n, slides, color, d, s["seedreamAssets"][0])
            if not html:
                continue                                       # its table needs the page's width: the band stays as it was
            page = s["pictureOrder"]["page"] = "rail"
            chrome = open_pages.chrome(page, s, n, color, s["seedreamAssets"][0])
        elif page:
            import open_pages
            kinder = page in ("bleed", "rail") and s.get("block") != "rows" and open_pages.band_is_kinder(s["seedreamAssets"][0])
            # A foreground mask can favour a band yet still lose the second
            # participant. Let rail choose the whole-frame treatment first.
            html, _ = open_pages.make(page, n, slides, color, d, s["seedreamAssets"][0])
            if not html and kinder:
                s["pictureOrder"]["cutBy"] = "things"              # the band is cut round what stands there (E-711)
            elif not html and page == "bleed":                   # a tall picture keeps all it shows beside the words; a band under them would cut half of it away (E-679)
                html, _ = open_pages.make("rail", n, slides, color, d, s["seedreamAssets"][0])
                if html:
                    page = s["pictureOrder"]["page"] = "rail"
            chrome = open_pages.chrome(page, s, n, color, s["seedreamAssets"][0]) if html else None
        else:
            html = inner_slides.full_page(n, slides, color, s["seedreamAssets"][0], d)
        if html:
            at.write_text(html)
            s["chromeColors"] = chrome or compose.chrome_colors(s, n, color)
            out.append(n)
        elif s.get("drawn") and n in old:
            at.write_text(old[n])                          # it can no longer be drawn: what the slide showed stays, and the gates judge it
        elif not s.get("drawn"):                          # the words do not read on it: the same picture in a band, which every slide has
            at.unlink(missing_ok=True)
            s["pictureOrder"].pop("page", None)
            s["pictureOrder"]["at"] = "lower"
            s["composition"] = "bottom"
            print(f"· slide {n}: the words would stand on busy ground: the picture goes in a band under them")
    return out


def pages_now(slug, nums=None):
    """the same, from the saved carousel.json: a repair writes that file itself and has compose.py set the slide, which took the old page"""
    at = ROOT / "studio/carousels" / slug / "carousel.json"
    if not (on(INNER, slug) and at.is_file()):
        return []
    spec = json.loads(at.read_text())
    was = [s.get("chromeColors") for s in spec.get("slides") or []]
    if out := pages(slug, spec):
        for n in out:
            if nums and n not in nums and was[n - 1]:            # it is not set again now: the colours measured on it stay
                spec["slides"][n - 1]["chromeColors"] = was[n - 1]
        at.write_text(json.dumps(spec, indent=2, ensure_ascii=False) + "\n")
    return out


def turn_scales(slug, others, forms=None):
    """a page of bars that stands as a recent post's page does is set in another arrangement: upright, or under its words. Measured on the drawn page, free.
    others: {post: [descriptor]}, forms: {post: [(page form, likeness.place)]} → what was done. With switch 37 a page of the same form whose busy and calm parts stand as
    a recent one's is turned too, whatever its colours: light words on deep and dark words on pale read 0.40 by edges and are one page to a reader (E-647). Slide 5 of midday-2026-12-30-v2 stood at 0.98 beside slide 2 of evening-2026-12-29-v4 (E-638)"""
    d = ROOT / "studio/carousels" / slug
    at = d / "carousel.json"
    if not (on(INNER, slug) and at.is_file() and others):
        return []
    import compose
    import inner_slides
    import sameness
    import vary
    spec, done = json.loads(at.read_text()), []
    near = lambda v: max(((float(v @ b), p) for p, bs in others.items() for b in bs), default=(0, ""))  # noqa: E731
    import likeness
    twins = lambda n, form: max(((float(likeness.place(d / f"build/slide-{n}.png") @ at_), p) for p, bs in (forms or {}).items() for f, at_ in bs if f == form), default=(0, ""))  # noqa: E731
    keep = {f: f.read_bytes() for f in (d / "build").glob("slide*") if f.is_file()}
    try:
        for n, s in enumerate(spec["slides"], 1):
            form = s.get("drawn") or (s.get("pictureOrder") or {}).get("page")
            ways = [("scaleAs", how) for how in inner_slides.AS] if s.get("drawn") == "SCALE" else []
            if is_open(slug):
                import open_pages
                ways = [("setAs", how) for how in open_pages.AS.get({"SCALE": "columns", "DOCUMENT": "document", "NUMERAL": "numeral"}.get(s.get("drawn"), ""), ())] + ways
                if form == "rail" and not s.get("railAt"):     # the tall picture at the other side: free, the same picture, the same words
                    ways = [("railAt", "left")]
            if not ways or s.get("scaleAs") or s.get("setAs"):
                continue
            was, whose = near(vary.shoot(d, spec, [n])[n])
            twin, whom = twins(n, form) if is_open(slug) else (0, "")
            habit = twin >= likeness.HABIT and was < .8
            if habit:
                was, whose = twin, whom
            if not habit and was < (.8 if is_open(slug) else sameness.ECHO_PAIR):       # a page without a picture is all form: a reader sees the same page sooner than the measure does (0.85 for two giant figures)
                continue
            page, tried = (d / "build" / f"custom-{n}.html").read_text(), []
            for key, how in ways:
                s[key] = how
                pages(slug, spec)
                new = (d / "build" / f"custom-{n}.html").read_text()
                if new != page and not vary.crowded(d, spec, n):
                    tried.append((max(near(sameness._desc(d / f"build/slide-{n}.png"))[0], twins(n, form)[0]) if is_open(slug) else near(sameness._desc(d / f"build/slide-{n}.png"))[0], key, how))
                s.pop(key)
            best = min(tried, default=(1, None, None))
            if best[0] <= was - 0.05:
                s[best[1]] = best[2]
                done.append(f"slide {n}: its {'bars' if s.get('drawn') == 'SCALE' else 'page'} stood as a page of {whose} ({was:.2f}), now {'its picture at the ' if best[1] == 'railAt' else ''}{best[2]} ({best[0]:.2f})")
            pages(slug, spec)
    finally:
        for f, data in keep.items():
            f.write_bytes(data)
    if done:
        import paid_calls
        paid_calls.write_json(at, spec)
    return done


def least_headline(slug):
    """Archit, 28 December 2026: cover headlines from 80 px. Only on a post of switch 32, and only the cover; every other size keeps the ladder"""
    return 80 if slug and on(PLACE, slug) else None


def settle(o, picture, color, where="50% 50%"):
    """cover_place.settled, written into the option as cover_build.settle does. Sizes from 80 px only where nothing else saves the picture → notes"""
    import cover_place
    got, notes = cover_place.settled(o, picture, color, where)
    o.clear()
    o.update(got)
    return notes


def main(argv):
    if len(argv) != 2 or argv[0] != "show":
        print(__doc__); return 2
    slug = argv[1]
    d = ROOT / "studio/carousels" / slug
    spec = copy.deepcopy(json.loads((d / "carousel.json").read_text()))
    for s in spec["slides"][1:]:
        s.pop("seedreamAssets", None)
    import seedream
    print("\n".join(prepare(slug, spec)))
    usd = 0
    for n, s in enumerate(spec["slides"], 1):
        if s.get("pictureOrder"):
            w, h = map(int, s["artSize"].split("x"))
            usd += seedream.estimate(w * h, len(s["artRefs"]), seedream.slide_route({"target": "slide", "name": "x", "slide_number": n})[0])
            print(f"\nslide {n} · {s['artSize']} · {len(s['artRefs'])} reference(s)\n{s['art']}\n" + "\n".join("  check: " + x for x in orders.reviewer(s["pictureOrder"])))
    print(f"\ninner pictures: an estimated ${usd:.3f}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
