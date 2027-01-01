#!/usr/bin/env python3
"""engine/creative_director.py — Opus as ONE structured creative call (Phase 8A, GPT review 2026-12-19; engine/CONTROLLER.md step 4).

Why: on evening-2026-12-19 the poster-artist (Opus, also the colorist) ran as an agent: 59 turns, 5.37 M tokens, 15 % of a Claude
session, to write what is data — a palette, two cover options and a strategy note. The engine already builds the cover from that
data (engine/cover_build.py) and already checks it (cover_build.problems, palette_seeds.check_rows). Here Opus gets one packed
brief plus three contact sheets it must see (the editor's taste sheet, the last posts, the palette seeds), the Read tool only,
and answers once in JSON. One repair call, text only, carries just the problems. No shell, no repo, no agent loop.

  python3 engine/creative_director.py brief <slug>            print the packed brief (no call)
  python3 engine/creative_director.py run <slug> [--dry]      call, validate, repair once, write (unless --dry)
  python3 engine/creative_director.py check <slug> <reply.json>   validate a recorded reply (no call)

Writes (only when valid): studio/posters/<slug>-cover/{color.json, cover-spec.json}, studio/carousels/<slug>/color.json (the
same palette) and cover-strategy.md. chosen_by stays "colorist": Opus is the colorist (editor 2026-12-04, iron gate).
"""
import argparse
import json
import re
import shutil
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "engine"))

import edition_plan  # noqa: E402

SHEETS = ("taste-sheet.jpg", "recent.jpg", "palette-seeds.jpg")
HEX = re.compile(r"#[0-9A-Fa-f]{6}\b")
COLOR_KEYS = ("theme", "signals", "seeds", "accent", "accent_text", "counter", "counter_text", "gain", "loss", "ground", "base",
              "type", "type_soft", "scrim", "hairline", "roles", "chromeColors", "seedream", "seedream_c", "grade_vf", "slides",
              "rhythm", "rejected")
UNREAD_KEYS = ("rhythm", "rejected", "explainer", "approved")     # nothing reads the first three; code can list the fourth (short_answer)
TOKENS = ("accent", "accent_text", "counter", "counter_text", "gain", "loss", "base", "type", "type_soft")
EXAMPLES = ("postmarket-2026-12-18", "midday-2026-12-18")   # shipped colorist palettes: the shape the engine reads (never the post's own)

RULES = """House rules for the cover (COVER-PLAYBOOK, condensed; the engine checks every line it can):
- Two options, exactly: id "a" kind "same-art" (the editor's artwork as the base — then that picture IS art.src: the engine
  upscales it and sets our words in its type language; mode "keep", or "reimagine" with a fresh crop/framing of the same
  pixels — never a Seedream redraw of it — or, when no artwork fits, a Seedream picture in the taste sheet's language) and id "c" kind "wild" (any PIXEL medium: photo, archive print,
  3D, collage, engraving). Pictures are pixels: never an SVG or code-drawn figure, face, prop or scene.
- An editor picture is either the BASE (coverTest.artwork.chose = it = art.src; mode keep|reimagine) or only TASTE (chose null,
  it may sit in a Seedream art.ref as inspiration, mode "own", coverTest.artwork.taste says what it lent). Never both.
- The cover drives the story: its overall picture gives the context of the news (literal, a charged metaphor, or a mix).
- Claim: ≤ 9 words, one tension word marked *like this*, and it names a company, an index or a figure a reader can check
  ("Sensex sinks for a *third* day", never a mood like "Three falls. Now the open."), and it says what happened: the move,
  call, deal or figure of a cited fact ("JPMorgan *cuts* Manappuram", never a standing state like "Manappuram lends against
  gold"). Dek: ≤ 26 words in at most 2 sentences of ≤ 16 words, a child could
  repeat it. Every line a plain string.
- Type ladder (the audit's gate): label 28 px, dek 44 px, claim 96 px or ONE hero size ≥ 118 px — no other sizes. Stacked
  blocks keep ≥ 32 px between them (label → claim → dek). Inks reach ≥ 4.5:1 on the ground (≥ 3:1 at 96 px and above).
- Boxes stay inside x 48–1032, y 132–1258 (the 0–124 px band is the wordmark's) and never overlap; text never over busy art.
- The engine sets your type in a browser before any picture is bought. Lines never wrap: the claim (Inter 800, line height 1.0)
  sets about 0.52 × size px per character (measured 0.45–0.48), the dek and label (500/700, line height 1.2) about 0.5 × size. So the longest line
  × that factor must fit w, and lines × size × line height must end by y 1258.
- Pre/post-market covers carry the label "<D Month> · Open|Close".
- Famous business with public-facing leaders: a real photo of the leader fits the story better than a stand-in scene.
- Image prompts say "no text, no letters, no logos"; never an artist's name, a brand mark or a real person rendered by AI.
- Inks in the cover spec are color.json token NAMES (type, type_soft, accent_text, loss, gain …), never hexes.
- Colour: draw on ≥ 1 palette from the seed sheet (its id in seeds.used), reshape it — never copy one (≥ 3 colours within ΔE 6
  of one seed fails); no earth/noir grounds (cream, tan, espresso, near-black brown); contrast ≥ 4.5:1 for body type; the
  last posts' grounds and accents rest (see the recent sheet). Neutrals are free; every other colour is a token.
- Freshness: nothing that appears on the recent sheet twice comes back (a prop, a layout, an effect).
- The cover is a short loop (Seedance animates the chosen picture): motion.action names a physical action of an object in the
  picture (a boom swings, manes stream in the wind, boats rock), never a moving rectangle, a zoom or a text effect; the text
  fields stay still. What moves is big (a fifth of the frame or more) and moves where it stands, clear of the words. Never a small
  thing that flies, floats or drifts on its own (a kite, a balloon, a bird, a paper plane): it is too small to see on a phone and
  it wanders through the headline. Two paid clips of a kite were refused for that (2026-12-23). One simple movement of one
  large thing films well: cloth swelling and settling, a crown of leaves or a boom swaying, a note or ribbon waving, light travelling over
  a surface, something held in two hands tilting. Never things that knock, fall onto or slide past each other, never a row of small things
  moving one after another: they smear and turn half transparent (chips against a shutter, refused 2026-12-23). If the news is a clash
  or a fall, the picture tells it and the movement stays simple.
- The cover's main character or object comes back once, on slide 3, in a different pose, angle or action that acts out slide 3's
  point (echo): the same thing as the cover's picture shows, never a texture, never the cover's pose again."""


def worked_motions(slug, most=6):
    """the last cover movements that passed poster.py's checks and the reviewer's look → one line each. Read from the posts themselves, so
    the list grows with every clip that passes (ChatGPT's audit of 2026-12-23, part E)"""
    out = []
    for f in (ROOT / "studio/posters").glob("*/loop.json"):
        try:
            loop, motion = json.loads(f.read_text()), json.loads((f.parent / "poster.json").read_text()).get("motion") or {}
        except (OSError, ValueError):
            continue
        day = re.search(r"\d{4}-\d{2}-\d{2}", f.parent.name)
        if (day and f.parent.name != f"{slug}-cover" and loop.get("engine") == "seedance" and loop.get("ok") is True
                and str(motion.get("review") or "").lower().startswith("pass")):
            said = " ".join(str(loop.get("action") or "").split())
            out.append((day.group(0), f.parent.name, "- " + (said if len(said) <= 150 else said[:150].rsplit(" ", 1)[0] + " …")))
    return [x[2] for x in sorted(out, reverse=True)[:most]]


def trial(slug):
    """the creative call replaces the poster-artist agent for this post (studio/model-routing.json creative_director.trial_slugs;
    empty until the controlled trial after B4)"""
    try:
        c = json.loads((ROOT / "studio/model-routing.json").read_text()).get("creative_director") or {}
    except (OSError, ValueError):
        return False
    import edition_flow
    import post_budget
    return slug in (c.get("trial_slugs") or []) or edition_flow.on(slug) or post_budget.controller_trial(slug)


HANDOFF = """The creative director (Opus, one structured call{calls}) wrote this post's palette and cover plan:
studio/carousels/{slug}/color.json (chosen_by colorist), studio/posters/{slug}-cover/color.json, cover-spec.json and
studio/carousels/{slug}/cover-strategy.md. Do not call the poster-artist again and do not write cover pages by hand.
Next: `python3 engine/cover_build.py options {slug} --force` — the engine buys only the missing pictures (Seedream, through the
role server), sets the type, keeps words off busy art and renders both options (poster.py concepts). Then continue at the
cover-options checkpoint as usual; after the pick, `python3 engine/cover_build.py finish {slug} [a|c] --force`. The slides reuse
the approved color.json tokens and cover-strategy.md. Layout, medium, palette and chrome colours are already filled by the
engine (engine/slide_fields.py): no stage plans them."""


def cover_dir(slug):
    return ROOT / "studio/posters" / f"{slug}-cover"


def example_color(slug=""):
    name = next(e for e in EXAMPLES if e != slug)
    c = json.loads((ROOT / "studio/posters" / f"{name}-cover/color.json").read_text())
    c["signals"] = {k: (v[:120] + "…") if isinstance(v, str) and len(v) > 120 else v for k, v in (c.get("signals") or {}).items()}
    for k in ("slides", "explainer", "roles", "chromeColors"):
        if isinstance(c.get(k), dict) and len(json.dumps(c[k])) > 700:
            c[k] = dict(list(c[k].items())[:3])
    return c


def confirmed_facts(notes):
    import editorial_coordinator as ec
    idx, status = ec.fact_index(ec.numbered(notes)), ec.fact_status(ec.numbered(notes))
    return {k: v for k, v in idx.items() if status.get(k, "confirmed") == "confirmed"}


def offered_art(slug):
    """the editor's unused pictures the cover may take as its base (schedule.py art taste wrote taste.json)"""
    f = ROOT / "studio/carousels" / slug / "taste.json"
    if not f.is_file():
        return []
    out = []
    for b in json.loads(f.read_text()).get("bookmarks", []):
        if not b.get("used"):
            out.append({"id": b["id"], "note": (b.get("note") or "")[:160],
                        "src": f"studio/artwork/bm-{b['id']}/{(b.get('images') or ['01.jpg'])[0]}"})
    return out


def shape(value, longest=60):
    """an example shown for its shape only: long strings are cut, lists keep three items"""
    if isinstance(value, dict):
        return {k: shape(v, longest) for k, v in value.items()}
    if isinstance(value, list):
        return [shape(v, longest) for v in value[:3]]
    return value[:longest] + "…" if isinstance(value, str) and len(value) > longest else value


def fact_line(key, row):
    """a notes.md table row → key and fact; its source columns and status decide nothing on a cover"""
    cells = [c.strip() for c in row.strip().strip("|").split("|")]
    return f"- {key}: {cells[1]}" if len(cells) >= 5 and cells[0] == key else f"- {key}: {row}"


def sheets_ready(slug, d):
    """the three sheets the creative call must see, made by code when a run skipped them (2026-12-22 test 5: no taste-sheet.jpg in
    the post folder → coverTest.artwork.taste "nothing" → gate "Artwork 60/40"). Zero model calls; a failure only leaves it out."""
    import os
    import subprocess
    cmds = {"taste-sheet.jpg": ["engine/schedule.py", "art", "taste", slug], "recent.jpg": ["engine/sameness.py", "brief", slug],
            "palette-seeds.jpg": ["engine/palette_seeds.py", "fetch", str(d.relative_to(ROOT))]}
    redo = ("taste-sheet.jpg", "recent.jpg") if os.environ.get("RM_PAID_FRESH") == "1" else ()    # a fresh run never studies an old sheet
    for name, cmd in cmds.items():
        if name in redo or not (d / name).is_file():
            r = subprocess.run([sys.executable, *cmd], cwd=ROOT, capture_output=True, text=True)
            if r.returncode or not (d / name).is_file():
                print(f"{name} not made ({' '.join(cmd)} exit {r.returncode}): {(r.stderr or r.stdout).strip()[-160:]}", file=sys.stderr)


def resting_words(slug):
    """what the freshness review will refuse on this post, by name. The prompt read it from fresh-brief.md, which no step writes any more, so
    it said "none"; the bought cover of evening-2026-12-27-v4 was refused for a layout on that list (E-601)"""
    import sameness
    try:
        rest = sameness.resting(slug)
        names = [x for x in (sameness.name(sameness.ledger(), e) for e in rest) if not sameness.HOUSE_END.search(x)]     # the follow slide is not the cover's
    except (OSError, ValueError, KeyError):
        return ""
    return "\n".join(["Seen on two or more of the last five posts. The review refuses the cover for any of them, the place of the words included:",
                      *[f"- {x}" for x in names[:12]]]) if names else ""


def art_lines(arts):
    """the offered pictures by path, one line per upload: 40 paths that differ in two digits were 1,900 of the prompt's 17,000 characters"""
    groups, single = {}, []
    for a in arts:
        m = re.fullmatch(r"(studio/artwork/bm-.+-)(\d+)(/\S+)", a["src"])
        if m and not a["note"]:
            groups.setdefault((m[1], m[3]), []).append(m[2])
        else:
            single.append(f"- {a['src']}" + (f" · note: {a['note']}" if a["note"] else ""))
    return single + [f"- {a}NN{b}, NN = {' '.join(ns)}" for (a, b), ns in groups.items()]


def short_answer(slug):
    """switch 25_short_cover_answer: the answer leaves out what code can write or nobody reads. The saved answers copy the ids of all offered
    pictures twice (1,600 of 13,300 characters), and the strategy describes slides whose words are finished before this call"""
    import post_budget
    return lean(slug) and post_budget.phase_on("25_short_cover_answer", slug)


def leader_need(slug):
    """the named faces the strategy must carry (leaders.need_line), so the first answer passes the options' leader check"""
    try:
        import leaders
        line = leaders.need_line(slug)
    except Exception:                                    # noqa: BLE001 — a missing helper only leaves the line out
        return ""
    return (line + " — name the person in strategy, or write a line `No leader face: <reason of 8+ words>`") if line else ""


def brief(slug):
    d = ROOT / "studio/carousels" / slug
    spec = json.loads((d / "carousel.json").read_text())
    notes = (d / "notes.md").read_text() if (d / "notes.md").is_file() else ""
    slides = spec.get("slides") or []
    cover = slides[0] if slides else {}
    story = [f"{i}. {s.get('heading') or s.get('title') or ''} — {s.get('dek') or s.get('sub') or ''}".strip(" —")
             for i, s in enumerate(slides, 1)]
    seeds = json.loads((d / "palette-seeds.json").read_text()).get("seeds", []) if (d / "palette-seeds.json").is_file() else []
    fresh = resting_words(slug) or ((d / "fresh-brief.md").read_text()[:2500] if (d / "fresh-brief.md").is_file() else "")
    m = re.match(r"(premarket|postmarket|midday|evening)-(\d{4}-\d{2}-\d{2})", slug)
    sheets = [str(d / s) for s in SHEETS if (d / s).is_file()]
    facts = confirmed_facts(notes)
    leader = spec.get("leaderFace")
    slim, short = lean(slug), short_answer(slug)
    arts = offered_art(slug)[:40]
    example = shape(example_color(slug)) if slim else example_color(slug)
    if short:
        example = {k: v for k, v in example.items() if k not in UNREAD_KEYS}
    text = "\n".join([
        "You are the poster-artist and the colorist of The Rupee Magazine (Instagram carousels on Indian markets, 4:5, 1080×1350).",
        "Make this post's palette and its two cover options as DATA. The engine buys the pictures, sets the type and renders.",
        "",
        ("FIRST look at the sheets above, each under its file name: " + ", ".join(Path(s).name for s in sheets) + "." if slim else
         "FIRST, in ONE turn, Read these sheets together (three Read calls in the same reply): " + ", ".join(sheets) + "."),
        "  taste-sheet.jpg = the editor's taste (every bookmark picture; ≥ 60 % of posts take one as the cover's base),",
        "  recent.jpg = the last posts (what rests), palette-seeds.jpg = today's palette library (ids on the swatches).",
        "THEN answer with ONE JSON object and nothing else: no prose before or after, no code fence, keys exactly color,",
        "cover_spec and strategy at the top level. No other tool, no second look.",
        "",
        f"POST: {slug} · edition {m.group(1) if m else spec.get('kind', 'carousel')} · date {m.group(2) if m else spec.get('date', '')}",
        f"COVER LINE (the planner's): {cover.get('heading') or cover.get('title') or ''} — {cover.get('dek') or cover.get('sub') or ''}",
        "THE STORY, slide by slide:", *story,
        *edition_plan.cover_brief(slug),
        *([f"LEADER FACE PLANNED: {json.dumps(leader, ensure_ascii=False)[:300]}"] if leader else []),
        *([need] if (need := leader_need(slug)) else []),
        "",
        "VERIFIED FACTS (only these may appear as figures):",
        *[fact_line(k, v)[:240] if slim else f"- {k}: {v[:220]}" for k, v in list(facts.items())[:30]],
        "",
        "EDITOR ARTWORK OFFERED (unused; option a may take one as art.src, by its path):",
        *(["(a picture's id is its folder name without bm-)", *(art_lines(arts) if short else
           [f"- {a['src']}" + (f" · note: {a['note']}" if a["note"] else "") for a in arts])]
          if slim and arts else [f"- {a['id']} · {a['src']} · note: {a['note'] or '—'}" for a in arts] or ["- none"]),
        "",
        "PALETTE SEEDS (id: hexes):",
        *[f"- {s['id']}: {' '.join(s['hex'])}" for s in seeds[:24]],
        "",
        "FRESHNESS BRIEF:", fresh or "- none",
        "",
        RULES,
        *(["", "COVER MOVEMENTS THAT PASSED (learn the kind of movement; the object, the picture and the idea are new):", *moved]
          if (moved := worked_motions(slug)) else []),
        "",
        "ANSWER SHAPE:",
        '{"color": <color.json: every key of the example below, chosen_by "colorist", seeds {"used": [ids], "how": "…"}>,',
        ' "cover_spec": {"options": [{"id": "a", "kind": "same-art", "title": "…", "idea": "…", "beats": "…", "alt": "…",',
        '     "art": {"src": "<an offered artwork path>", "position": "50% 0%"}',
        '        or {"prompt": "…", "ref": ["<artwork path>"], "size": "1280x1600", "position": "50% 50%"},',
        '     "label": {"text": "…", "x": 60, "y": 150, "size": 28},',
        '     "claim": {"lines": ["…"], "x": 60, "y": 222, "w": 600, "size": 96, "ink": "type", "emph": "accent_text"},',
        '     "dek": {"lines": ["…"], "x": 60, "y": 980, "w": 520, "size": 44, "ink": "type"},',
        '     "coverTest": {"mode": "keep|reimagine|own", "language": {"medium": "…", "kept": "…", "fresh": "…"},',
        '       "artwork": {' + ("" if short else '"offered": [<offered ids>], ') + '"chose": "<art.src path or null>", "why": "…",',
        '                   "taste": {"from": "<taste-sheet picture id>", "took": "<what you took from it>"}}},',
        '     "motion": {"action": "<the cover loop: one sentence naming what physically moves in THIS picture and how, in a',
        '                steady repeating cycle>", "still": "<what stays still: the text fields, the ground>"},',
        '     "echo": {"element": "<the character or object in THIS picture>", "s3": "<what it does on slide 3, ≤ 20 words>"}},',
        '   {"id": "c", "kind": "wild", …}], "chosen": "a" or "c", "why": "…"},',
        *([' "strategy": "<≤ 5 short lines: why this picture tells the news and what slide 3 carries from it; then, only when a slide says more than its fact or',
          '   a figure does not add up, a line `CHECK slide n: …`>"}'] if short else [
          ' "strategy": "<markdown, ≤ 40 lines: the idea, why this picture tells the news, the palette story, what each later slide',
          '   should carry from the cover (the series)>"}']),
        "",
        "EXAMPLE color.json (shape only — never these colours):",
        json.dumps(example, ensure_ascii=False)[:6000],
    ])
    import art_direction
    if art_direction.on(art_direction.APPROACHES, slug):                 # the same call, with six readable references and orders as data (off)
        return art_direction.brief(slug, text, sheets)
    return text, sheets


def seed_detail(color, line, seeds_file):
    """C2 (2026-12-19): "Seed copied whole · p0461 (3 tokens)" twice in a row — the repair needs WHICH tokens sit on which seed
    colours, and how far to move them"""
    import palette_seeds
    m = re.search(r"Seed copied whole · (.+?) —", line)
    if not m or not seeds_file.is_file():
        return ""
    seeds = {x["id"]: x for x in json.loads(seeds_file.read_text()).get("seeds", [])}
    toks = []                                     # the gate's own token list (palette_seeds.CORE), each with its key
    for k in palette_seeds.CORE:
        v = color.get(k)
        for i, h in enumerate(v if isinstance(v, list) else [v]):
            if isinstance(h, str) and palette_seeds.norm(h):
                toks.append((f"{k}[{i}]" if isinstance(v, list) else k, "#" + palette_seeds.norm(h).lstrip("#").upper()))
    out = []
    for sid in re.findall(r"(p\d+)", m.group(1)):
        for k, v in toks:
            near = min(((palette_seeds.de(v, h), h) for h in seeds.get(sid, {}).get("hex", [])), default=None)
            if near and near[0] < 6:
                out.append(f"{k} {v} is ΔE {near[0]:.1f} from {sid}'s {near[1]}")
    return (" [" + "; ".join(out) + ": move all but two of these ≥ ΔE 6 away]") if out else ""


# colours that are things too, and the flat grounds they are said of. "field" is a field to a video model, whatever stands before it
GROUND = re.compile(r"(?i)\b(?:(?:pale|deep|soft|light|dark|flat|plain|empty|clear|bright|warm|cool) )*(?:(?:lemon|lime|orange|peach|apricot|mint|olive|plum|cherry|"
                    r"salmon|coral|rose|lavender|lilac|mustard|sand|cream|butter|sky|sea|marigold|saffron|turmeric|pistachio|melon|tomato|chilli|slate|honey|"
                    r"tangerine|mango|aubergine|berry|banana|sage|teal|sunflower|clay|terracotta|copper|leaf|moss|forest|ocean|blush|wine|chocolate|coffee|"
                    r"caramel|cobalt|ink)(?:[- ](?:blue|green|yellow|red|pink|brown|grey|white))? (?:colou?red )?(?:field|ground|backdrop|background|paper|surface)"
                    r"|(?:[a-z]+[- ])?(?:blue|green|yellow|red|pink|brown|gr[ae]y|white|black|purple) field)\b")


def plain_ground(text):
    """a cover's flat ground without the thing its colour is named after. "The lemon field stays still", and the clip grew lemons with
    lettering on them across the headline (midday-2026-12-24-v3, E-484). Only for a new answer: a bought clip is known by its prompt"""
    return GROUND.sub("plain background", text)


def normalize(reply):
    """the fields the engine can settle itself, so no call is spent on them (C2 2026-12-19: 5 of 9 repairs were bookkeeping):
    an editor picture as art.src is the base → artwork.chose = it, mode keep unless the answer said reimagine. → [what changed]"""
    done = []
    for o in ((reply or {}).get("cover_spec") or {}).get("options") or []:
        ct = o.get("coverTest") if isinstance(o, dict) else None
        if isinstance(ct, dict) and isinstance(ct.get("motion"), dict) and not o.get("motion"):
            o["motion"] = ct.pop("motion")              # the loop's motion belongs to the option, not its coverTest (C4)
            done.append(f"{o.get('id')}: motion moved out of coverTest")
        if isinstance(o, dict) and isinstance(o.get("motion"), dict):
            o["motion"] = {k: plain_ground(v) if k in ("action", "still") and isinstance(v, str) else v for k, v in o["motion"].items()}
    done += named_inks(reply)
    done += approve_own(reply)
    import cover_build
    done += [f"{i}: a text box kept inside the profile grid" for i in cover_build.in_grid((reply or {}).get("cover_spec"))]
    done += [f"{i}: dek's last two sentences joined" for i in cover_build.short_dek((reply or {}).get("cover_spec"))]
    done += [f"{i}: the dek's sentence about what did not happen left out" for i in cover_build.only_what_happened((reply or {}).get("cover_spec"))]
    done += [f"{i}: the target's figure told once, in the dek" for i in cover_build.target_once((reply or {}).get("cover_spec"))]
    editor = re.compile(r"^studio/(artwork|editor-assets)/")
    for o in ((reply or {}).get("cover_spec") or {}).get("options") or []:
        src = (o.get("art") or {}).get("src")
        if not (src and editor.match(str(src))):
            continue
        ct = o.setdefault("coverTest", {})
        if not isinstance(ct.get("artwork"), dict):
            ct["artwork"] = {}
        rec = ct["artwork"]
        if rec.get("chose") != src:
            rec["chose"] = src
            done.append(f"{o.get('id')}: artwork.chose = art.src")
        rec.setdefault("offered", True)
        if ct.get("mode") not in ("keep", "reimagine"):
            lang = ct.get("language") or {}
            # "reimagine" only when the answer described the same medium kept with a fresh angle; otherwise the pixels as they are
            ct["mode"] = "reimagine" if all(str(lang.get(k, "")).strip() for k in ("medium", "kept", "fresh")) else "keep"
            done.append(f"{o.get('id')}: mode {ct['mode']} (an editor picture as art.src)")
    return done


def offered_ids(reply, slug):
    """coverTest.artwork.offered is the engine's own list, no answer has to copy it"""
    ids = [a["id"] for a in offered_art(slug)[:40]]
    recs = [ct["artwork"] for o in ((reply or {}).get("cover_spec") or {}).get("options") or [] if isinstance(o, dict)
            and isinstance(ct := o.get("coverTest"), dict) and isinstance(ct.get("artwork"), dict) and not isinstance(ct["artwork"].get("offered"), list)]
    for r in recs:
        r["offered"] = ids


def approve_own(reply):
    """`approved`, when the answer leaves it out: every colour the palette itself names, as the saved answers list them"""
    color = reply.get("color") if isinstance(reply, dict) else None
    if not isinstance(color, dict) or color.get("approved"):
        return []
    said = {k: v for k, v in color.items() if k not in (*UNREAD_KEYS, "signals", "seeds")}
    color["approved"] = list(dict.fromkeys(h.upper() for h in HEX.findall(json.dumps(said))))
    return ["color.approved listed from the palette"]


def named_inks(reply):
    """hexes in the cover spec, settled without a call: an ink that is one of the palette's own values becomes that token's name; a
    hex inside a sentence goes, the colour word beside it stays. Test 15 (2026-12-23): a whole second Opus answer, 14,205 tokens,
    only took "#C9C0F7" out of "plain flat lilac #C9C0F7". An ink outside the palette stays for the check."""
    reply = reply if isinstance(reply, dict) else {}
    color = reply.get("color") if isinstance(reply.get("color"), dict) else {}
    names = {}
    for k in (*TOKENS, *color):
        if isinstance(color.get(k), str) and HEX.fullmatch(color[k].strip()):
            names.setdefault(color[k].strip().upper(), k)
    done = []

    def walk(v, where):
        if isinstance(v, (dict, list)):                  # in place: the caller keeps its own references
            for k, x in (v.items() if isinstance(v, dict) else enumerate(v)):
                v[k] = walk(x, where if isinstance(v, list) else f"{where}.{k}" if where else str(k))
            return v
        if not isinstance(v, str) or not HEX.search(v):
            return v
        if HEX.fullmatch(v.strip()):
            new = names.get(v.strip().upper(), v)
        else:
            new = re.sub(r"\s*\(\s*#[0-9A-Fa-f]{6}\s*\)|\s*#[0-9A-Fa-f]{6}\b", "", v)
        if new != v:
            done.append(f"{where}: hex → {'token ' + new if HEX.fullmatch(v.strip()) else 'the colour word beside it'}")
        return new
    walk(reply.get("cover_spec"), "")
    return done


def cover_headlines(spec, slug):
    """every option's headline must name something a reader can check (a figure, a company, an index), as the dry run's
    writing gate asks of the picked cover. Test 33 (premarket-2026-12-17-v2) paid for the cover call, then stopped at the
    dry run on option c's "Three falls. Now the open." (E-228): held here, the call's own correction settles it."""
    import editorial
    import grammar as G
    import share_words

    def text(b):
        b = b if isinstance(b, dict) else {}
        return [str(t) for t in (b.get("lines") or ([b["text"]] if b.get("text") else []))]

    cj = ROOT / "studio/carousels" / slug / "carousel.json"
    car = json.loads(cj.read_text()) if cj.is_file() else {}
    slides = [s for s in car.get("slides") or [] if isinstance(s, dict)]
    lines = [str(w) for s in slides for w in G.words_of({k: s.get(k) for k in G.PUBLIC if s.get(k) is not None})]
    lines += [str(s["fact"]) for s in slides if s.get("fact")]
    comps = (car.get("practical") or {}).get("companies") or []
    out = []
    for o in spec.get("options") or []:
        head = " ".join(text(o.get("claim")))
        own = text(o.get("label")) + text(o.get("dek"))
        out += [f"{o.get('id')}: " + why.replace("slide 1: the headline", "the cover headline", 1)
                for why in editorial.headline_issues([(1, head)], own + [head] + lines, comps)]
        out += [f"{o.get('id')}: the cover's words: {x}" for x in share_words.cover(slug, o)]          # a limit without what it limits (switch 38, E-712)
        if head.strip() and not says_what_changed(head):
            out.append(f"{o.get('id')}: the cover headline \"{head.replace('*', '')}\" says no event: name what happened in a cited "
                       "fact (a rise, fall, cut, call, deal or its figure), e.g. \"JPMorgan *cuts* Manappuram\", never a standing state "
                       "like \"Manappuram lends against gold\" (E-244)")
    return out


CHANGE = re.compile(
    r"\b(?:cut|downgrade|upgrade|raise|rise|rose|risen|fall|fell|fallen|drop|slip|slide|slid|sink|sank|sunk|jump|surge|soar|plunge|"
    r"tumble|crash|rally|rallie|gain|lose|lost|beat|miss|hit|hike|slash|trim|warn|buy|bought|sell|sold|sell-?off|win|won|list|merge|"
    r"acquire|exit|quit|resign|approve|ban|block|delay|double|halve|add|shed|recover|rebound|bounce|climb|dip|ease|widen|narrow|"
    r"record|overtake|launch|sign|crack|brake|lift|stall|sag|spring|sprang|sprung|jolt|swing|swung|grow|grew|shrink|shrank|unlock|"
    r"split|stead(?:y|ie)|deal|ipo|merger|default|probe|penalty|stake|dividend|buyback|tariff|downturn|slump|spike|peak|low|high|"
    r"upgrade|selloff|outflow|inflow|tumult|freeze|halt|pause|scrap|revive|expand|shrinkage|plummet|skid|dive|leap|rebound|"
    r"expect|forecast|predict|guide|target|rate|inflation|clear|build|built|bid|fast|slow|cheap|dear|rescue|save|bail|enter|leave|join|open|close|shut|return)"
    r"(?:s|es|d|ed|ing|ped|ping|ted|ting|red|ring|ged|ging|n|er|est)?\b", re.I)
EVENT_VERB = re.compile(r"\b(?:files|filed|filing|goes public|go(?:es|ing)? public|agree[sd]?|agreeing|appoint(?:s|ed|ing)?|"
                        r"revers(?:e|es|ed|ing)|names? (?:a |its )?new|"
                        # E-573: "RBI weighs relief for gold loan lenders" and "IIFL Finance suspends gold auctions" were no event
                        # "EU pledges steadier access for Indian service firms": a promise made is an event; pledged shares are a standing state
                        r"(?<!promoter )(?<!share )(?<!stock )(?<!loan )(?<!gold )pledges (?!(?:by|on|of|from|and|are|remain|stay|keep|worry)\b)(?=\w)|"
                        r"weigh(?:s|ed)?(?! on\b)|consider(?:s|ed)|explor(?:es|ed)|asks?(?! about\b)|asked|seeks?|sought|urge[sd]?|propos(?:es|ed)|"
                        r"plans to|relax(?:es|ed)?|stops?|stopped|suspend(?:s|ed)?|allow(?:s|ed)|reject(?:s|ed)?|refuse[sd]?)\b", re.I)   # E-423: verb forms only, so "keeps a file" tells no event
NUMBER = re.compile(r"\d|\b(?:one|two|three|four|five|six|seven|eight|nine|ten|first|second|third|fourth|fifth|half|twice|"
                    r"triple|quarter|hundred|thousand|lakh|crore|million|billion)\b", re.I)


NO_EVENT = re.compile(r"(?i)^(?:a look at |here['’]s )?(?:what|how|why|who)\b|\b(?:never|here|where)\b(?: \w+)?$")      # these set up a subject, they tell nothing


def says_what_changed(head):
    """a cover claim tells an event: a figure, or a word for a move, a call or a deal. Test 57 (gold loans): all three Sonnet reviews
    refused "Manappuram Finance lends against a moving gold price", though the facts held the event (JPMorgan cut the stock to
    Neutral), E-244"""
    t = head.replace("*", "")
    return bool(NUMBER.search(t) or CHANGE.search(t) or EVENT_VERB.search(t) and not NO_EVENT.search(t))


def problems(reply, slug):
    """every engine check the answer can be held to before anything is bought"""
    import cover_build
    import palette_seeds
    out = []
    color, spec = reply.get("color"), reply.get("cover_spec")
    if not isinstance(color, dict) or not isinstance(spec, dict) or not isinstance(reply.get("strategy"), str):
        return ["the answer needs color (object), cover_spec (object) and strategy (text)"]
    missing = [k for k in COLOR_KEYS if k not in color and not (k in UNREAD_KEYS and short_answer(slug))]
    if missing:
        out.append(f"color.json misses {', '.join(missing)}")
    for k in TOKENS:
        if k in color and not (isinstance(color[k], str) and HEX.fullmatch(color[k].strip())):
            out.append(f"color.{k} must be one #RRGGBB hex")
    if color.get("chosen_by") != "colorist":
        out.append('color.chosen_by must be "colorist"')
    if HEX.search(json.dumps(spec)):
        out.append("cover_spec carries a hex: inks are color.json token names")
    kind = (re.match(r"(premarket|postmarket|midday|evening)", slug) or [None, ""])[1]
    import cover_quality                                 # PR 5: ladder, spacing, contrast, printing text — before any purchase
    out += cover_quality.problems(spec, color, slug)
    cover_build.lift(spec, color, kind)
    out += cover_build.problems(spec, color, kind)
    for o in spec.get("options") or []:                  # zero financial errors: a cover figure is a confirmed notes fact
        _, missing = cover_build.cite_figures(o, slug)
        if missing:
            out.append(f"{o.get('id')}: cover figure(s) {', '.join(missing)} match no confirmed fact in notes.md — print only "
                       "figures from the confirmed facts above, as written there")
        out += [f"{o.get('id')}: {x}" for x in cover_build.fact_words(o, slug)]
        out += cover_build.told_negatives(o)
    out += edition_plan.cover_names(slug, reply)         # a company by its full name, before the pictures are bought
    out += cover_headlines(spec, slug)                   # who did what, held here and not first at the dry run (E-228)
    import leaders                                       # test 15 (2026-12-22): options failed on this after Opus had answered
    d = ROOT / "studio/carousels" / slug
    ok, why = leaders.strategy(d, reply["strategy"])
    if not ok:
        out.append("strategy: " + why)
    offered = {a["src"] for a in offered_art(slug)}
    editor = re.compile(r"^studio/(artwork|editor-assets)/")
    for o in spec.get("options") or []:
        oid, art, ct = o.get("id"), o.get("art") or {}, o.get("coverTest") or {}
        src = art.get("src")
        if src and src not in offered and not (ROOT / src).is_file():
            out.append(f"{oid}: art.src {src} is not an offered picture")
        # evening-2026-12-19 (E-117): option a sent a Seedream "reimagine" of the editor's picture, and the poster then failed
        # "Editor art kept" — that gate wants the editor's own pixels on the page. A chosen editor picture is the art itself.
        act = str((o.get("motion") or {}).get("action") or "")
        if len(re.findall(r"\w+", act)) < 8:
            out.append(f"{oid}: motion.action must name, in a sentence, what physically moves in the picture (the cover loop)")
        art_rec = ct.get("artwork") if isinstance(ct.get("artwork"), dict) else None
        chose = (art_rec or {}).get("chose")
        if chose and editor.match(str(chose)) and src != chose:
            # the gate reads artwork.chose: a base picture must reach the page as its own pixels (a taste-only picture: chose null)
            out.append(f"{oid}: coverTest.artwork.chose {chose} makes it the base, so it must be art.src (kept, upscaled by the "
                       "engine), not a Seedream redraw — a generated base fails 'Editor art kept' (E-086). Taste only: chose null")
        if not art_rec or not all(k in art_rec for k in ("offered", "chose", "why", "taste")):
            out.append(f"{oid}: coverTest.artwork needs offered, chose, why and taste (gate 'Artwork 60/40')")
        mode = ct.get("mode")
        if src and editor.match(src):
            if mode not in ("keep", "reimagine"):
                out.append(f'{oid}: coverTest.mode "keep" or "reimagine" with an editor picture as art.src')
            if art_rec and art_rec.get("chose") != src:
                out.append(f"{oid}: coverTest.artwork.chose must be the art.src it uses")
            if mode == "reimagine" and not all(str((ct.get("language") or {}).get(k, "")).strip() for k in ("medium", "kept", "fresh")):
                out.append(f"{oid}: reimagine needs coverTest.language medium, kept and fresh")
    with tempfile.TemporaryDirectory() as t:              # the colorist's seed checks, on a scratch copy
        t = Path(t) / slug
        t.mkdir()
        (t / "color.json").write_text(json.dumps(color))
        seeds = ROOT / "studio/carousels" / slug / "palette-seeds.json"
        if seeds.is_file():
            shutil.copy(seeds, t / "palette-seeds.json")
        out += [line.lstrip("✗ ").strip() + seed_detail(color, line, seeds) for ok, line in palette_seeds.check_rows(t, record=False)
                if not ok]
    if not out:                                          # only a sound spec is worth a browser: the type as it really sets
        # line breaks and sizes are the code's to set, never a reason to ask again or to stop (E-136)
        out += cover_build.fit_type(spec, color, slug, lambda s: cover_quality.problems(s, color, slug) + cover_build.problems(s, color, kind))
    return out


ALIASES = {"cover-spec": "cover_spec", "coverSpec": "cover_spec", "cover": "cover_spec", "palette": "color", "colour": "color",
           "color_json": "color", "cover_strategy": "strategy"}


def extract(raw):
    """the answer object from a reply: a ```json fence, else the first decodable object holding color / cover_spec (at any depth,
    under any of the usual aliases). C0 (2026-12-19): one reply carried text around the JSON, one had another shape."""
    text = raw or ""
    fence = re.search(r"```(?:json)?\s*(\{.*\})\s*```", text, re.S)
    cands = [fence.group(1)] if fence else []
    whole = mend(fence.group(1) if fence else text)     # the whole answer first, brace slips mended (C4), then any fragment
    if isinstance(whole, dict):
        cands.insert(0, whole)
    dec = json.JSONDecoder()
    for m in re.finditer(r"\{", text):
        try:
            obj, _ = dec.raw_decode(text[m.start():])
        except ValueError:
            continue
        cands.append(obj)
        if isinstance(obj, dict) and len(json.dumps(obj)) > 500:
            break

    def norm(o, depth=0):
        if not isinstance(o, dict) or depth > 3:
            return None
        o = {ALIASES.get(k, k): v for k, v in o.items()}
        if "color" in o or "cover_spec" in o:
            return o
        return next((r for v in o.values() for r in [norm(v, depth + 1)] if r), None)
    for c in cands:
        if isinstance(c, str):
            try:
                c = json.loads(c)
            except ValueError:
                continue
        got = norm(c)
        if got:
            return got
    raise ValueError("no answer object (color, cover_spec, strategy) in the reply")


from json_mend import mend  # noqa: E402  (C4: brace slips mended locally, shared with the coordinator)


def problem_key(line):
    """a problem without its measurements: "a: claim 100 px …" and "a: claim 104 px …" are the same failure"""
    return re.sub(r"\d+(?:\.\d+)?", "#", str(line)).split(" — ")[0][:80]


def regressions(before, after):
    """PR 5 (plan of 2026-12-21: "reject repairs introducing mandatory failures"): problems in the repaired answer that the
    answer it repaired did not have. Every creative problem is mandatory (the step fails on any of them)."""
    if not before:
        return []
    old = {problem_key(p) for p in before}
    return [p for p in after if problem_key(p) not in old]


def repair_prompt(reply, issues, raw=""):
    body = json.dumps(reply, ensure_ascii=False, separators=(",", ":")) if reply else (raw or "")[-30000:]
    return ("Your answer below fails these engine checks. Return the WHOLE answer again as ONE JSON object "
            '{"color": …, "cover_spec": …, "strategy": "…"} and nothing else, with only what the checks name changed.\n'
            + "\n".join(f"- {p}" for p in issues) + "\n\nYOUR ANSWER:\n" + body)


def asked_parts(reply, issues):
    """what a correction has to see: when every fault stands in an option, those options and the palette's colours, else the whole answer. The second
    request resent all of it for two headlines (8,627 to 9,341 tokens, of which about 5,500 are the answer)"""
    named = [m[1] if (m := re.match(r"([a-z]): ", p)) else "" for p in issues]
    options = ((reply.get("cover_spec") or {}).get("options") or [])
    if not all(named) or not set(named) <= {o.get("id") for o in options}:
        return reply
    trim = lambda o: {k: v if k != "coverTest" or not isinstance(v, dict) else {a: b for a, b in v.items() if a != "artwork" or "artwork" in " ".join(issues)}  # noqa: E731
                      for k, v in o.items()}
    return {"color": {k: v for k, v in reply["color"].items() if isinstance(v, str) and HEX.fullmatch(v.strip())},
            "cover_spec": {"options": [trim(o) for o in options if o.get("id") in named]}}


def patch_prompt(reply, issues, facts=()):
    """13_lean_creative: the repair writes only what the checks name (test 15: a full rewrite, 5,572 tokens out, for two phrases)"""
    return ("Your answer below fails these engine checks. Return ONE JSON object holding ONLY the parts to change, nested exactly as "
            'in your answer: e.g. {"cover_spec": {"options": [{"id": "c", "claim": {"size": 88}}]}}. Name an option by its id. A list '
            "other than options is replaced whole; null removes a key. Everything you leave out stays as it is. No prose.\n"
            + "\n".join(f"- {p}" for p in issues) + ("\n\nVERIFIED FACTS:\n" + "\n".join(facts) if facts else "") + "\n\nYOUR ANSWER:\n"
            + json.dumps(asked_parts(reply, issues) if facts else reply, ensure_ascii=False, separators=(",", ":")))


def patched(old, new):
    """the earlier answer with the repair's parts laid over it; a whole answer replaces it"""
    if all(k in new for k in ("color", "cover_spec", "strategy")):
        return new

    def lay(a, b):
        if not isinstance(a, dict) or not isinstance(b, dict):
            return b
        out = dict(a)
        for k, v in b.items():
            if v is None:
                out.pop(k, None)
            elif k == "options" and isinstance(v, list) and isinstance(a.get(k), list):
                fix = {o["id"]: o for o in v if isinstance(o, dict) and o.get("id")}
                out[k] = [lay(o, fix[o["id"]]) if isinstance(o, dict) and o.get("id") in fix else o for o in a[k]]
            else:
                out[k] = lay(a.get(k), v)
        return out
    return lay(json.loads(json.dumps(old)), new)


def read_patch(raw):
    try:
        return extract(raw)
    except ValueError:
        got = mend(raw or "")
        if isinstance(got, dict) and isinstance(got.get("strategy"), str):
            return {"strategy": got["strategy"]}
        raise


def lean(slug):
    """2026-12-23, switch 13_lean_creative: sheets inside the message (one request, no Read turns) and repairs that return only
    the changed parts"""
    import post_budget
    return post_budget.phase_on("13_lean_creative", slug)


LEAN_PHASE = "22_lean_opus"
LEAN_PIXELS = 1_150_000      # a sheet above this is sent as a smaller copy (about 1,500 tokens each instead of up to 4,800)
LEAN_EFFORT = "medium"       # claude --effort: the cover call spent ~7,000 of its 11,047 output tokens thinking (test 21)
LOW_PHASE, LOW_EFFORT = "23_low_effort_opus", "low"
# E-243: medium cut nothing measurable. Five cover calls of 24 Dec were 12,117-12,604 input + 10,529-11,920 output tokens, of which
# the answer itself is about 3,300-3,600 (13,300-14,500 characters): about 7,000 thinking, so 22,600-24,200 a call against 20,000


def lean_opus(slug):
    """plan step 8 (E-216): the Opus cover call with smaller sheets and a medium thinking effort, per post (model-routing
    phase_slugs 22_lean_opus); with 23_low_effort_opus too, a low effort (E-243). → the effort, or "" when off"""
    import post_budget
    if not slug or not post_budget.phase_on(LEAN_PHASE, slug):
        return ""
    return LOW_EFFORT if post_budget.phase_on(LOW_PHASE, slug) else LEAN_EFFORT


def small_sheets(sheets, work):
    """→ the sheets, each above LEAN_PIXELS as a resized JPEG copy in work (a tall strip keeps its width over its height)"""
    from PIL import Image
    out = []
    for s in sheets:
        im = Image.open(s)
        w, h = im.size
        if w * h <= LEAN_PIXELS:
            out.append(s)
            continue
        k = (LEAN_PIXELS / (w * h)) ** 0.5
        to = Path(work) / f"small-{Path(s).stem}.jpg"
        im.convert("RGB").resize((max(1, int(w * k)), max(1, int(h * k))), Image.LANCZOS).save(to, quality=88)
        out.append(str(to))
    return out


def call(text, sheets, log_rows, model="opus", local_env=None, inline=False, slug=None):
    """one Opus call: Read only, scoped to the sheets' folder (inside a build, through the role server, which holds the keys;
    local_env: the role server itself, which calls Claude directly with its own environment)"""
    import os
    t0 = time.time()
    if os.environ.get("RM_STUDIO_ROLE_SOCKET") and local_env is None:
        import studio_role
        got = studio_role.call_role_server("creative-call", json.dumps(
            {"prompt": text, "sheets": sheets, "inline": inline}, ensure_ascii=False))    # the server knows its own slug
        rc, reply, rows, error = (75 if got.get("retry_at") else 1 if got.get("error") else 0), got.get("result") or "", got.get("usage") or [], \
            str(got.get("error") or "")[:400]
    else:
        import studio_role
        det, rc, reply, error = {}, 0, "", ""
        try:
            reply = run_vision(text, sheets, local_env if local_env is not None else os.environ, det, model, inline,
                               lean=lean_opus(slug))
        except studio_role.RoleFailure as exc:
            rc, error = (75 if exc.retry_at else 1), str(exc)[:400]
        rows = [det] if det else []
    log_rows.append({"provider": "claude-opus", "role": "creative-director", "rc": rc, "seconds": round(time.time() - t0),
                     "chars_in": len(text), "sheets": len(sheets), "usage": rows, **({"error": error} if error else {})})
    if rc:
        raise RuntimeError("limit" if rc == 75 else f"opus failed (exit {rc}): {error}")
    return reply


def run_vision(text, sheets, env, detail, model="opus", inline=False, lean=False):
    """Claude with the Read tool only, run from the sheets' folder (no CLAUDE.md, no settings, no MCP); a text-only repair passes
    no sheets and runs bare"""
    import studio_role
    import call_limits
    folder = Path(sheets[0]).parent if sheets else ROOT
    if not sheets:
        return studio_role.run_claude(folder, "creative-director", model, text,
                                      {**env, "CLAUDE_RUN_BARE": "1", **call_limits.call_env("creative", vision=False)},
                                      tools=[], budget=900, detail=detail)
    if inline:
        import tempfile
        with tempfile.TemporaryDirectory(prefix="creative-") as work:
            stream = Path(work) / "messages.json"
            sent = small_sheets(sheets, work) if lean else sheets
            stream.write_text(json.dumps([{"text": text, "images": [{"label": Path(s).name, "path": str(Path(p).resolve())}
                                                                    for s, p in zip(sheets, sent)]}], ensure_ascii=False))
            return studio_role.run_claude(folder, "creative-director", model, "(the message is in CLAUDE_RUN_STREAM)",
                                          {**env, "CLAUDE_RUN_STREAM": str(stream), **call_limits.call_env("creative", vision=True),
                                           "CLAUDE_RUN_MAX_TURNS": "1",
                                           **({"CLAUDE_RUN_EFFORT": lean if isinstance(lean, str) else LEAN_EFFORT} if lean else {})},
                                          tools=[], budget=900, detail=detail)
    return studio_role.run_claude(folder, "creative-director", model, text,
                                  {**env, "CLAUDE_RUN_VISION": str(folder), **call_limits.call_env("creative", vision=True)},
                                  tools=["Read"], budget=900, detail=detail)


def refused_yet_fine(slug):
    """a saved answer an earlier attempt refused and today's checks accept, for the same story: nothing is asked. Opus's whole cover for
    midday-2026-12-26-v5 (22,756 tokens) was refused for one dek line a few px too wide, which code now sets again (E-530). An answer
    older than the newest plan or slide words belongs to another telling; a creative redo asks afresh → (reply, key) or (None, None)"""
    import os
    import art_direction
    import cover_build
    import paid_calls
    d = ROOT / "studio/carousels" / slug
    rows = paid_calls.load(d)
    told = max((r.get("at") or "" for r in rows.values() if r.get("step") in ("facts", "plan", "slides")), default="")
    if os.environ.get("RM_PAID_FRESH") == "1":
        return None, None
    mine = [(key, r) for key, r in sorted(rows.items(), key=lambda x: x[1].get("at") or "", reverse=True)
            if r.get("step") == "creative" and r.get("status") == "rejected" and r.get("refused_reply") and (r.get("at") or "") > told]
    for i, (key, r) in enumerate(mine):
        try:
            try:
                got = extract(r["refused_reply"])
                whole = len((got.get("cover_spec") or {}).get("options") or []) == 2 and got.get("color")
            except ValueError:
                whole = False
            if not whole:               # the repair was a patch: laid on the whole answer it repaired, of the same attempt (E-612)
                base = next((x["refused_reply"] for _, x in mine[i + 1:] if x.get("attempt") and x["attempt"] == r.get("attempt")), None)
                if not base:
                    continue
                got = extract(base)
                normalize(got), edition_plan.cover_label(slug, got), cover_build.right_spans(got.get("cover_spec"), slug)
                got = patched(got, read_patch(r["refused_reply"]))
            if art_direction.on(art_direction.APPROACHES, slug):
                art_direction.answer(got, slug), offered_ids(got, slug)       # both ran on the paid path only, so a kept answer always failed here
            normalize(got), edition_plan.cover_label(slug, got), cover_build.right_spans(got.get("cover_spec"), slug), cover_build.two_breaths(got.get("cover_spec"))
            if len((got.get("cover_spec") or {}).get("options") or []) == 2 and got.get("color") and not problems(got, slug):
                return got, key
        except (ValueError, KeyError, TypeError, AttributeError):       # a repair's fragment is no whole answer
            continue
    return None, None


def direct(slug, *, write=True, replies=None, context="production", local_env=None):
    """→ (reply, problems, calls, log_rows). replies: recorded answers replayed instead of calls (tests, the regression set)."""
    import call_limits
    if context == "production" and replies is None:
        sheets_ready(slug, ROOT / "studio/carousels" / slug)
        if write:
            import paid_calls
            got, key = refused_yet_fine(slug)
            if got:
                paid_calls.restore(ROOT / "studio/carousels" / slug, key)
                save(slug, got)
                paid_calls.settle(ROOT / "studio/carousels" / slug, [key], True)
                print("creative: the saved answer passes today's checks: nothing is asked")
                return got, [], 0, []
    text, sheets = brief(slug)
    guard = call_limits.Guard(slug, "creative")      # PR 4: one call + at most one text-only repair, enforced here
    slim = lean(slug)
    known = []
    if short_answer(slug):                              # "from the confirmed facts above" stood in a correction that showed none
        f = ROOT / "studio/carousels" / slug / "notes.md"
        known = [fact_line(k, v)[:240] for k, v in list(confirmed_facts(f.read_text() if f.is_file() else "").items())[:30]]
    log_rows, reply, issues, calls, raw, raws, seen, keys = [], None, None, 0, "", [], [], []
    while calls < guard.max_calls:
        if replies is not None:
            if not replies:
                break
            raw = replies.pop(0)
        else:
            first = calls == 0
            ask = text if first else patch_prompt(reply, issues, known) if slim and reply else repair_prompt(reply, issues, raw)
            pics = sheets if first else []

            def send():
                guard.before_call("claude-opus")
                return call(ask, pics, log_rows, local_env=local_env, slug=slug, **({"inline": True} if slim and pics else {}))
            if context == "production":         # a crash after Opus answered replays the saved answer (engine/paid_calls.py)
                import paid_calls
                raw, key, reused = paid_calls.ask(ROOT / "studio/carousels" / slug, "creative", "claude-opus", ask, send, pics)
                keys.append(key)
                if reused:
                    log_rows.append({"provider": "claude-opus", "role": "creative-director", "rc": 0, "seconds": 0, "usage": [],
                                     "reused": True})
            else:
                raw = send()
            v = guard.after_call((log_rows[-1].get("usage") or [{}])[0] if log_rows and log_rows[-1].get("usage") else {})
            if v:
                log_rows[-1]["violation"] = v
        calls += 1
        raws.append((raw or "")[-40000:])
        if not (raw or "").strip():
            issues = ["Empty creative response; no content for a text-only repair"]
            seen.append(issues)
            break
        try:
            got = patched(reply, read_patch(raw)) if slim and reply else extract(raw)
        except ValueError as exc:
            issues = issues if slim and reply else [str(exc)]     # an unreadable patch leaves the answer and its problems standing
            seen.append(issues)
            continue
        import cover_build
        import art_direction
        ordered = art_direction.answer(got, slug) if art_direction.on(art_direction.APPROACHES, slug) else []       # orders → prompts, by code
        offered_ids(got, slug)
        fixed = ordered + normalize(got) + edition_plan.cover_label(slug, got) \
            + [f"{i}: “since listing” told as this year, as its fact does" for i in cover_build.right_spans(got.get("cover_spec"), slug)] \
            + [f"{i}: a second line too long for one breath is two sentences" for i in cover_build.two_breaths(got.get("cover_spec"))]
        if fixed and log_rows:
            log_rows[-1]["normalized"] = fixed
        found = problems(got, slug)
        seen.append(found)
        worse = regressions(issues, found) if reply is not None and found else []
        if worse:                       # PR 5: a repair that adds a failure is rejected; the earlier answer stands
            if log_rows:
                log_rows[-1]["repair_rejected"] = worse[:6]
            print(f"creative repair rejected: {len(worse)} new problem(s) — {'; '.join(worse[:3])}", file=sys.stderr)
            continue
        reply, issues = got, found
        if not issues:
            break
    if log_rows:
        log_rows[-1]["raw"] = raws          # the bench report keeps the replies; the production ledger never does
        for row, found in zip(log_rows, seen):
            row["problems_found"] = found[:12]   # first-pass rate = calls whose answer needed no repair
    if write and reply and not issues:
        save(slug, reply)
        for line in re.findall(r"(?m)^\W*(CHECK slide .+)$", reply["strategy"]):       # "₹349.80 against ₹538 is about 35 %, not 30 %" was in a file nobody read
            print(f"· the cover artist asks: {line}")
    if keys and write:
        import paid_calls
        paid_calls.settle(ROOT / "studio/carousels" / slug, keys, bool(reply and not issues))
    record(slug, log_rows, calls, issues, context)
    if context == "production":
        import step_result as sr
        try:
            sr.record(slug, sr.StepResult("creative", "done" if reply and not issues else "failed",
                                          calls=sr.claude_calls(log_rows, "creative-director"), problems=issues or [],
                                          outputs=[f"studio/posters/{slug}-cover/cover-spec.json", f"studio/carousels/{slug}/color.json"]
                                          if write and reply and not issues else [],
                                          error="" if reply else "no valid answer"))
        except (OSError, ValueError) as exc:
            print(f"(step row not written: {exc})", file=sys.stderr)
    return reply, issues or [], calls, log_rows


def save(slug, reply):
    cd, d = cover_dir(slug), ROOT / "studio/carousels" / slug
    cd.mkdir(parents=True, exist_ok=True)
    color = {**reply["color"], "chosen_by": "colorist", "madeBy": "creative-director"}
    for target in (cd / "color.json", d / "color.json"):
        target.write_text(json.dumps(color, indent=1, ensure_ascii=False) + "\n")
    (cd / "cover-spec.json").write_text(json.dumps(reply["cover_spec"], indent=1, ensure_ascii=False) + "\n")
    (d / "cover-strategy.md").write_text(reply["strategy"].strip() + "\n")
    import art_direction
    if art_direction.on(art_direction.APPROACHES, slug):
        art_direction.keep(slug, reply)
    if art_direction.on(art_direction.ATTRIBUTION, slug):                  # who asked and who decided: advisory, before a picture is bought
        import attribution
        print("\n".join(attribution.lines(attribution.post(slug))))
    try:                                    # the slides take the colorist's per-slide palette + chrome now (P1, O25)
        import slide_fields
        slide_fields.fill(slug, d=d)
    except Exception as exc:
        print(f"slide_fields: {exc}", file=sys.stderr)


def record(slug, rows, calls, issues, context):
    if context != "production":
        return
    p = ROOT / "studio/model-usage/creative.jsonl"
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("a") as f:
        f.write(json.dumps({"slug": slug, "at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "calls": calls,
                            "open_problems": len(issues or []),
                            "attempts": [{k: r[k] for k in ("provider", "rc", "seconds", "sheets", "error", "reused", "problems_found") if r.get(k) not in (None, "")}
                                         for r in rows]}, ensure_ascii=False) + "\n")


def bench(slugs, run_id=None):
    """replay on shipped posts (their own sheets, notes and plan), nothing written to the post: answers, problems and Claude
    usage per post → studio/benchmarks/coordinator/<run>/creative/. PASS = every post valid in ≤ 2 calls with measured usage."""
    import editorial_coordinator as ec
    run_id = run_id or time.strftime("%Y%m%d-%H%M%S", time.gmtime())
    out = ROOT / "studio/benchmarks/coordinator" / run_id / "creative"
    out.mkdir(parents=True, exist_ok=True)
    rows = []
    for slug in slugs:
        t0 = time.time()
        try:
            reply, issues, calls, log_rows = direct(slug, write=False, context="bench")
        except (RuntimeError, OSError, ValueError, KeyError) as exc:
            reply, issues, calls, log_rows = None, [f"could not run: {exc}"], 0, []
        u = ec.usage_of(log_rows)
        claude = u["providers"].get("claude", {})
        (out / f"{slug}.json").write_text(json.dumps({"reply": reply, "problems": issues, "calls": log_rows}, indent=1,
                                                     ensure_ascii=False) + "\n")
        first = (log_rows[0].get("problems_found") if log_rows else None)
        rows.append({"slug": slug, "calls": calls, "problems": len(issues), "first_pass": first == [],
                     "first_problems": first or [], "seconds": round(time.time() - t0),
                     "claude_pct": claude.get("session_pct"), "claude_state": claude.get("state"),
                     "tokens": {k: u[k] for k in ("input", "cache_read", "cache_write", "output")},
                     "verdict": "PASS" if not issues and calls <= 2 else "FAIL"})
        print(f"{slug}: {rows[-1]['verdict']} · {calls} call(s) · {len(issues)} problem(s) · Claude "
              f"{claude.get('session_pct')} % ({claude.get('state')})" + "".join(f"\n  ✗ {p}" for p in issues[:8]))
    measured = all(r["claude_state"] == "measured" for r in rows)
    report = {"run": run_id, "label": __import__("os").environ.get("RM_BENCH_LABEL", ""), "posts": rows,
              "first_pass_rate": round(sum(r["first_pass"] for r in rows) / len(rows), 2) if rows else None,
              "verdict": "PASS" if rows and all(r["verdict"] == "PASS" for r in rows) and measured else "FAIL",
              "consumption": "measured" if measured else "partial"}
    (out / "report.json").write_text(json.dumps(report, indent=1) + "\n")
    print(f"creative bench {run_id}: {report['verdict']} ({report['consumption']} usage)")
    return report


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["brief", "run", "check", "bench"])
    ap.add_argument("slug")
    ap.add_argument("reply", nargs="*")
    ap.add_argument("--dry", action="store_true")
    ap.add_argument("--run-id")
    a = ap.parse_args()
    if a.cmd == "bench":
        return 0 if bench([a.slug, *a.reply], a.run_id)["verdict"] == "PASS" else 1
    if a.cmd == "brief":
        text, sheets = brief(a.slug)
        print(text)
        print(f"\n[{len(text):,} chars · sheets: {', '.join(sheets) or 'none'}]")
        return 0
    if a.cmd == "check":
        issues = problems(extract(Path(a.reply[0]).read_text()), a.slug)
        print("\n".join(f"✗ {p}" for p in issues) or "✓ creative answer passes every engine check")
        return 1 if issues else 0
    reply, issues, calls, rows = direct(a.slug, write=not a.dry)
    print(f"{calls} call(s) · {len(issues)} open problem(s)" + "".join(f"\n✗ {p}" for p in issues))
    return 1 if issues else 0


if __name__ == "__main__":
    sys.exit(main())
