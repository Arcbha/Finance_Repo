#!/usr/bin/env python3
"""engine/whitepaper.py — the studio's rulebook as one document for RM Inbox → More → Rulebook (editor 2026-11-27: "a section in More
which details the rules in the repo, rules on agents and how many types of agents there are … a whitepaper of rules: audit rules,
quality rules, creativity etc.").

    python3 engine/whitepaper.py        → studio/WHITEPAPER.md (rebuilt from the sources below; run hourly by .github/workflows/schedule.yml)

Generated, never hand-edited — every line comes from the files that actually govern the studio:
  house rules      AGENTS.md (the sections the agents read)
  agents           .claude/agents/*.md front matter (name, description, model)
  commands         .claude/commands/*.md front matter
  audit gates      engine/carousel.py and engine/poster.py check("…") calls (name + what it wants)
  taste & quality  studio/PLAYBOOK.md P/T rules
"""
import ast, re
from datetime import datetime, timezone
from pathlib import Path

from studio_models import role_matrix, routing

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "studio/WHITEPAPER.md"


def front(p):
    t = p.read_text(errors="ignore")
    m = re.match(r"---\n(.*?)\n---", t, re.S)
    d = {}
    for line in (m.group(1).splitlines() if m else []):
        if ":" in line:
            k, v = line.split(":", 1); d[k.strip()] = v.strip().strip('"')
    return d


def first(s, n=260):
    s = re.sub(r"\s+", " ", s).strip()
    m = re.match(r"(.{40,%d}?[.!?])(\s|$)" % n, s)
    return (m.group(1) if m else s[:n].rstrip() + ("…" if len(s) > n else ""))


def gates(path):
    tree = ast.parse(path.read_text())
    out, seen = [], set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and getattr(node.func, "id", "") == "check" and node.args and isinstance(node.args[0], ast.Constant):
            name = node.args[0].value
            want = node.args[-1]
            w = want.value if isinstance(want, ast.Constant) and isinstance(want.value, str) else ""
            if name not in seen:
                seen.add(name); out.append((name, first(w, 220)))
    return out


def agents_md_sections():
    t = (ROOT / "AGENTS.md").read_text()
    keep = ["Reply protocol", "Data rules", "Visual rules", "Colour — the colorist's, iron gate", "Script rules",
            "Stories by link", "Schedule · artwork shelf", "Bookmarks", "When something new goes wrong", "References — for learning taste"]
    parts = re.split(r"\n## ", t)
    out = []
    for p in parts:
        title = p.split("\n", 1)[0].strip()
        if any(title.startswith(k) for k in keep):
            body = p.split("\n", 1)[1] if "\n" in p else ""
            bullets = [l for l in body.splitlines() if l.startswith("- ")]
            paras = [l for l in body.split("\n\n") if l.strip() and not l.strip().startswith(("-", "|", "```"))]
            out.append((title, [first(b[2:], 420) for b in bullets] or [first(x, 420) for x in paras[:3]]))
    studio = t.split("## Studio pipeline", 1)[1] if "## Studio pipeline" in t else ""
    sb = [first(l[2:], 420) for l in studio.splitlines() if l.startswith("- **")]
    if sb:
        out.append(("Studio rules (carousels, posters, reels)", sb))
    return out


def playbook():
    p = ROOT / "studio/PLAYBOOK.md"
    if not p.exists():
        return []
    return [first(l[2:], 300) for l in p.read_text().splitlines() if re.match(r"- [PT]\d+ ", l)]


# Two divisions only (editor 2026-11-27: "just 2 divisions of Carousel and Reel, and when you click on it it expands"):
# everything an agent working on that format obeys sits in its division. RM Inbox → More → Rulebook renders each `## ` as one
# collapsible block. Pipeline order and owners mirror .claude/commands/carousel.md · premarket.md · postmarket.md · reel.md.
PRINCIPLES = [
    "**The library expands the horizon; it never limits creativity.** References teach taste; agents make something of their own (replicate mode only when the editor asks).",
    "**Colour is the colorist's — iron gate.** Nobody else chooses a colour; `engine/color_gate.py` blocks any colour it never approved.",
    "**Two sources for every figure**, the news source never named on screen, no buy/sell calls (SEBI).",
    "**Every editor rule is a check.** A rule that can be missed gets an audit gate and an error-log entry.",
    "Nothing is ever posted by itself — the editor posts from RM Inbox.",
]
CAROUSEL_STEPS = [
    ("storyteller", "Facts: two sources per figure, prices.json checks, the lens and the stake → notes.md (news posts: the picks)."),
    ("desk-editor", "News posts only — `picks`: judges the picks before anything is built (useful today, fresh, balanced, SEBI-safe)."),
    ("freshness", "Checks recent posts for visual repetition and reviews the new artwork."),
    ("pop-wit", "Offers a story-relevant pop-culture cue when applicable."),
    ("poster-artist", "One call for slide 1 cover options, shared palette and visual strategy. Saves the handoff."),
    ("coordinator", "Finishes the selected cover and its loop. Builds slides 2 onward and their fresh artwork, then handles revisions."),
    ("spacer", "`plan` after the storyboard; `fix` after the build until engine/spacing.py passes (gate \"Spacing\")."),
    ("desk-editor", "`final`: reads the rendered carousel as a reader (accuracy, clarity, follow and CTA rules) → PASS or fixes."),
    ("learner", "On `/rate`: journal entry, PLAYBOOK evidence counts, exemplars."),
]
CAROUSEL_RULEBOOKS = [
    ("engine/CAROUSEL.md", "the carousel spec: slide types, house type system, slide 3, follow slide, no summary slide"),
    ("studio/SCRIPT-RULEBOOK.md §8–10", "the story on slides: cover = hook (≤ 9 words), rehooks, standard format uses a solo follow slide; Daily News keeps each interior slot for a story"),
    ("studio/VISUAL-MATRIX.md", "the slot plan: one signature, one never-reused wild, data, explainers (memes are the editor's)"),
    ("studio/COVER-PLAYBOOK.md", "the cover: claim + tension word, one focal point, huge type, contrast, 3-second test 5/5, drives the story"),
    ("studio/POSTERS.md", "the poster-artist's taste memory (covers and posters)"),
    ("studio/follow/README.md", "standard carousel follow calls: slide 3 footer and solo follow slide; Daily News uses each slot for a story"),
    (".claude/commands/premarket.md · postmarket.md", "the 8-slide pre-market and post-market formats"),
    ("studio/schedule/README.md", "schedules, the artwork shelf, build-now from the app"),
]
CAROUSEL_CMDS = ["/carousel", "/premarket", "/postmarket", "/poster", "/color", "/run-due", "/resume", "/rate", "/study", "/consolidate"]
REEL_STEPS = [
    ("storyteller", "Phase A: facts (two sources), the lens, the stakes and the script by the SCRIPT-RULEBOOK; automatic script check."),
    ("colorist", "`choose`: palette + grade before anything is built; `check` judges the render."),
    ("hook-director", "S1 HOOK (0 → ~3 s): design language, 3 concepts, builds the strongest; hook_check + hook_novelty."),
    ("explainer-director", "S2 EXPLAINER: THE TURN out of the hook, the facts, a related second design language; turn_check."),
    ("setpiece-director", "S3 INDUSTRY SET PIECE: the data becomes the industry's own object or process; setpiece_check."),
    ("director", "Assets, sections 4+, and the voice re-anchor (`/reel <slug> voice`)."),
    ("broll-artist", "Cinematic / trailer reels: a literal and a larger-than-life B-roll pick per sentence."),
    ("builder", "Fetch, compile, stills, the preview MP4, style audit; applies the critic's fixes."),
    ("critic", "Judges the render against golden + one exemplar: at most 5 shot-list fixes, 2 loops."),
    ("pacer", "Rhythm, beat lengths, hits on words — PASS required to publish."),
    ("transitioner", "Hand-offs, cuts and easing curves — PASS required to publish."),
    ("learner", "On `/rate`: journal entry, PLAYBOOK evidence counts, exemplars."),
]
REEL_RULEBOOKS = [
    ("studio/SCRIPT-RULEBOOK.md", "hook · lock-in · body 1 · rehook · body 2 · closing · CTA; the `## Structure` map"),
    ("studio/SECTIONS.md", "the three opening sections S1 hook · S2 explainer · S3 set piece and who owns each"),
    ("golden/MOTION-SYSTEM.md", "the studio motion spec — the golden reel wins any disagreement"),
    ("studio/TRAILER-PLAYBOOK.md · studio/BROLL.md", "cinematic / trailer reels and their B-roll"),
    ("studio/HOOKS.md · EXPLAINER.md · SETPIECES.md", "taste memory of the three section directors"),
    ("studio/PACING.md · TRANSITIONS.md · COLOR.md", "pacing, easing and colour taste (publish gates)"),
    ("studio/film-styles/STYLES.md", "99 code-made film styles; rotation keeps a style out for 12 reels"),
    ("design-system/guidelines/", "Remotion reels: price-action beat, pipeline order, motion continuity, canvas, text contrast, audio and SFX, error log"),
]
REEL_CMDS = ["/flowviz", "/reel", "/critique", "/new-reel", "/script", "/vo", "/storyboard", "/build", "/audio", "/render", "/audit", "/color", "/rate", "/study", "/consolidate", "/resume"]
CAROUSEL_RX = r"carousel|slide|cover|spacing|desk-editor|one size|poster|faces drawn"
REEL_HOUSE = ("Reply protocol", "Script rules", "Data rules", "Visual rules", "Colour", "When something new goes wrong", "References")
CAROUSEL_HOUSE = ("Colour", "Stories by link", "Schedule", "Bookmarks", "When something new goes wrong", "References")


def main():
    definitions = {}
    for p in sorted((ROOT / ".claude/agents").glob("*.md")):
        metadata = front(p)
        definitions[metadata["name"]] = metadata
    names = {"opus": "Claude Opus", "gpt-6.2-sol": "GPT-6.2 Sol", "gpt-6.2-astra": "GPT-6.2 Astra",
             "deepseek-flash": "DeepSeek Flash"}
    routes = role_matrix(definitions)
    ag = {"coordinator": names[routing()["coordinator"]]}
    for role, route in routes.items():
        ag[role] = names.get(route["model"], route["model"])
        fallback = route.get("rate_limit_fallback")
        if fallback:
            ag[role] += f" → {names.get(fallback, fallback)} on quota limit"
    cmds = {}
    for p in sorted((ROOT / ".claude/commands").glob("*.md")):
        cmds["/" + p.stem] = first(front(p).get("description", ""), 220)
    house = agents_md_sections()
    studio = next((items for title, items in house if title.startswith("Studio rules")), [])
    cg, pg, pb = gates(ROOT / "engine/carousel.py"), gates(ROOT / "engine/poster.py"), playbook()

    def steps(rows, overrides=None):
        return ["| step | agent | model | does |", "|---|---|---|---|"] + [f"| {i} | **{n}** | {(overrides or {}).get(n, ag[n])} | {d} |" for i, (n, d) in enumerate(rows, 1)]

    def files(rows):
        return ["| file | rules |", "|---|---|"] + [f"| `{f}` | {d} |" for f, d in rows]

    def commands(names):
        return ["| command | what it does |", "|---|---|"] + [f"| `{n}` | {cmds[n]} |" for n in names if n in cmds]

    def rules(keys, extra):
        out = []
        for title, items in house:
            if any(title.startswith(k) for k in keys):
                out += ["", f"#### {title}"] + [f"- {x}" for x in items]
        return out + (["", "#### Studio rules"] + [f"- {x}" for x in extra] if extra else [])

    def table(rows):
        return ["| gate | wants |", "|---|---|"] + [f"| {n} | {w} |" for n, w in rows]

    touchpoints = [
        ("Today · Sankey chart", "coordinator, desk-editor",
         "One queued topic per scheduled 11 am IST chart. Verify figures against two sources. Fixed A/B/C colours and code rendering. No image credits."),
        ("Pre/post-market · midday/evening · Suggest subjects", "coordinator, storyteller, desk-editor",
         "Schedules and buttons queue jobs. Agents research, shortlist and review stories; a selected build enters the carousel pipeline."),
        ("News · Send & build now (carousel) · Daily News", "coordinator, storyteller, desk-editor, poster-artist, freshness, spacer",
         "Builds the requested carousel. The carousel cover handoff and all later slides follow the assignments below."),
        ("Studio · Choose cover · automatic cover pick · carousel Fix/Edit", "coordinator, freshness, spacer, desk-editor",
         "Uses the saved cover and palette. The planner delegates composition and revisions to Flash using approved artwork; review roles run as needed."),
        ("Studio · Retry or answer a blocked job", "coordinator",
         "Resumes the affected pipeline and reuses completed work. The pending step keeps its assigned model."),
        ("Studio · Standalone poster", "poster-artist, colorist",
         "Develops the poster and approves its palette using the standalone poster stages."),
        ("Studio · Reel build", "coordinator, storyteller, colorist, hook-director, explainer-director, setpiece-director, director, broll-artist, builder, critic, pacer, transitioner",
         "Develops and reviews the reel; the DeepSeek builder runs the reel-specific engine tools."),
        ("Studio · Reel voice pass", "director",
         "Re-anchors visuals to measured speech. ElevenLabs generates voice in the voice step when run."),
        ("Top 5 now", "coordinator",
         "Sol writes the market brief from gathered sources."),
        ("Top 5 · Make carousel", "coordinator, poster-artist",
         "Turns the completed brief into a carousel using the same cover handoff and Sol slide production."),
        ("Studio Chat · Send or Retry", "coordinator",
         "Sol answers or queues a studio task. Escalation increases reasoning effort on Sol."),
        ("Learning Center · send link, upload, change who learns", "studier and routed specialists",
         "The scheduled Study batch analyses references and routes lessons to the named specialists. Their model routes are listed below."),
        ("Studio · Rate · Consolidate", "learner",
         "Records feedback and updates the studio's evidence and taste memory."),
        ("GitHub · Post-market provider trial", "trial draft and trial renderer",
         "DeepSeek drafts the brief when a fresh draft is requested. Sol builds the trial carousel."),
    ]
    L = ["# The Rupee Magazine — the studio rulebook",
         f"_Generated from the repo by engine/whitepaper.py · {datetime.now(timezone.utc):%Y-%m-%d %H:%M} UTC · never edited by hand._", "",
         "## AI touchpoints and model routing",
         "This matrix describes the deployed RM Inbox and GitHub Studio workflow. Agent names are role IDs. Model names come from `studio/model-routing.json`.", "",
         "| Touchpoint | Agent or service | Model route | Work |", "|---|---|---|---|"]
    for trigger, roles, work in touchpoints:
        members = roles.split(", ")
        models = ", ".join(dict.fromkeys(ag[role] for role in members if role in ag))
        if routing()["primary"].get("mode") == "planner" and trigger.startswith(
            ("Today · Sankey", "Pre/post-market", "News · Send", "Studio · Choose", "Studio · Retry", "Top 5 · Make")
        ):
            models = "Sonnet planner → DeepSeek Flash workers · Sol backup"
            if not trigger.startswith("Today · Sankey"):
                models += " · Opus for art direction"
        if trigger == "Studio · Reel voice pass":
            models += " for direction; ElevenLabs for speech"
        if trigger.startswith("GitHub"):
            models = "DeepSeek Flash for drafting; GPT-6.2 Sol for rendering"
        if trigger.startswith("Learning"):
            models = "GPT-6.2 Sol for studier; routed specialists use the roster below"
        L.append(f"| {trigger} | {roles} | {models or roles} | {work} |")
    workflow = (ROOT / "studio/PLAYBOOK.md").read_text().split("## Firm — V2 studio workflow", 1)[-1].split("\n## ", 1)[0]
    L += ["", "### V2 production", "Sonnet plans, Flash handles bounded tasks, and Opus directs artwork. Sol is the alternate planner. The role roster below also covers fallback routes.",
          "Flash allows 4M tokens for pre/post and 3M for stock/explained per run, including cached input. The shared Flash spend threshold is $0.40. Image and other provider costs are separate.",
          "", workflow.strip()]
    L += ["", "Saving drafts and bookmarks, choosing cover-art references, browsing, and refreshing analytics use regular app operations. Rendering and automated audits use the engine.", "",
          "### Specialist roster and fallback assignments", "| Agent | Model route | Main responsibility |", "|---|---|---|",
          f"| coordinator | {ag['coordinator']} | Runs the studio queue, builds carousel interiors and routes each stage. |"]
    for name, role in definitions.items():
        L.append(f"| {name} | {ag[name]} | {first(role['description'], 160).replace(chr(124), '/')} |")
    L += ["", "## Carousels",
          "The cover is slide 1. Daily News uses slides 2–8 for submitted stories, one per slide with its own visual. Standalone posters use the steps in `/poster`.", "",
          "### Principles"] + [f"- {x}" for x in PRINCIPLES]
    main_routes = {name: "DeepSeek Flash" for name, _ in CAROUSEL_STEPS if name not in ("learner", "poster-artist")}
    main_routes["coordinator"] = "Sonnet planner · Sol backup"
    L += ["", "### Agents, in pipeline order"] + steps(CAROUSEL_STEPS, main_routes if routing()["primary"].get("mode") == "planner" else {})
    L += ["", "### Rulebooks"] + files(CAROUSEL_RULEBOOKS)
    L += ["", "### Commands"] + commands(CAROUSEL_CMDS)
    L += ["", "### House rules"] + rules(CAROUSEL_HOUSE, [x for x in studio if re.search(CAROUSEL_RX, x, re.I)])
    L += ["", f"### Audit gates — carousel ({len(cg)})", "Every carousel render runs these; one ✗ = not ready."] + table(cg)
    L += ["", f"### Audit gates — poster and cover ({len(pg)})"] + table(pg)
    L += ["", f"### Taste & quality (PLAYBOOK, {len(pb)})", "Learned from the editor's ratings; they apply to every post. Shortened here — the full text is in RM Inbox → More → Playbook."] + [f"- {x}" for x in pb]
    L += ["", "## Reels",
          "Two lines: the **studio** reel (HTML + Playwright engine, `/reel` → preview on estimated timings → `/reel <slug> voice`) and the "
          "**Remotion** reel (9:16, script → VO → storyboard → build → SFX → mix → render → audit). Ready = audit PASS + critic + pacer + transitioner PASS.",
          "", "### Principles"] + [f"- {x}" for x in PRINCIPLES]
    L += ["", "### Agents, in pipeline order"] + steps(REEL_STEPS)
    L += ["", "### Rulebooks"] + files(REEL_RULEBOOKS)
    L += ["", "### Commands"] + commands(REEL_CMDS)
    L += ["", "### House rules"] + rules(REEL_HOUSE, [x for x in studio if not re.search(r"carousel|slide|desk-editor|one size", x, re.I)])
    L += ["", f"### Taste & quality (PLAYBOOK, {len(pb)})", "The same PLAYBOOK as carousels."] + [f"- {x}" for x in pb]
    L += [""]
    text = "\n".join(L)
    old = OUT.read_text() if OUT.exists() else ""
    if re.sub(r"_Generated.*?_", "", old) != re.sub(r"_Generated.*?_", "", text):
        OUT.write_text(text)
        print(f"✓ {OUT.relative_to(ROOT)} · {len(ag)} agents · {len(cmds)} commands · {len(cg)}+{len(pg)} gates · {len(pb)} playbook rules")
    else:
        print("· whitepaper unchanged")


if __name__ == "__main__":
    main()
