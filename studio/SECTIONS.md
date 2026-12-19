# Sections — every reel is built in three designed sections, each owned and learned by its own director

Editor, 2026-11-11: "I want you to make sections … as different director has to learn about different sections. 1st section is
visual hook signature one, second is explainer section, third would be something like what we were making earlier at spacex
level, such unique animation specific to industry." And (T47): "after 3 second it needs be of different visual but related
language … surprise in visual language but not random."

The library expands the horizon; it never limits creativity. Each section has a job, a time window, an owner, a library the
owner learns from and adds to, gates, and a ledger so its choices don't repeat.

| | S1 · HOOK | S2 · EXPLAINER | S3 · INDUSTRY SET PIECE |
|---|---|---|---|
| job | stop the thumb; who + the stake + the figure, readable muted | the facts in a second, related language: the price, the result, the news, charts welcome | the business MECHANISM only this industry has, built as a bespoke animation where the data becomes the industry's own object or process |
| window | 0 → the turn (target 3 s, 2.5–4.5 s, on a word) | the turn → ~10–12 s | ~10–12 s → ~18–22 s (one or two script lines) |
| language | `opener.design_language` | `explainer.design_language` — different on ≥ 2 axes, related by ≥ 1 visible thread (T47) | the set piece's own world — a pattern interrupt from S2 (scale, viewpoint or medium change), still in the reel's family (palette thread) |
| owner | **hook-director** | **explainer-director** | **setpiece-director** |
| library | `studio/HOOKS.md` §0, §6 · `studio/hook-registry.json` · `studio/hook-motifs.json` | `studio/EXPLAINER.md` · `studio/HOOKS.md` §6½, §7 · `studio/design-languages.json` | `studio/SETPIECES.md` |
| declares | `opener {design_language, company, texts, moves}` | `explainer {design_language, shot, threads, differs, motivation, turn_device}` | `setpiece {shot, industry, device, data, why_only_this_industry, entry, exit}` |
| gates | `hook_check` · `hook_novelty --stills` / after render | `turn_check --plan` / after render | `setpiece_check --plan` / after render |
| ledger | `director` (hook slots) | `explainer-director` | `setpiece-director` |

## Order of work
storyteller (marks S1 / S2 / S3 rows and estimated end times in notes.md) → colorist (hook palette + `explainer` block; S3 inherits
the reel's tokens, may add a `setpiece` block) → **hook-director** → **explainer-director** → **setpiece-director** (each edits
only its own shots and its own shot-list block; sequential, because they share shotlist.json) → builder renders to the S3 end →
judges (critic, pacer, transitioner, colorist) on the three sections → the editor. Sections after S3 stay compiling stand-ins
until the editor signs S1–S3 off. The general **director** keeps assets, sections 4+, and the voice re-anchor.

## Hand-offs between sections
- S1 → S2: THE TURN (T47) — the explainer-director owns the transition and may ask the hook-director (via notes.md) for an exit pose.
- S2 → S3: a scale, viewpoint or medium jump that the script's line motivates ("here's how they make money" → the machine opens).
  The setpiece-director owns it. The thread (palette, the story's object) carries on; the S2 layout does not.
- S3 → S4: the set piece hands its object to the next beat or closes on its readout.

## What "SpaceX level" means (S3)
studio/reels/spacex-earnings: the price drawn as a rocket's flight path with an altitude readout counting in dollars and an
APOGEE pin; a launch-control GO / NO-GO board for the quarter; a Starlink satellite train carrying the subscriber figure. The
data is not put ON a picture of the industry — the data IS the industry's object behaving the way that object behaves. Earlier
set pieces in the same league: Seismograph (credit spreads as a drum seismograph), HormuzStrait (an AIS convoy and a closing
neck), WrongWayRider (a delivery rider against the market's traffic), Orchard (holdings as roots and fruit), MeetingHall (a dolly
through backlit meeting panels). Library and verdicts: `studio/SETPIECES.md`.

## Learning
On every editor verdict the learner writes the row into the owning library (HOOKS.md §6 · EXPLAINER.md · SETPIECES.md),
accepted or rejected with the editor's words, and `python3 engine/ledger.py record <slug>` adds each section's choices to its
director's trail. A section director reads only its own library + PLAYBOOK + at most 2 reference cards.
