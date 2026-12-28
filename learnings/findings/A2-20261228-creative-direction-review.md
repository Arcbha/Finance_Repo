---
id: A2-20261228-creative-direction-review
title: CREATIVE-DIRECTION-REVIEW
area: engine/creative_director.py
severity: P1
category: editorial
main_commit: 5fe6a8fddf63f791ea67811c56aa89a95687b6ff
status: open
created: 2026-12-28T07:29:50+00:00
updated: 2026-12-28T07:58:41+00:00
revision: 2
---
## Problem
The last 30 carousels look alike, and their inner slides are mostly generic market scenes. Research and design only: nothing in the engine changed, nothing was bought. This is the shared creative direction review for Codex, second milestone, 28 December 2026. For review, not for implementation. Archit answered the nine questions; no build is approved.

Affected posts: the 30 newest carousels up to 27 December (numbered in cover-and-slide-labels.csv, 1 is the newest). Modules: engine/creative_director.py, engine/slide_build.py, engine/slide_fields.py, engine/compose.py, engine/grammar.py, engine/palette_seeds.py, engine/sameness.py, engine/library.py.

## Evidence
Inputs: actual rendered slides, all 240 looked at and labelled by eye by one reader. Tokens and spending from studio/post-tokens.json.
- Covers: cloth is the hero of 12 of 30; hands 5; small figures 12; the subject can't be told without the headline on 15. Ground colours run in rows: five pink (16 to 20), four teal (27 to 30), three coral (3 to 5).
- Inside: 33 slides show screens or trading floors, in 20 of 30 posts. Slide 3 repeats the cover art in 30 of 30. Without those repeats, 97 of 150 pictures show a screen, a building, a desk or unnamed people. 39 of 150 could belong only to that story (a judgement).
- Accuracy: the image model drew an invented RBI building (evening-2026-12-27-v2 slide 2), an invented Bombay Stock Exchange (midday-2026-12-26-v5 slide 2) and plain white SpiceJet aircraft (evening-2026-12-27-v7 slides 2, 4, 7). They run as if real.
- Baseline, lifetime of the same 30 posts, middle value and mean: 132,974 and 158,229 tokens; 13.5 and 16.4 model calls; 4 and 5.7 attempts; 0 shell commands; $0.206 and $0.216. Creative call middle value 22,306 tokens. Review 60,092. 21 of 30 finished.

Second round (actual saved facts and pictures, offline):
- RBI, evening-2026-12-27-v2: the parts did not add up because fact F05, the IMF position (+0.129 to 4.726 billion dollars), was in the article but marked dropped. With it -2.089 + 0.920 - 0.133 + 0.129 = -1.173.
- The creative call receives all saved pictures on one taste sheet, 1,884 by 9,406 pixels for 126 pictures, without notes.
- All 126 saved pictures are now catalogued once by eye (artwork-library-tags.csv holds the ID, kind and story types only; the full notes stay private). Trial shortlist on headlines alone, last 30 posts: 73 different pictures offered, none more than 7 times; 7 of 30 headlines matched no story type. It found the reference already chosen in 3 of 5 stories, and the tags were written after choosing, so that is flattering.

## Reproduction
Open the slides of the posts in cover-and-slide-labels.csv beside its labels (S screens, B buildings, I industry, P product, D desk, H people, L leader, C cover repeat). Read RULES and worked_motions() in creative_director.py, the SYSTEM text and briefs() in slide_build.py, COMPOSITION in compose.py and picture_problem in grammar.py.

## Root cause
1. The motion advice names cloth, ribbons and two hands tilting, and feeds back motions that passed. All 30 covers sway, swell, tilt or pour.
2. Two saved pictures (bookmark IDs 20261128-191440-shots-42 and -43) each guided 9 covers. 74 of 126 were never used.
3. DeepSeek orders the inner pictures before Opus runs. Opus then writes a direction for each slide in cover-strategy.md and no code reads it.
4. Rules require a picture on every slide, ban type-only slides, and want a market picture on market slides.
5. 18 layout names collapse into a few; 8 of them are "picture on top".
6. Only 47 of 251 saved palettes were offered over 30 posts. Memory is five posts, and builds of the same day can't see each other.

## Recommendation
Principle: show the thing that changed, not a mood about it. For each story name the subject, one verb, and how the subject itself performs it. Seven visual languages: object as evidence, drawn by the data, document or archive, type as the picture, map or diagram, real credited photograph, illustration. One lead and one support per post. Preferences, never new gates.

Directions, preferred first:
- Stylam: one board cut in five strips, grain unbroken; a sample catalogue; five layers from the edge.
- US-China: the real NYSE with its Christmas lights; two containers meeting; the Shanghai to Los Angeles lane.
- Patanjali: colour stopping at 311.40 rupees under a 400 cap line, to scale; an order slip marked on hold; a portrait seen through two pause bars (not advised, his role is not in the facts).
- RBI: 600 boxes with one fallen out (1.17 of 700.87 billion dollars); the 1835 double mohur behind RBI's emblem; figures sized by value. The published tiger cover may still be the best cover.
- SpiceJet: a departures board; the real red tail; a spice box with one empty bowl (an edited photo, tone risk).

Eight-slide storyboards exist for Stylam, RBI and SpiceJet. Their words, scale and layout are in sample_pages.py, their colours in sample-palettes.json.

Second round, Archit's answers: metaphors allowed when they carry the story; no fixed illustration share; up to three type-only slides; black allowed; no slide 3 repeat; leaders' faces only when relevant; still covers; saved artwork as inspiration unless rights permit; no misleading photorealistic picture of a real place or aircraft, clearly illustrated ones allowed.
- The existing two cover options become one story-led and one artwork-led. Same call, same count.
- Made offline for the five stories: ten covers in five languages (craft bench, torn-paper collage, packaging, stamp and Indian painting, one colour in a grey photograph) and three full carousels (Stylam, US-China, RBI). Preferred: Stylam boards, a 1790 Chinese export plate with an American eagle, a sealed tin marked on hold, the published tiger with one coin slipped out, SpiceJet's real red tail.
- First small step proposed, not approved: (1) the catalogue as data; (2) Python replaces the 126-picture taste sheet with six readable pictures and their notes, matched on confirmed facts, at most two of a kind, one place kept for an unused picture; (3) an advisory check that parts add up to a total, which also asks why a part was dropped. All off by default.

Engineering, with no added AI call, shell command, bought picture or review:
- Opus's existing creative call returns short fields per slide (language, subject, treatment, and none, data, type, archive, real or generated) in place of the unread strategy text. Python reads them at the picture-buying step, so the stage order, saved words, caching and targeted repairs stay valid.
- Python: one sheet of the last 12 covers, a count of recent references and motifs, rotating palette offers, templates for type and data slides, a list of real photos for named places, and a look in the free archives first.
- Keep: facts, contrast, header band, no invented lettering, colour stage, budgets, retries, payment safeguards, 110,000 token target.
- Change: picture on every slide, market picture on market slides, slide 3 repeat, near-black ban, bought clip. Remove: ban on type-only slides, cloth and hands examples, labels that don't match the pixels.
- Add: never generate a real named building, aircraft or person as if photographed.
- Six switches, off by default, each reversible alone.

Questions for Codex: does anything besides the creative call and the Artwork 60/40 gate depend on the full taste sheet? Is it right to match on confirmed facts, which exist before the creative call? Should a dropped fact that completes a total be restored, or only reported?

Waiting for Archit: which covers to take forward, and approval to plan the first small step. Codex feedback received through Archit is answered above; none on PR 680.

## Expected improvement
Estimated, not measured: about $0.05 less per post if half of six inner pictures are no longer bought ($0.018 to $0.020 each); more when a cover is made in code. Tokens level for the creative call, slightly lower for DeepSeek. No token saving is claimed until measured, including for the smaller sheet.

## Risks
New templates may cause more layout repairs at first. Data-led posts can become a habit of their own and are cooler than the illustrated covers. Labels are one reader's judgement. Sample photos need licence and credit confirmed before any published use.

## Tests
None on the engine: no code changed. The samples of both rounds (25 covers, 42 inner slides) were rendered offline and checked by eye. Proposed: replay ten saved stories with all switches off (output must be identical), then one switch at a time on saved answers, then five stories old and new, which is paid (about $1.10) and needs Archit's approval.

## Related
The pictures themselves can't be stored here, because this area takes text files only. The published slides are in the repository.
