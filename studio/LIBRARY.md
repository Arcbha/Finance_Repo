# The walking library — what to send the studio

> **The library expands the horizon; it never limits creativity** (editor, 2026-11-10). Every reference is a direction
> to grow in, not a template to copy. The studio learns the grammar (timing, scale, light, rhythm, the reason it works),
> then makes something the references never showed, in the right direction: the editor's taste, the story, the house rules.

How to send: share the Instagram post to **RM Inbox** (or paste links in the References tab), write one line in
"what I like", and pick **Who learns from this?**. Send 5–10 at a time (Instagram rate-limits big batches; if downloads
fail, see studio/INBOX-COOKIES.md). Then run `/study` here. Already-sent references can be re-routed from
RM Inbox → Your references → "Who learns".

**How the library is shown (editor, 2026-11-18):** RM Inbox → Library lists every reference **newest first** (by the date it
was added: `added` in references/index.json, which ingest stamps; a card without one sorts as oldest), each card dated. Filter
by type (All / Reels / Carousels / Images), "Not studied", and by tag (multi-select chips with counts, most used first;
several tags = all of them). Newest/Oldest toggles the order. Ingest must always write `added` (ISO date) on a new card.

## The batch of 25–30 (what the library is missing now)

| Who learns | Send | Why now | Library has |
| --- | --- | --- | --- |
| Visual hook | 6 | the hook league, from many worlds — the only hook teacher is one reel | 2 |
| Motion design | 5 | new move families to invent from (studio/hook-motifs.json) | 0 |
| Second frames | 4 | nothing teaches what comes after a hook | 0 |
| Transitions & easing | 3 | more curves for the easing library; hand-offs between scenes | 2 |
| Pacing | 3 | hit rhythm that is not a metronome (AMD failed exactly this) | 2 |
| Colour & grading | 3 | palettes beyond dark-with-one-neon | 2 |
| Script & story | 3 | spoken hooks that name the stake | 0 |
| Carousel / general | 1–3 | optional | 1 |

**Spread rule:** no more than 2 from one creator; at least a third from outside finance (ads, launch films, music
videos, title sequences, sports, fashion, tech product reels). One reference = one lesson; say which in the note.

## 1 · Visual hook (6) — the first 3 seconds
**Lesson the studio needs:** how a frame stops a muted thumb in under 1 s without a talking head, using type and
objects; how a build reaches one peak; how a hook names its subject immediately.
**Search Instagram for:** `kinetic typography` · `motion design reel` · `typography animation` · `title sequence` ·
`3D typography` · `product launch film` · `brand film opening` · `motion graphics studio` · `#motiondesign` ·
`#kinetictype` · `#c4d` · `#aftereffects` · `#typemotion` · `#motiongraphics` · `#3dtype` · `#titledesign`.
**Pick ones that:** put a word or number on screen in the first second; feel like an event (impact, burst, reveal);
look nothing like the hooks we have (no comet, no splat, no glass shatter — see studio/HOOKS.md §6 table).
**Note words:** "hook: the first second is … / the peak lands on … / the type IS the image because …".

## 2 · Motion design (5) — techniques to invent new hooks from
**Lesson:** new material worlds and techniques — every one becomes a move family the director can build in its own way.
**Search for (one per reference, from different worlds):** `paper cut animation` · `liquid simulation typography` ·
`stop motion typography` · `cloth simulation` · `datamosh` / `pixel sorting` · `mechanical animation` · `x-ray
effect` · `light painting` · `neon sign animation` · `mask transition` · `particle typography` · `morphing
letters` · `tilt shift` · `hand drawn animation` · `macro to orbit zoom` · `shadow animation`.
**Note words:** "motion: technique = … · material = … · what makes it feel expensive = …".

## 3 · Second frames (4) — what comes right after a hook
**Lesson:** how energy carries from the opening into the story (the 3–9 s): the first context beat still kinetic,
assets snapping in, a scene that continues the hook's material or breaks it on purpose, never a cold restart.
**Search for:** explainer reels and ads whose 3rd–9th second you like: `explainer animation` · `brand story
animation` · `news explainer motion graphics` · `data story animation` · `product feature reel`.
**Note words:** "second frames: at 0:03 it turns into … / the hook's object becomes … / new thing every … s".

## 4 · Transitions & easing (3)
**Lesson:** scene-to-scene hand-offs (match cuts, object wipes, whip, morph, mask through type), and curves that
leave fast and land soft — the transitioner fits their curves into studio/easing-library.json.
**Search for:** `seamless transitions` · `match cut` · `transition reel motion design` · `smooth easing animation` ·
`#transitions` · `#matchcut`.
**Note words:** "transitions: the hand-off at 0:0x · easing feels … · duration …".

## 5 · Pacing (3)
**Lesson:** rhythm with variety — bursts, breaths, accelerating builds; hits that land on words; never even gaps.
**Search for:** `fast paced edit` · `music video edit` · `sports promo edit` · `ad edit rhythm` · `beat sync edit`.
**Note words:** "pacing: the build accelerates at … / the breath after the number / hits land on the words".

## 6 · Colour & grading (3)
**Lesson:** palettes the studio has not used — light grounds, paper, fog, warm darks, duotones, split-tones — and how
one colour owns a frame. The colorist extends these directions; it never copies a palette.
**Search for:** `color grading` · `cinematic color palette` · `duotone design` · `editorial color` · `film look` ·
`#colorgrading` · `#colorpalette` · `#duotone`.
**Note words:** "colour: ground … · one accent … · shadows warm / highlights cool …".

## 7 · Script & story (3)
**Lesson:** spoken hooks that name the subject and the viewer's stake in one listen; a turn; a payoff line.
**Search for:** finance and business explainers you'd save — `stock market explained` · `business explained` ·
`finance reels India` · `money explained` — and great ad voiceovers.
**Note words:** "script: the first line works because … / the turn at … / the last line …".

## 8 · Posters (any number) — the poster-artist's taste
- Poster art, magazine covers, gig posters, hero sections, album art: anything where ONE image + big type stops the thumb.
- Send with "Who learns from this?" = poster (learn_for `poster`) and a note on what you like (the light, the type, the texture).
- Want one copied closely for a post? Say "replicate" in the brief: the poster-artist matches it with our subject, words and brand.

## What to avoid sending
- Talking-head reels with no visuals (nothing to learn for motion); low-resolution reposts; trend templates.
- Five references that all look alike — the studio would learn one look instead of a direction.

## What happens to each reference
RM Inbox → GitHub Action downloads it → `engine/ingest.py` measures it (cuts, rhythm, motion, colour) → `/study`:
the studier writes the technique card, then the chosen agent learns it (pacer → PACING.md, transitioner →
TRANSITIONS.md + easing library, colorist → COLOR.md, hook / motion / second frames → HOOKS.md §6–7 and
hook-motifs.json, storyteller → script-lab.md). Every lesson is written as a direction with evidence, never as a copy
of the reference.
