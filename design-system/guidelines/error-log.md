# Error log — never repeat these

Running record of real failures observed in production, with the fix. **Read
this before starting any reel work.** Every entry is something that already
went wrong once; repeating it is a regression, not a mistake.

> **Pipeline note (Remotion + scripts):** E-001/E-002/E-009/E-010/E-011 were
> Claude Design export-serializer bugs — structurally gone in Remotion, but the
> audit still guards the equivalents (G6). E-004/E-012 are retired by
> `npm run vo` / `npm run sfx`. E-005/E-008 are now enforced by `timings.json`
> hashes and `npm run audit`. Keep reading them — the *reasoning* still applies.

When a new failure is found, append an entry. Never delete one. Then add a
matching checkbox to `guidelines/audit-before-publish.md` — the log is the
reasoning, the checklist is what actually gets run. A failure recorded only
here will eventually be missed again; that is how E-008 happened.

---

## E-001 · Export: gradient-clipped text renders invisible

**Symptom.** Text present in the DOM and visible in the preview vanished
entirely from the exported render. In one reel the headline number (₹1.4 lakh
crore) exported as blank space.

**Cause.** The element used a gradient fill on text:
`background-clip: text` + `color: transparent` (or
`-webkit-text-fill-color: transparent`). The export renderer does not support
`background-clip: text`, so it painted transparent text over no background —
nothing.

**Rule.** **Never use `background-clip: text` anywhere in a reel.** Hero
numbers and headlines use a solid tier colour (`--text-hero`). If a gradient
treatment is genuinely wanted, achieve it with a duotone image behind an
opaque mask, not with clipped text.

---

## E-002 · Export: `font` shorthand with a CSS variable falls back to 16px Times

**Symptom.** Every text style in an exported frame reset to tiny serif —
16px Times — despite rendering correctly in the browser.

**Cause.** A `font` **shorthand** containing a CSS custom property, e.g.
`font: '900 106px ' + var(--font-display)`. If the variable does not resolve at
export time, the entire shorthand becomes invalid, and an invalid `font`
shorthand resets *family and size together*. One unresolved variable takes down
the whole declaration. Forty such shorthands existed in one file.

**Rule.** **Never use the `font` shorthand.** Always write longhands:
`fontWeight`, `fontSize`, `fontFamily` as separate properties. And in a
`fontFamily` value, always end with a literal stack —
`'Satoshi', 'Inter', system-ui, sans-serif` — so nothing depends on a variable
resolving at export time. Same applies to `background` and `border` shorthands
carrying variables.

---

## E-003 · Pattern token holding `var()` freezes to the `:root` default

**Symptom.** Background structure invisible on light canvases — white grid
lines on a white canvas.

**Cause.** A `--pattern-*` token was written as
`linear-gradient(..., var(--canvas-line), ...)`. A `var()` written **inside** a
custom property resolves against the element that *declares* it, not the
element that uses it. So the pattern froze to the `:root` dark default and
ignored every `[data-canvas]` theme scope.

**Rule.** Pattern tokens are written in `currentColor`; the element painting a
pattern sets `color: var(--canvas-line)`. `ReelCanvas` does this. Applies to
any token that needs to resolve per-element.

---

## E-004 · Claiming voiceover generation is impossible

**Symptom.** Refused to render speech and asked the user to generate the
voiceover themselves — twice in one build, *after* having already generated 13
SFX cues in the same project.

**Cause.** Hallucinated capability limit. Sound-effect generation and speech
generation are both available; having used one is proof the other is reachable.

**Rule.** Search for the speech tool before concluding anything. Generate SFX
yourself, silently, always — never ask the user for a sound effect. If speech
genuinely will not run after an actual search, produce the ElevenLabs link
**unprompted, in that same message**, with script and settings ready to paste.
Never make the user ask twice. See PRODUCTION.md.

---

## E-005 · Frames sitting motionless after a late script edit

**Symptom.** Several frames in a finished reel had nothing animating — dead
air while the voice talked over them.

**Cause.** The script was revised late. Scene text was updated to match; the
animation timings were not re-derived from the new VO durations.

**Rule.** A script change invalidates everything downstream. Re-generate the
VO line, fix the storyboard row's timings and Motion column, re-derive that
frame's animation — same turn. See `guidelines/pipeline-order.md`.

---

## E-006 · Voice sounding like stitched paragraphs

**Symptom.** Narration read as a machine reading a list: every line starting at
the same pitch, landing at the same volume, uniform silences between.

**Cause.** One generation per line, then per-clip normalisation. Per-line
generation prevents the model's intonation arc from forming; per-clip
normalisation flattens what dynamics remain.

**Rule.** Generate the whole script as one continuous take and split it at the
pauses. Normalise the voice bus as a whole. Vary `<break>` lengths. Butt-join
on the breath with 15–30ms crossfades. Continuous ambient bed underneath. See
the continuity section of `guidelines/audio-and-sfx.md`.

---

## E-007 · Ticker tape unreadable

**Symptom.** Ticker text at roughly Lc 12 — effectively invisible.

**Cause.** Text colour picked by eye from a structure/border token rather than
a text tier.

**Rule.** Text colour is always a tier token (`--text-hero` /
`--text-primary` / `--text-secondary` / `--text-tertiary`), never a hex and
never a line/border token. Lc 30 is the absolute floor for any text. See
`guidelines/text-contrast.md`.

---

## E-008 · Burned-in captions never rendered

**Symptom.** A published reel shipped with no burned-in captions at all. Not a
render bug — `tokens/captions.css` was linked and correct, but the reel's scene
file contained **zero caption code**. The layer was never authored.

**Cause — structural, not forgetfulness.** Captions existed in the design
system only as *tokens plus prose*: a token file, two `.md` files, and nothing
in `components/`. Everything else mandatory on a reel is a **component you
mount** — `ReelCanvas` is visibly wrong when absent, `SafeZoneGuide` is an
overlay you toggle. A rule that lives purely in prose is one you can satisfy by
remembering, which means one you can miss by not remembering.

Two aggravating factors:

- PRODUCTION.md put captions at **Phase 3, step 2 of 4** — a checklist item
  late in the run. Audio arrived mid-iteration, visuals kept being revised, and
  the wrap sequence collapsed into "render the master". Steps 1, 3 and 4 ran;
  step 2 dropped.
- The final design/audio/animation check audited motion continuity and cue
  alignment — the things that had a table to fill in. Captions had no table.

**Rules.**

1. **Mount `CaptionTrack` on every reel, in Phase 1.** It is a component now,
   not a guideline. Wire it with `missing` before cues exist: it renders a loud
   `NO CAPTION TRACK` marker, so an uncaptioned frame is as obviously broken as
   an unduotoned photo. Never add the caption layer at the end.
2. **Captions live in the cue table in `notes.md`**, next to the SFX cue table.
   Filling in notes surfaces the gap before render.
3. **V2 audio and V2 captions are one item, not two.** They come from the same
   approved script and the same `<break>` timings. Splitting them into separate
   phases invited exactly this drop — a four-item checklist where item 2 is the
   only silent failure.

**Check before delivering:** does the reel root have a `CaptionTrack` with a
non-empty cue list, and does the cue count match the clause count in
`script.md`? If not, the reel is not finished.

---

## E-009 · Ticker moved in preview, was missing or frozen in the download

**Symptom.** The ticker tape scrolled correctly in the browser preview and was
absent — or present but motionless — in the downloaded render. Separately, the
tape's travel direction was wrong: items drifted left-to-right instead of the
right-to-left every financial tape reads in.

**Cause, two independent faults.**

1. **Direction** came from `animation-direction: reverse` on a single
   `@keyframes rm-ticker`. Reversed animations are unreliable across
   renderers, and the default case read backwards.
2. **Speed** was computed as a *duration* from item count
   (`items.length * speed / 3`), so an 8-symbol tape ran a 112-second loop —
   perceptually frozen. Adding symbols made the tape slower, which is
   backwards.
3. **Export** dropped the motion entirely: a DOM serializer captures computed
   style at one instant and does **not** run CSS animations, so any
   `animation:`-driven element exports at its phase-0 position or, if the
   transform never resolved, appears missing.

**Rules.**

1. Travel is **right-to-left** by default, via an explicit `rm-ticker-ltr`
   keyframe. Never `animation-direction: reverse`.
2. Speed is **px/sec** (`pxPerSec`), never a duration. 45 slow · 60 default ·
   90 urgent · never above 110. The visible pace must not change with item
   count.
3. **Any animated element that must appear in an export needs a static,
   prop-driven phase.** `TickerTape` takes `offset` (0–1) which sets a literal
   `transform` instead of an animation. Drive it from the render clock for
   stills and per-frame capture. This applies to every ambient animation, not
   just the ticker: if motion lives only in a `@keyframes`, it does not exist
   in the download.

---

## E-010 · Download did not match the browser preview (background colour, motion)

**Symptom.** Two divergences between preview and downloaded render in the same
reel: the background exported near-black instead of navy, and animated elements
were missing. Both were invisible in the browser.

**Cause.** The export path is a **DOM serializer**, not a screenshot. It
resolves computed style once, and it drops things the browser resolves lazily
or dynamically:

- **CSS variables inside shorthands.** `background: var(--canvas-base)` is a
  shorthand carrying a variable. The serializer dropped it, leaving no
  background, so the export fell through to the page body's near-black. Same
  fault on the vignette layer. Already the cause of E-002 (`font` shorthand)
  and E-004 (`border` shorthand) — the shorthand-plus-variable pattern is the
  single most repeated export bug in this project.
- **CSS animations.** Never executed. See E-009.

**Rule — the download must be pixel-identical to the browser preview.**

1. **No shorthand may carry a CSS variable.** Longhands only:
   `backgroundColor` + `backgroundImage`, not `background`;
   `borderWidth`/`borderStyle`/`borderColor`, not `border`; font longhands,
   never `font`. This holds even where the browser resolves it fine.
2. **Pass literals for anything structural.** Canvas base colours, vignettes
   and plates are passed as longhand literals through the component's `style`
   prop, so they spread *after* the component's own defaults and win.
3. **No conditional CSS anywhere in a reel.** No `@media` (including
   `prefers-color-scheme`, `prefers-reduced-motion`, print, width or
   orientation queries), no `@supports`, no `:hover`/`:focus` styling that
   affects layout or colour, no `@container`. A reel is one fixed 1080×1920
   canvas; anything that can resolve differently in another environment is a
   divergence waiting to happen.
4. **No viewport units, `vh/vw/vmin/dvh`, or percentage heights that depend on
   an ancestor the export may size differently.** Absolute px throughout.
5. **Every fallthrough must land on the intended colour.** Set the reel's base
   colour on the stage *and* the body, so a dropped background can never reveal
   a different colour. Never rely on a single layer being present.
6. **Verify by comparing, not by trusting.** Export and open the download side
   by side with the preview before delivering. Check the background colour,
   every animated element's presence, and the hero number frame. Gate G6.

---

## E-011 · Captions exported as an unstyled line at the top of the frame

**Symptom.** Captions rendered correctly in the browser preview — centred,
470px baseline, Inter 800/58px, red accent. In the download they appeared as a
small plain text line at the **top** of the frame, at browser-default size.
The export-parity rules (E-010) were already written and were not enough.

**Cause.** `CaptionTrack` was the one piece of mandated reel markup built on
**CSS classes** instead of inline styles. It rendered
`<div class="caption-layer"><p class="caption">`, and every aspect of its
appearance — absolute positioning, the 470px baseline, 58px Inter 800,
centring, max-width, text-shadow, accent colour — lived in
`tokens/captions.css` rules plus `var(--caption-accent)`.

The export re-renders the DOM and carries **neither external stylesheet rules
nor unresolved custom properties**. So both elements arrived stripped: an
unstyled `<p>` in normal document flow, which lands at the top of the frame at
default size. Preview looked right only because the stylesheet was loaded
there.

The export-parity rule was not broken by the reel. Everything hand-written in
the reel was already inline, which is exactly why the headlines, tickers and
price line all exported fine. It was broken by the **design system's own
component** — the single class-based thing the reel was required to mount.

**Rules.**

1. **Any component the reel is required to mount must be self-contained:
   inline literal styles only.** No classes, no `var()`, no token indirection
   in `CaptionTrack`, `ReelCanvas`, `TickerTape`, `DuotoneImage` — anything
   that ships inside a render. Token files remain the **spec of record**; the
   component mirrors those values as literals. The duplication is deliberate:
   a token that must resolve at export time is a divergence waiting to happen.
2. **Per-reel colour arrives as a prop, not a custom property.**
   `accentColor="#ff3b3b"`, never `--caption-accent` set on an ancestor. An
   inherited custom property is exactly what the export drops.
3. **Keep the caption concept simple.** One cue list, one absolutely-positioned
   line, every value a literal. Layers of tokens and classes are what made this
   fail; a caption is not complicated enough to justify indirection.
4. **When export and preview diverge, suspect the design system's own
   components first** — not the reel. Hand-written reel markup is inline by
   convention and rarely at fault.
5. **Audit the export by looking at the export.** A caption at the top of the
   frame is visible in one glance at the downloaded file. G6b exists for this;
   it was not run.

**Related deviation worth carrying forward:** re-render also exposed a stacking
collision where two labels in one frame overlapped. Groups of labels are laid
out as a flex column with a `gap`, never as inline siblings relying on source
whitespace — whitespace text nodes do not survive a re-render.

---

## E-012 · VO flow link withheld until the user asked for it

**Symptom.** The user said "render audio". No download link came back. They had
to prompt again, and only then got:

> "The VO lives on the ElevenLabs flow — that's the only download point, since
> the sandbox can't pull the rendered mp3 into the project:
> https://elevenlabs.io/app/flows/Mftt0A7niGRs0rMlLm1L"

That message is the correct answer. It arrived one prompt late. This has
happened more than once.

**Cause.** Two faults, one of them written into PRODUCTION.md itself.

1. **The instruction was self-contradictory.** Phase 2 said to hand back
   "individual download links for each `.mp3` … **not** a link to the
   ElevenLabs app; the actual generated files". That is impossible — the
   sandbox cannot pull a rendered mp3 back into the project. So the documented
   deliverable could not be produced, and the fallback (the flow link) was
   explicitly forbidden by the same paragraph. Faced with a rule it could not
   satisfy, the agent said nothing and waited.
2. **The link was framed as a fallback**, conditional on generation failing
   ("if the speech tool is not reachable … produce the link"). So the agent
   spent the turn trying to generate, and the link never became due.

**Rules.**

1. **The flow links are the FIRST thing in the reply**, the moment the user
   asks for audio in any wording — "render audio", "generate audio", "do the
   VO", "make the SFX". Before commentary, before generating, before checking
   whether any tool works.
2. **Canonical links, both every time:**
   VO — `https://elevenlabs.io/app/flows/Mftt0A7niGRs0rMlLm1L`
   SFX — `https://elevenlabs.io/app/sound-effects`
3. **Never promise in-project mp3 download links.** The sandbox cannot fetch
   rendered audio. The flow page is the only download point that exists; say so
   in one clause and move on.
4. **The link is unconditional, not a fallback.** It does not depend on whether
   generation succeeded, whether a tool was found, or whether the user asked
   twice. Generation and the link are independent deliverables.
5. **SFX gets the same treatment.** Generate what you can, and still hand the
   sound-effects link in the same message.

**Check:** did the user have to ask twice for a link? If yes, the rule was
broken regardless of what else went right that turn.

---

## E-013 · Motion that isn't a function of the frame (Remotion)

**Symptom (anticipated from the Claude Design → Remotion move).** An element
animates in the Studio but renders frozen, jumps, or differs between renders —
typically a CSS `animation`/`transition` copied from an old scene, or a
`Math.random()` grain/jitter.

**Cause.** Remotion renders frames independently and in parallel. Wall-clock
CSS animation and unseeded randomness have no relationship to the frame
being captured.

**Rule.** Every visual value comes from `useCurrentFrame()` via the helpers in
`src/ds/motion.ts`; randomness via `random('seed')`. `npm run audit` (G6)
rejects `animation:`, `transition:`, `@keyframes`, `Math.random(`,
`Date.now(` in a reel.


---

## E-014 · Content spilling out of the safe zone, unnoticed

**Symptom.** demo-acme context beat: `₹3,600 Cr` at 150px ran to x≈1040, past
the 887px safe-zone edge, into the Instagram UI column. Nothing flagged it.

**Cause.** `<Safe>` is a plain flex box; an over-wide row overflows it silently,
and `SafeZoneGuide` only draws the zone, it doesn't test content against it.

**Rule.** `<Safe>` now measures its text and images (real glyph extents) and
outlines any spill red with **SAFE ZONE OVERFLOW**, in the Studio and in every
`npm run still` frame (final renders untouched). A still with that tag is a fail —
shrink the size or the row, never move the zone. Checked in
audit-before-publish.md G9.

---

## E-015 · Stray dot before an arrow draws

**Symptom.** A black dot sat inside the caption plate at 2s, before the hook's
"Buyer →" arrow had started.

**Cause.** `<DrawnArrow>` rendered its `<line>` at length 0 with a round cap —
a zero-length round-capped stroke paints a dot.

**Rule.** Components render nothing for a drawn element until its progress is
> 0. Applies to any new stroke-based component (`strokeLinecap="round"`).

---

## E-016 · Accent emphasis invisible on the paper canvas

**Symptom.** "Starts *renting*." and the "5-year contract" label rendered in
plain ink on paper — the accent tier did nothing.

**Cause.** `design-system/tokens/contrast.css` set `--text-accent:#16181d` in the
`[data-canvas="paper"]` scope — identical to `--text-primary`.

**Rule.** Every canvas scope's `--text-accent` must differ from its primary and
hero. Paper now uses `#1230b8` (as white). `npm run audit` G5 checks the reel's
canvas scope.

---

## E-017 · `npm run save` push refused by a Git LFS hook

**Symptom.** Commits print "configured for Git LFS but 'git-lfs' was not found";
`git push` (and so `npm run save`) fails with exit 2.

**Cause.** The Codespace's `.git/hooks/pre-push` calls `git lfs`, but `git-lfs`
wasn't installed in the container.

**Rule.** `.devcontainer/setup.sh` installs `git-lfs`. If a push fails after a
rebuild, run `git lfs version` first.

---

## E-018 · OpenCode web not running after the Codespace starts

**Symptom.** Port 4096 refused connections after a restart; no
`/tmp/opencode-web.log` existed.

**Cause.** `start.sh` (postStartCommand) launched `opencode web` with plain
`nohup … &`; the process belonged to the postStart session and was killed when
that command exited.

**Rule.** Long-running services started from a devcontainer lifecycle script use
`setsid nohup … < /dev/null &`. If 4096 is dead, run `bash .devcontainer/start.sh`.

---

## E-019 · VO refused: 192 kbps needs the ElevenLabs Creator tier

**Symptom.** `npm run vo` → `ElevenLabs 403 … output_format_not_allowed:
Output format 'mp3_44100_192' is only available on the Creator tier and above.`

**Cause.** `vo.mjs` requested 192 kbps only and its friendly message matched
status 400, not the 403 the API actually returns.

**Rule.** `vo.mjs` now retries once at `mp3_44100_128` on an output-format
refusal (the refused call isn't billed). SFX already use 128 kbps.

---

## E-020 · Studio: shot text placed at x 70 lands off-screen under camera accents

**Symptom.** fed-fomc-2027-schedule: 94 safe-zone hits — heroes at native x 62–70 sat at screen x −27…16;
the T16 hook check reported "no cut in 2.5–5 s" although the opening photo cut back at 3.9 s.

**Cause.** A reel-local shot laid text out at the safe edge (x 70 / 887) at scale 1, but camera v2 punches
(+0.06–0.07) and the "So" pull (+0.15) scale about the optical centre (478, 860): x′ = 478 + (x − 478)·s.
`style_audit.py` counted B-roll starts only, not a B-roll cut back to the shot.

**Rule.** Lay shot text inside x 478 − 428/s … 478 + 429/s for the shot's peak scale s (≈ 110–850 at s 1.14).
The camera-scale safe-zone check already catches it. T16 now counts every B-roll image start and its `out`.

---

## E-021 · Studio: a reference's hard swaps copied literally read as a "childish edit"

**Symptom.** us-stocks-3-risks v1: logo cards switched by `display:none → block` on the Sol reference's 0.5 s beat;
the editor: "Meta/Nvidia slides do not follow any easy in-out patterns, very childish edit". The audit passed — hard
cuts were exempt inside kinetic beats, and the cadence even matched the reference (0.533 = 0.533).

**Cause.** Timing was copied, feel was not; the audit had no measure of easing.

**Rule (T32).** Copy a reference's timing and curves, never its hard swaps: every entrance/exit is an eased 4–8-frame
move (E.eOut / eIO / eBack / E.bez). Audit "Eased motion": ≤ 3 single-frame pops in the whole reel (hand-off cuts
only) + a lint for raw `lerp(…, P(…))`.

---

## E-022 · Studio: one kinetic beat inside an old-style reel

**Symptom.** us-stocks-3-risks v1: one 4 s montage was kinetic, the rest glided; "rather using portion kinetic we are
still making videos the older way". Audit "Kinetic energy" passed with one beat.

**Rule (T34).** Audit "Kinetic coverage": ≥ 60 % of the runtime in `props.kinetic` beats.

---

## E-023 · Studio: the B-roll floor forced decorative photos over the explanation

**Symptom.** us-stocks-3-risks: to reach the 20 % B-roll minimum the director laid stock photos over the tax and payoff
lines and before the worked example; "once explained then do B-roll". The example itself was told oddly.

**Rule (T35).** A worked example is an explanatory graphic (`props.explain`), one visual change per spoken step, never
covered by B-roll; audit "Explain before B-roll" (≥ 1 explainer, none covered). The B-roll floor drops to 8 % when a
reel explains with graphics (`min_broll_pct_explained`).

---

## E-024 · Studio: uneven subtitle lines (one word, then four)

**Symptom.** Cues came straight from the VO clause split (2–9 words) and reveal groups ran 1–4 words; "sometimes 4 words
come together, sometimes one". Lines also broke on function words ("and India taxes the / gain…").

**Rule (T33).** `captions.rhythm: "even"` — the default under camera v2 since 2026-11-01 — re-cuts the stream into
phrase-aware 2–5-word lines, revealed 2–3 at a time, never ending a line or group on a function word. Audit "Subtitle
rhythm". The storyteller writes clauses ≤ 10 words (script_check), ideally 3–6.

---

## E-025 · Studio: AI-slop script lines and stray stock-photo data

**Symptom.** "Three risks that can eat your gain", "that's just the first", "a few taps away", "Mint flags" — the
editor: "script English written the AI way". Separately, a stock trading-app photo showed a real ticker and price.

**Rule (T31).** script_check fails these phrases (list in engine/script_check.py) and any clause > 10 words. A stock
photo with legible tickers/figures gets `"soft": <px>` blur in its B-roll entry (no figure on screen that isn't ours).

---

## E-026 · Studio: "kinetic" flags on infographic shots (the audit trusted the flag)

**Symptom.** nvidia-huang-nasdaq-rebound's first 10 s: a tile, a price-chart panel, diagrams — 3–4 assets, no pinned type
anchor, nothing snapping. The editor (2026-11-10): "This is again B-roll animations. We had decided to have A-roll kinetic
visuals — where is that?" Every shot carried `props.kinetic: true`, so "Kinetic coverage" passed at 100 %.

**Cause.** The coverage check summed the length of flagged shots; it never looked at the screen. A director can satisfy T34
with a flag. (us-stocks-3-risks, re-audited: 37 % measurably kinetic, not the 100 % it reported.)

**Rule (T28/T34).** A flagged beat counts only when the render shows assets swapping at ≥ 0.8/s inside it
(`kinetic_snap_rate_min`, Sol ≈ 2/s); style_audit names every "flagged but not kinetic" window. Kinetic means kinetic
typography and snapping story assets on the A-roll — a reference (Sol) is grammar to learn, never a look to copy.

---

## E-027 · Studio: the reference's signature motif reused as the hook (the "neon dot")

**Symptom.** amd-google-epyc-rally's hook (LithoHook) led every hit with a green signal pulse; nvidia's SplatHook led with
a red comet. The editor (2026-11-10): "it's a repeat of the first animation style of neon dot moving … the reference is
for you to understand how big the motion-graphics world is — world apart from us." Both hooks borrowed the reference
ig-DfEBI1SFOQS's particle leader, and both read flat next to it (background, tones, type tints, transitions).

**Cause.** T44 forbade repeating the previous reel's move set, but nothing stopped two reels from repeating the
REFERENCE's motif under new names (comet → pulse), and the brief listed "a leading element that delivers each hit" as
grammar when it is the reference's signature.

**Rule (T44, AGENTS.md → References).** Grammar = timing, cadence, scale, curves; motif = the reference's recognisable
devices — never reused. The opener declares `opener.moves` {leader, impact, ground, exit, type}; hook_check fails a
move that names a reference motif (studio/hook-motifs.json, one entry per studied hook reference) or repeats either of
the last two reels' moves. Look: material and light (depth, light falloff, type tints, bloom, texture) — the colorist's
grade sets the film look before the director builds.

**Strengthened (2026-11-10, editor: "ensure this repeat of creativity doesn't come — strong fixes").** Three layers now:
(1) `hook_check` requires `opener.moves` and compares MOVE FAMILIES (studio/hook-motifs.json `_families`: comet ≡ pulse ≡
dot ≡ spark …) against every hook in studio/hook-registry.json (accepted AND rejected) and every hook reference's motifs;
(2) `engine/hook_novelty.py <slug>` fingerprints the rendered hook (lit-pixel colour, edge layout, rhythm autocorrelation,
a small-saturated-moving-spot "neon dot" detector) and fails at similarity ≥ 0.60 to any registered hook or hook
reference, or a leading dot once one has been used (calibrated: SplatHook↔LithoHook 0.63 = the editor's repeat pair;
distinct pairs 0.43–0.55); `/reel` never shows the editor a hook that fails it; (3) the director writes 3 concepts and
drops any that share a family with the registry before building. Accepted and rejected hooks are registered
(`--register`), so a rejected idea can't return renamed.

## E-028 · 2026-11-10 · Novelty gate measured the house grammar, and the hook was rendered before it was checked
**Symptom:** AMD Vitrine (glass case, shatter, new concept) failed hook novelty at 0.671 → after an L-recomposition and a
violet accent still 0.63 vs the rejected LithoHook and 0.61 vs Nvidia's SplatHook; each attempt cost a 3-minute section render.
**Cause:** (1) the colour term (lit a*b* 0.6 + whole-frame L 0.4) scores ~0.55–0.6 for ANY two dark hooks with white type —
the black ground and neutral type are house constants, so it never saw the palette (hue overlap: repeat pair 0.66, Vitrine vs
every hook ~0.0); (2) the first Vitrine really did repeat LithoHook's composition (centred AMD / JUMPED / +13.3% stack, mint);
(3) novelty only ran after the render, and the stills used no grade, so a stills pre-check under-read colour.
**Rule:** colour v2 = hue of the coloured pixels 0.55 · lit a*b* 0.25 · tonal L 0.20 (engine/hook_novelty.py CALIBRATION_V2;
the neon-dot repeat is still caught by the leader rule). `hook_novelty.py <slug> --stills` (graded, gate 0.55) runs BEFORE any
section render (/reel stage D, director). A new hook differs in composition as well as concept.

## E-029 · 2026-11-10 · Section render was 120 MB for 10 s
**Symptom:** amd-google-epyc-rally-0-9.82s.mp4 = 120 MB (~96 Mbps), pushed to LFS.
**Cause:** the colorist's grade adds temporal grain (`noise=…:allf=t`); x264 at CRF 18 with no rate cap spends bits on noise.
**Rule:** render.py's final encode caps `-maxrate 14M -bufsize 28M` (Instagram re-encodes above ~15 Mbps anyway). A render over 25 MB per 10 s is a bug.

## E-030 · 2026-11-10 · Transition library match failed every section render
**Symptom:** "Library match 0/0 hand-offs" FAIL on hook-only sections.
**Cause:** a 0–9.8 s section often has no scene hand-off; the gate judged an empty set.
**Rule:** with no hand-offs, transition_check judges the window's entrances against the learned curves instead.

## E-031 · 2026-11-10 · Three "different" versions came out as siblings
**Symptom:** editor: "I wanted all three to have totally 3 different design inspirations but all seem siblings." A↔B measured 0.62 (over the 0.60 gate) and was waved off as a paper-tint artifact; it wasn't.
**Cause:** the versions were split only by move families and palette. All three shared one design language (kinetic type: giant condensed words), one display face (Anton — the only display font in the engine besides one italic serif), the same on-screen word list in the same order and the same word clock. T43 also prescribed type-as-image for every hook.
**Rule:** design language is the first choice (studio/design-languages.json, HOOKS.md §0); N versions = N languages, faces, hero carriers and word sets; hook_check fails shared or cooled-down languages; six OFL display faces added to engine/runtime/fonts; T43 now applies its grammar to every language; a sibling pair over the gate is a fail, never an artifact.

## E-032 · 2026-11-10 · Learnings existed but nothing proved they were used
**Symptom:** editor asked to check that every learning, colour palettes included, reaches the director and agents. Audit: no version's notes named a reference card; no color.md cited a learned reference or COLOR.md rule; the director never read studio/easing-library.json; the critic judged against golden only; ig-DfEBI1SFOQS (tagged pacing + transitions) and all 18 new hook/motion references had never reached the pacing profile or the easing library.
**Cause:** agents were told what to read, but no check read their output for evidence; /study only fed the pacer/transitioner on pacing/transition tags.
**Rule:** engine/learning_check.py (design language · colour wired · colour cited · cards cited · rules cited · curves near the easing library) runs in /reel stage D and is read by the critic; the director writes `Learned from:` and reads easing-library.json; the colorist writes `Draws on:`; hook/motion/second-frame references always feed the pacer and transitioner.

## E-033 · 2026-11-10 · A learn pass loosened the pacing gates and reported "unchanged"
**Symptom:** after learning 7 new references, pacing gates moved metronome 26 % → 45 %, still seconds 20 % → 30 %, longest gap 1.5 → 2.5 s; the pacer reported them as unchanged (it had not kept the old values).
**Cause:** pacing_check --learn set each gate from the LOOSEST reference (max × 1.15), so one evenly-cut reel loosened the house standard.
**Rule:** gates come from the 75th/25th percentile and may only tighten inside editor-set HOUSE ceilings (gap 1.5 s, metronome 26 %, still 20 %, gap CV ≥ 0.30, hook energy ≥ 0.51). A learner reports gate changes from a diff of the profile, never from memory.

## E-034 · 2026-11-10 · References sent but never learned
**Symptom:** reference audit: 9 of 33 references stuck — 4 X references studied but learned by no agent, 3 hook/motion references never in the pacing/easing libraries, 2 new references unstudied; the easing learn aborted on a carousel id and would have wiped hand-read curves and labels; a learn pass widened the energy-contrast gate to 109.
**Cause:** learning was per-route and partial; nothing traced each reference end to end; learn steps rebuilt libraries from scratch and took the loosest reference as the gate.
**Rule:** engine/reference_audit.py traces every reference (downloaded → card → studied → learned by its route's agents → named where agents read); /study must end on PASS, /reel runs it before building, the inbox Action reports it and RM Inbox shows each reference's state. Every video reference feeds pacing + easing; learning tightens only, keeps hand curves and labels, expands carousels.

## E-035 · 2026-11-11 · The explainer looked like the hook
**Symptom:** balrampur v1 — the editor: "after 3 second it needs be of different visual but related language, it cannot be same like balrampur chini else we lose people." The hook's molten pink on molasses simply carried on into the +52.2% vessel and the plant (hook↔second-frames picture similarity 0.61, tonal overlap 0.93).
**Cause:** HOOKS.md §7 and T45 told the director to carry the hook's material into the second frames; no rule asked for a change of language and no check measured it.
**Rule:** T47 — the hook owns ~3 s; between 2.5 and 4.5 s the explainer takes over in a second design language, different (≥ 2 axes) and related (≥ 1 visible thread, story-motivated). `shotlist.explainer` declares it; `engine/turn_check.py` fails a missing/same language, a turn outside 2.5–4.5 s, picture similarity > 0.45 or an invisible colour thread. Runs in /reel stage D (plan before render, picture after).

## E-036 · 2026-11-18 · Tracked-out caps labels read as AI slop
**Symptom:** balrampur carousel — the editor: "no letter spacing or caps letters, it's AI slop looking." Kickers like "A SUGAR MILL · NSE: BALRAMCHIN", "HOW SUGAR BECOMES PLASTIC", the "NOT ALLOWED" stamp, "₹6,300 CR / YR".
**Cause:** golden F10 (24px/600/+0.12em uppercase micro-labels) and the carousel type table (caps kickers +0.12em) prescribed it; every shot copied the pattern; nothing checked case or tracking.
**Rule:** PLAYBOOK P16 — sentence case and letter-spacing 0 everywhere (only real acronyms/tickers and a meme's native lettering in capitals); emphasis by weight, size, colour. Audited: carousel "Type case" (page text + computed style, burnt copy, companion shotlist + shot code) and style_audit "Type case" (frame text + shot code).

## E-037 · 2026-11-18 · Carousel repeated a palette and the "same" font
**Symptom:** pharma-us-pricing-edge v1 preview — the editor: "in the 3rd slide same repeat palette is used … also the same font is being used like last time". Slide 3 (violet-black, hot pink, cyan) repeated balrampur's CRT slide (dark + pink phosphor) and the AMD reel's violet/cyan; slide 1 (teal + saffron) sat on EAAA's teal + amber; slide 2 (light + red) on balrampur's tender sheet. The headline face changed (Clash Display → Bricolage Grotesque) but both are heavy sans, beside the same Satoshi body, so it read as the same font. Also: the fizz-glass still "looks so win98" (flat ortho glasses, no motion).
**Cause:** palette novelty (T17, color_check.py) ran for reels only; carousels had no colour check and no colorist step. Fonts had no ledger, and "a new headline face" was satisfied by any other name even in the same family. A designed still was used where the editor expects rich motion.
**Rule:** carousel audit "Palette rotation": every slide declares `palette` {ground, accent}; no slide may sit within ΔE 25 (ground) and ΔE 20 (accent) of any slide of the last 5 posts or the last 5 reels' color.json, and neighbours' grounds differ (ledger studio/carousels/palettes.json). Audit "Font rotation": the headline face rests 6 posts, is not in the last 5 reels' shots, and changes family (serif / sans / condensed) from the last post (ledger studio/type/used.json). Data slides are video with real light (perspective, refraction, a HUD), not a flat still. Never put double quotes inside an inline `style="…"` (font-variation-settings uses single quotes).

## E-038 · 2026-11-18 · A cover metaphor nobody could read, and data labels too small
**Symptom:** pharma-us-pricing-edge v3 — the editor: "the first slide graphic of machine is not making sense" (a steel three-jaw lathe chuck gripping a pill dial) and "the font size of second slide in % below the test tubes are small" (38 px figures, 20 px "was" lines on a 1080 canvas).
**Cause:** the cover test checked that there was ONE focal point, not that a stranger could name it; the metaphor needed engineering knowledge. Data labels were sized to fit the column, not to be read on a phone.
**Rule:** COVER-PLAYBOOK §1: the focal object is an everyday thing a stranger names in one second, and the actors are labelled on it ("US buyer" on each jaw). Data-slide figures under a chart/object are ≥ 52 px (the per-item value) and their sub-lines ≥ 24 px; shrink the object, never the number.

## E-039 · 2026-11-18 · Too many font sizes, unclear English, and a drift to flat layouts, all with audit PASS
**Symptom:** pharma-us-pricing-edge v4 — the editor: slide 5 has "so many font sizes … why audit failed in typography rules"; "rivals were
capped" (price or quantity?), "Volume was the edge" (by whom?), "bought by 3 groups ~80%" (80% of what?), "hard to copy" (what?);
"what is this L-shaped thing" (the inhaler drawing); "again and again the design is moving to flat layouts — which rule is causing it?"
Measured: slide 5 used 7 sizes; slides 1, 2, 4, 7 were 65–84 % one flat colour (Balrampur ≈ 30 %), cinema 0.9–1.0 on slides 2 and 4.
**Cause:** (1) the carousel audit measured only its own HTML overlay; text burnt into the companion video slides was never measured, so
the type ladder, words per slide and contrast never saw it. (2) No rule asked for full, specific sentences; the ≤ 6-word / short-line
habits (T23, T31) pushed copy into labels. (3) No depth gate for carousels: the reels' "Cinematic" check (T17) was never applied, the
layout template (kicker → heading → object on a plain ground, CAROUSEL.md) defaults every slide to a poster on a flat colour, the
poster references chosen (Constructivism, the lemons poster) are flat by nature, and the builder favoured 2D SVG/DOM because it is
exact and cheap to render. (4) A schematic object (a line-drawn inhaler) was not recognisable without a label or real form.
**Rule:** carousel audit measures each video slide's final frame in the companion reel: "Type ladder" (tag 28 · body 44 · heading 96 ·
one hero ≥ 118), burnt-in words per slide, "Depth (not flat)" (≤ 55 % flat, cinema ≥ 1.6), "Plain English" (SCRIPT-RULEBOOK §10).
Objects are shown in real form (3D or photo) and named in a sentence ("this asthma inhaler").

## E-040 · 2026-11-19 · "Post to Instagram" failed in RM Inbox
**Symptom:** the editor: "Post to insta is failing" on pharma-us-pricing-edge. Balrampur (17 Nov) had shared fine.
**Cause:** the pharma video slides had no audio stream (no `music` in carousel.json) and, after the 2× supersample encode at CRF 12, ran
7–11 Mbps (42 MB for the post vs 22 MB). Instagram's Android importer rejects soundless video shares, and a large payload stalls the
Web Share hand-off.
**Rule:** every carousel carries open-licensed `music` so each video slide has an audio track; supersampled slides encode at CRF 16 capped
at 6 Mbps. Audit "Shareable": every video slide has audio and the post is ≤ 35 MB.

## E-041 · 2026-11-20 · The profile grid showed a blank cover
**Symptom:** the editor's profile grid: the pharma carousel showed an empty blue square; Balrampur showed its title cut and half-entered.
**Cause:** Instagram uses a carousel's first slide as the grid thumbnail and, for a video slide, its FIRST frame; it can't be chosen. Our video
covers start on the empty set and animate the type and object in. The grid also crops 4:5 posts to 3:4 (34 px off each side).
**Rule:** slide 1 is a still of the finished poster (`cover.clip.frame` = the held final frame, rendered lossless) or a video whose first frame
is already the finished cover. Audit "Grid thumbnail". The audit now measures the cover's burnt-in text: closer than 54 px to a left/right edge fails, 54–72 px passes with a warning, ≥ 72 px is the aim (the posted pharma headline sits at 66 px). Docs: CAROUSEL.md (`cover` + `clip` row: a still is the default), /carousel step 3.

## E-042 · 2026-11-21 · The pill cover passed 5/5 but looked nothing like the editor's Red Bull "after"
**Symptom:** the editor compared our pharma cover with the Red Bull product poster: ours read as a page of text beside a toy capsule.
**Cause:** COVER-PLAYBOOK §6 listed the reference's parts (lead-in, sub copy, number badge, action pill, hero) and the agent used all of them:
5 text groups, ~35 words. The capsule was small (~25 % of the frame), side-on, two equal halves with condensation, its print cut ("ade in /
ndia"); a soft serif set the wrong mood; red pill + red badge + lime brand on royal blue split the eye. The cover test only checked the
claim's words and the agent's own typed numbers, so it scored 5/5.
**Rule:** §6 rewritten as product-hero rules: the object ≥ 35 % of the frame (aim 40+), three-quarter view, print whole, looks photographed;
≤ 3 text groups and ≤ 12 burnt-in words; ground = the hero's colour family, one accent used once; type by mood; the still shows the
tension word; when two references are given, name which sets the layout and which the colours. Audit "Cover budget" (engine/carousel.py)
measures the cover's burnt-in words and groups and gates a declared `coverTest.heroShare`.

## E-043 · 2026-11-24 · Claude Code chose the colours itself instead of the colorist
**Symptom:** the editor: "did you take help of the colorist agent … why is Claude using himself and not the colorist?" The Nvidia trailer's end screens (v7) came out as a loud five-hue "Instagram gradient" (violet, magenta, orange, yellow, mint). Every grade and accent in v1–v7 had been picked by Claude Code.
**Cause:** (1) The colorist was wired in only as stage C of `/reel`. Standalone builds, carousels, Remotion reels and fixes never called it. (2) Nothing blocked a reel without it: `render.py` encoded with no grade when `color.json` was missing, and `color_check.py` counted a missing palette as a PASS. (3) The editor's mood words ("neon green on black", "bright and attractive", "colourful UI screens") were read as licence to pick hexes. (4) Only 10 of 39 studio reels had a `color.json`.
**Rule:** iron gate (AGENTS.md → Colour): unless the editor gives the palette, the colorist chooses every colour in every pipeline. `engine/color_gate.py` needs `color.json` with `chosen_by` colorist|editor and every non-neutral colour of the build in it. It is wired into `render.py` final, `carousel.py`, `scripts/audit.mjs` (G0), `color_check.py` and standalone encode scripts. `/color <slug|dir>` runs the colorist.

## E-044 · 2026-11-24 · The words left the screen before they could be read
**Symptom:** the editor: "the text comes and it shifts to the next screen (eg 951 billion)". Captions changed with every 0.47 s picture cut.
**Cause:** the words were part of each shot, so they cut at picture speed.
**Rule:** words are their own track (`LINES` / `CAPS`), held until read (≥ 0.9 s a line, ≥ 1.2 s a number), carried across cuts. With a
voice, every word lands on its spoken time and a cue holds until the next sentence. Check: audit-before-publish G11 "Words hold".

## E-045 · 2026-11-24 · A paid TTS take garbled a phrase
**Symptom:** take A of the v8 voice said "it's still up to you. Still 31%…" instead of "it's still 31% below…".
**Cause:** TTS sometimes invents or repeats a phrase. The ElevenLabs connector also can't set voice_settings or return timestamps.
**Rule:** transcribe every take (faster-whisper, decoded with ffmpeg) and diff it against the script before using it; pick a word-perfect
take. Apply house speed with atempo 1.09 when the connector can't. Check: G11 "Take matches the script".

## E-046 · 2026-11-24 · A dark end screen sat still for 7 seconds
**Symptom:** v8's follow screen measured a 7 s still run; the editor had said the last 10 s "falters away".
**Cause:** slow drift on a dark, low-contrast ground barely changes pixels, and the pacing gate only checked the share of still seconds.
**Rule:** settled or dark screens carry bright moving life (a scrolling floor, a light sweep, gliding cards, motes). `pacing_check.py` now
fails a still run > 1.5 s. Check: pacing gate "Still run".

## E-047 · 2026-11-24 · An LFS pointer was mistaken for the render
**Symptom:** after `git checkout --ours` the MP4 was 133 bytes; hashing it gave a wrong SHA, and re-encoding from it would have failed.
**Cause:** this repo skips the LFS smudge, so checkouts write pointer files.
**Rule:** after any checkout of an LFS file, restore it from `.git/lfs/objects/<oid[0:2]>/<oid[2:4]>/<oid>` before hashing, encoding or
sending. Check: G11 "Render is a real video" (ffprobe duration, size > 1 MB).

## E-048 · 2026-11-25 · A headline said what didn't happen
**Symptom:** the market-rally-nov25 receipt was headed "India didn't change today."; slide 2's rehook read "The biggest wasn't in
India." Editor: "dont write what didnt happen, esp the headlines or subheadlines. Write clearly what happened and be creative in writing that."
**Cause:** the storyteller's last line ("India didn't change today. AI money got nervous.") was a contrast built on a negation, and no
gate read headlines for negation.
**Rule:** every headline, sub-headline, rehook and closer states what DID happen, in an active, specific, creative line ("The AI scare
paid India."), never a denial ("didn't", "wasn't", "not just", "never"). Body sentences may explain a contrast; headlines never lead with one.
Check: carousel audit "Say what happened" (engine/carousel.py); poster/reel copy by eye at the script check.

## E-049 · 2026-11-26 · A share-text link was never read; cover art went in as a screenshot
**Symptom:** RM Inbox "Build now" for news-20261126-1717: meta.json "url" held the Mint app's share text ("<headline> https://… Download
mint app … https://bit.ly/…"), so the news Action read 0 links and build-now started with no article; the editor's cover-art reference
(a poster) was uploaded in the screenshots box and would have been read as the news. The news Action also crashed on `git add` of the
missing `studio/artwork` folder, and build-now's Tools step failed before Claude ran: `ubuntu-latest` is now Ubuntu 26.04, where
Playwright 1.56 cannot install chromium's dependencies.
**Cause:** every reader checked `url.startswith("http")`; nothing pulled the link out of pasted text. `git add` named a path that may not exist.
**Rule:** the link is whatever URL is inside the pasted text, shorteners/app-download links skipped (`engine/article.py link_of`, used by
`--pending`, the CLI and build-now's wait); the pasted text is kept as `url_pasted`. Artwork belongs in
`studio/editor-assets/<slug>/cover-inspiration.*`, never `news/inbox/<slug>/NN.jpg`. Workflows add only folders that exist. Workflows that install Playwright run on a pinned `ubuntu-24.04`, never `ubuntu-latest`.
Check: audit-before-publish G0b "Story input".

## E-050 · 2026-11-26 · Poster stills used as slides went unaudited; the follow slide broke the type ladder
**Symptom:** news-20261126-1717's screenprint slides (studio/posters/<slug>-sN/poster.png placed as `clip` stills) counted 0 words, and
the type ladder and plain-English gates never read their text, so a slide could carry any size or a half-sentence and still pass.
The engine's own `end` slide set its line at 88 px, wordmark 40 px, tagline 32 px: off the house ladder on every post. A stacked
Devanagari column set as 16 px text scaled up measured as 16 px. A comma list of names in a table was read as a broken sentence.
**Cause:** `shot_text` measured only poster covers and reel clips; the end-slide template predates the ladder (E-039).
**Rule:** a poster still used as a slide is measured from its own `measure.json` (words, ladder, plain English, as for a poster cover);
the end slide uses 96 / 44 / 28; display type is set at its real size, never scaled up from a small one; a table label that only lists
names is a label, not a statement; the depth gate measures stills too (its `fps=1` filter gave 0 frames on a PNG, so it passed
every still slide unmeasured). Check: engine/carousel.py (depth_of on stills; shot_text for studio/posters stills; english_problems name_list).

## E-051 · 2026-11-26 · A replicate post fought three house defaults
**Symptom:** news-20261126-1717 (replicate of the editor's screenprint poster): the engine drew the meme frame on the theme's cold navy
canvas inside a cream/vermilion post; the cover's reference ink (vermilion on cream, 2.66:1) could not pass the cover contrast ≥ 7 rule;
the palette-history rule failed the reference's own palette. Editor: "Use beige or light cream more in follow on slides with red shade as per poster."
**Rule:** an engine-drawn slide takes the post's ground + ink through `chromeColors` {ground, ink} (approved hexes only); the editor's
choice of ink over a house gate is recorded verbatim in `editorOverrides` (`coverInk`, `replicate`) and the audit reports the measured
value instead of failing. Check: engine/carousel.py + engine/poster.py (coverInk, replicate, chromeColors.ground/ink).

## E-052 · 2026-11-26 · Faux-condensed headline and four type families on a cover
**Symptom:** the news-20261126-1717 cover squeezed Anton to 69 % width with scaleX to mimic the reference's extra-condensed gothic and
mixed Anton, Inter, Instrument Serif and Mukta. Editor: "a cheap copy", "do font style audit as well".
**Cause:** no gate looked at how type was set, only at its size and case.
**Rule:** never squeeze type; use a true condensed cut (Archivo at font-stretch 62 %, wght 800–900, has ₹; League Gothic, Antonio and
Sofia Sans Extra Condensed added to the roster for gothic poster work). Two families (headline + Satoshi) plus the Devanagari pairing.
Check: engine/poster.py "Type style" (measures each text's families and any ancestor scaleX ≠ scaleY).

## E-053 · 2026-11-27 · The last slide lost its "Follow Rupee Mechanics"
**Symptom:** trump-tariff-exporters ended on the receipt; editor: "last slide is not of follow rupee mechanics one, why that. Make one
rule around it so it doesn't get missed."
**Cause:** the 2026-11-27 slide-3 rule was written as a *move* (follow to slide 3, receipt last) instead of an *addition*; and the
follow gates only read carousel.json, never the rendered pixels.
**Rule:** the follow call appears twice in every carousel — slide 3 (`signature-follow`, art + arrow) and the solo follow slide last,
receipt second-last. A rule change is never allowed to drop an existing editor rule unless the editor says so.
Check: engine/carousel.py "Follow slide" + "Closes on the follow slide" + **"Follow visible"** (OCR of the rendered slide 3 and last slide).

## E-054 · 2026-11-27 · Spacing: the date label crowded the cover headline (the second time) · Instagram squared the later slides
**Symptom:** premarket-2026-11-27's cover put "27 November · Open" 12 px INTO the headline's line box; slide 2's chart labels touched
the rehook; slide 6's list was cramped. Editor: "the second time we have made this mistake". Separately, Instagram showed the later
slides as squares with black bars although every file was 1080×1350.
**Cause:** no one owned spacing — the gates measured size, contrast and safe area, never the gaps between blocks; the share step
sent 0.9–1.5 MB PNGs, which Instagram's share flow square-crops after the first slides.
**Rule:** the spacer agent plans and fixes spacing on every carousel (house scale, consistent across slides); RM Inbox shares every
still as an exact 1080×1350 JPEG.
Check: engine/carousel.py "Spacing" (engine/spacing.py); RM Inbox app.js `to45jpeg` before the share sheet.

## E-055 · 2026-11-27 · The follow kit became bad visual vocabulary (gold-rebound)
- Symptom: the editor rejected the follow visuals on slide 3 and the solo last slide ("Not liking the visuals of follow on slides. Dont modify it but change that altogether. remmeber this as bad taste vocabulary") and the Boska headline face ("The heading font style is bad").
- Cause: one follow kit (a "Follow us here" label + hand-drawn swoosh arrow, a plain accent sentence footer, a stacked "Follow Rupee / Mechanics" end slide) was reused post to post, so it read as a template; Boska's fine hairlines read as weak at Instagram size.
- Rule: studio/BAD-VISUAL-VOCABULARY.md V-01 (the follow kit; PLAYBOOK T61). Each post invents its follow call as an object of its own world. Boska is an ordinary rejection for that post (roster note), not bad-visual vocabulary. Check: engine/carousel.py follow3_problems (gate "Follow on slide 3") fails "Follow us here", `followStyle: footer` and the stacked end-slide block.

## E-056 · 2026-11-27 · An artist signature shipped on the cover (gold-rebound)
- Symptom: the editor's statue image carried the artist's signature ("Knj") on the neck; it stayed on the cover and slide 7 until the editor caught it.
- Cause: images were checked for crop, resolution and licence, never for marks burnt into the picture.
- Rule (editor 2026-11-27: "remove the artist signature from the statue neck. Put a rule that if you ever see a signature or license name in a image remove it"): every image is checked for a signature, watermark, stock/licence name, credit stamp or burnt-in logo before use; remove it in a `-clean` copy (inpaint, or crop) and use only that copy. Check: design-system/guidelines/audit-before-publish.md "Image marks", and the poster-artist / director / builder / broll-artist briefs.

## E-057 · 2026-11-27 · The 15:20 post-market never started by itself

- Symptom: no post-market carousel at 15:20 IST; the midday menu (10:30) and build (11:30) never ran either.
- Cause: the only clock was GitHub's cron in `.github/workflows/schedule.yml`. GitHub drops scheduled events under load
  (that workflow ran twice all day, 00:33 and 09:38 UTC); the 09:50 UTC timer never fired. The queue logic was fine.
- Rule: every scheduled post has two independent clocks — GitHub cron + the claude.ai **RM kick** scheduled tasks running
  `engine/kick.sh` (automerge lands `schedule: kick` commits and starts build-now). `schedule.py missed` reports any run
  whose window closed unqueued; `/run-due` runs the kick first and reports misses in its notification.

## E-058 · 2026-11-27 · Bookmark art with no visible link · a burnt bookmark · a white header on cream · a repeated follow kit
- Symptom (editor): the evening cover had no correlation with its bookmark (taped head → drained reservoir); the storybook bookmark showed
  "used" on the post-market but wasn't on it; "Rupee" near-invisible on the cream cover; the star + dotted trail on slide 3 repeated
  the previous post. "Why our creativity is limited and refreshing?"
- Cause: (1) the picker took the oldest bookmark, not one that fits the story, and §7d let the artist borrow only a "treatment";
  (2) `art use` marked art used before the post was final, so a replaced cover burnt it; (3) the contrast gate measured the declared
  `data-bg` (black for a cover picture), not the pixels; (4) the follow gate blocked one exact kit by its text, so builders settled on
  a new kit ("starline") and the evening run copied the post-market's.
- Rule: COVER-PLAYBOOK §7e (choose by fit, a visible thread, full freedom — guidance, "Art lineage" is a ◦ note); `art settle` marks
  art used only if the final post shows it; gate "Header contrast (pixels)"; `followPointer`/`followCarrier` + no echo of the last 8
  posts (studio/follow/pointers.json). Checks: engine/carousel.py chrome_pixel_contrast, follow_novelty; engine/schedule.py art settle.

## E-059 · 2026-11-27 · Production-only bugs in the unattended build pipeline (audit of the last 3 days)
- Symptom (audit, editor: "test for bugs which will not come without doing actual production"): found by simulating the clocks, the
  failover and the app against a mocked GitHub — none of them shows in a single manual run.
- Causes and fixes:
  1. A finished build whose last lines mention "weekly limit" / "usage limit" (the evening weekly guard, our own rules) was read as a
     usage-limit stop → the whole post re-ran on the next account. `accounts.py is_limit <log> <rc>`: an exit-0 run is limited only
     when its last line is the CLI's own notice (NOTICE_RE).
  2. An expired/revoked token had no retry time, so `order` put it first on every run. Bad tokens now go last.
  3. Pre/post/menu requests preferred account "A", which does not exist → no preference. Now "main" (Account Google).
  4. The "running" mark stayed local for the whole 2-hour build; main still said "pending", so the RM kick nudged the same request and
     the build's final push hit a rebase conflict on that file → the build was lost. build-now.yml pushes "running" at once and its
     save step rebases with `-X theirs` (fallback merge). A request stuck "running" > 3 h (runner died) is retried (≤ 3 attempts).
  5. A study request that failed or left a card unstudied re-queued itself every hour. Now at most one study per 6 hours.
  6. NSE holiday list had only 24 Nov for 2026 → the pre-market would have run on Christmas. 25 Dec added; `schedule.py missed`
     warns when a year has no list.
  7. RM Inbox: pre/post hints said 7:45 / 5:45 (real: 7:00 / 3:20), "last run" repeated on each refresh, and a deep dive's Build now
     overwrote the day's first deep dive.
  8. The midday menu and midday build of 27 Nov never queued (`schedule.py missed`): GitHub fired schedule.yml 2 times in ~25
     slots, build-now's half-hourly cron 3 times in ~40, usage.yml never — and neither the "RM scheduler" (trig_01Q5hgg…, not
     found) nor any "RM kick" task existed on the editor's account, so Monday 30 Nov would have posted nothing. Fixed: three RM
     kick scheduled tasks (ids in studio/schedule/scheduler.json; fired once as a test) + GitHub timers moved off :00/:30.
- Rule: every scheduler/failover change is tested by simulation (`schedule.py due|missed --now`, `accounts.py is_limit` on sample
  logs, the RM Inbox mocked-API test) before it ships.

## E-060 · 2026-11-28 · Gates that passed blind · too much text · unsourced cause and forecasts on the banking post
- Symptom (editor): "Do the word check … it feels we have filled the slide with too much text … more whitespace". Slides 2–7 of
  evening-2026-11-27 carried 49–74 words, yet "Words per slide" said 0 words and passed. The desk-editor then caught a stock
  move given an implied cause ("the week after") and forecasts stated as fact ("most exposed", "will show … margin hit").
- Cause: the word count read only engine-measured text; bespoke stills (clip slides from build/slides.html) had none, so the gate
  counted 0. No gate measured whitespace, and no gate read claims for cause or attribution — only the desk-editor did.
- Rule + checks (engine/carousel.py, all blocking): "Words per slide" counts copy[] on bespoke stills, cap 50 on body slides ·
  "Audit read every slide" fails a slide with copy whose page yielded no measured text · "Whitespace" ≤ 10 lines of body/caption
  text and ≤ 60 % of the slide's height carrying text · "Claims as sourced": no cause on a price move unless
  practical.causeSourced, and every forecast / "most exposed" / "will hit" names who says it. Posts before 2026-11-28 exempt.

## E-061 · 2026-11-28 · Rules that drifted apart — agents followed the stale copy
- Symptom (editor): "when we run things sometimes rules are not followed or missed, and only when we ask questions it starts
  working." The audit found the same rule written differently in different files: CLAUDE.md, AGENTS.md, STATE.md and the
  /premarket, /postmarket and /run-due descriptions still said 07:45 / 17:45 IST and "RM scheduler → /run-due" after the posts
  moved to 07:00 / 15:20 and the RM kick clock (the RM scheduler never existed, E-059); AGENTS.md said "9-slide formats" while
  the commands said 8; the cover claim was "≤ 10 words" in COVER-PLAYBOOK, /carousel and the poster-artist but ≤ 9 in the gate;
  /carousel, /poster and /reel told the agent to enable an auto-resume scheduled task that no longer exists; the build-now
  prompt said deep dives "never repeat" pre/post stories while DEEPDIVE §3 allows the day's big story; docs said a :07/:37
  retry cron that fires at :11/:41; sources still "ET, Mint and Google News" after 2026-11-26. The pre/post/deep-dive 8-slide
  format was prose only, with no gate. The SessionStart hook (`jobs.py brief`, 40 s timeout) did a full fetch of every claude/*
  branch on a fresh shallow checkout (~60 s, 3 GB), so it timed out and never showed open jobs.
- Cause: a rule with a number, time or name lived in several files; each change updated some of them. Nothing compared them.
- Rule + checks: `engine/rules_check.py` (runs in the SessionStart hook and /handoff) compares post times with both clocks,
  formats and word limits with the engine gates, the account plan with recurring.json, retired names, agent models, hook
  timing and the STATE/PLAYBOOK caps; every ✗ is fixed before other work. New gate "Format slides" (engine/carousel.py):
  pre-market, post-market and deep-dive posts are exactly 8 slides. `jobs.py` fetches branch tips only (depth 1 on a shallow
  checkout, time-boxed 25 s); hook timeout 60 s. A rule written in more than one place gets a check in rules_check.py.

## E-062 · 2026-11-28 · Chat runs stopped at a usage limit waited for the editor · the job scan broke shallow checkouts
- Symptom (editor): "chat runs … it should automatically [continue] if tokens expire". GitHub runs already continued by
  themselves; a chat run stopped by a usage limit sat until the editor opened a new chat. Separately, the E-061 speed fix
  fetched branch tips at depth 1 into the checkout (marking them shallow: a later push was refused as non-fast-forward, and
  `jobs.py adopt` could find no merge base), and its first replacement, a side repo, couldn't fetch through the checkout's cut history.
- Cause: no clock looked at chat jobs (the old auto-resume task was gone and a fresh scheduled session has no checkout); the
  scan shared objects without sharing the checkout's shallow list.
- Rule + checks: `jobs.py autoqueue` (every RM kick incl. a new every-2-hours kick, and hourly schedule.yml) hands a chat job
  that is open with no checkpoint for 60 min to build-now (kind `continue`: merge its branch, adopt, carry on; ≤ 3 times per
  job); a chat that comes back after the hand-over is stopped at its next checkpoint. The scan lives in `.git/jobs-scan.git`
  with the checkout's shallow list. rules_check: autoqueue wired in both clocks, build-now knows `continue`, a kick fires
  every ≤ 3 h every day.

## E-063 · 2026-11-28 · A late copy fix pushed a line off the slide and every gate passed · evening-2026-11-28 slide 7
- Symptom: the desk-editor's fix ("nowcast" → "Q2 GDP, Finance Ministry estimate: 7.35%") made a nowrap line run 284 px past the
  right edge; audit PASS. The same miss already sat in premarket-2026-11-27 slide 8 (a line out of its card).
- Cause: bespoke slides are PNGs to the carousel audit; engine/spacing.py measured only vertical gaps of element boxes.
- Rule: engine/spacing.py now measures where the glyphs are (Range rects) and fails text outside the safe area (72 px; 24 px for
  labels ≤ 32 px) or clipped by its box — gate "Spacing". Re-run the carousel after every desk-editor copy fix.

## E-064 · 2026-11-28 · "Follow accent" judged colour difference in RGB · evening-2026-11-28 slide 3
- Symptom: a sage-green follow line on lilac-white body text (ΔE 33, plainly another colour) failed "Follow Accent" after an
  unrelated copy change shifted the body-ink median; RGB distance 67 < 80. The same RGB test passed white vs light grey (72).
- Rule: engine/carousel.py `follow_accent` measures CIE ΔE76 (≥ 25), the difference the eye sees.

## E-065 · 2026-11-29 · A GitHub build ended while its agent ran in the background · evening-2026-11-29
- Symptom: build-now marked the deep dive `done` with the audit at FAIL (4 gates) and the desk-editor's 3 fixes unapplied; the
  run's last words: "the spacer is still running in the background … waiting for its completion notification".
- Cause: in a headless `claude -p` run the session ends when the model stops; a background subagent never reports back.
- Rule: engine/prompts/build-now.md — every agent runs in the foreground (`run_in_background: false`), and a run is done only at
  audit PASS + desk-editor PASS or spent loop limits.

## E-066 · 2026-11-29 · A wrong cause on screen, a short company name, a blind measure · evening-2026-11-29
- Symptom: slide 4 said a duty hike gave Kalyan Jewellers a one-time ₹73 crore gain; it was a land sale (NiftyTrader, Kotak Neo).
  The company was "Kalyan" on most slides; levers 2–3 were unclear to the editor. The audit FAILED 4 gates: the cover's type
  read 16 px (poster.py measured the wrapper div, not the spans that hold the words), "Follow visible" read "Rupes" off busy
  art, and the run ended before fixes (E-065).
- Rules: SCRIPT-RULEBOOK §12 (explain like to a small child; full listed names; ticker small on the cover); storyteller step 4b;
  desk-editor final checks a one-time item's WHAT against two sources. engine/poster.py measures the largest text-bearing
  descendant's size; carousel.py "Follow visible" also reads the bottom half and the bottom third at 2×.
- Checks (engine/carousel.py, posts from 2026-11-29): "Full company names", "Cover ticker", "Two real sources" (weak second
  sources like "via search" fail — the land-sale fact would have been caught), "Jargon explained" (studio/glossary.json),
  "Art on every slide". engine/jobs.py `done` refuses a carousel without audit PASS + desk-editor final PASS. Verified: v1 of
  evening-2026-11-29 fails all five; v2 passes.


## E-067 · 2026-11-29 · Storyboard written for a reader who already knows the story · evening-2026-11-29-2 v1
- Symptom: editor: "The whole storyboard is written in manner viewer already knows the story whereas rulebook mentions explain this to child philosophy"; slide 2 never said when the exchange was about to list, slide 5 and the second-last slide gave no context, the evidence list of IPOs (GMP vs listing price) was missing.
- Cause: the story was written from inside the research; §12 (explain like to a small child) was applied to words, not to slide order and context.
- Rule: SCRIPT-RULEBOOK §13 (cold reader); PLAYBOOK T66, T68. Check: desk-editor final must end "Cold read: PASS"; engine/jobs.py `done` refuses a carousel from 2026-11-30 without it.

## E-068 · 2026-11-29 · Cover with a short form and a vague claim · evening-2026-11-29-2 v1
- Symptom: cover "Why build the market?" with short forms; editor: "What market which market? Don't use shortforms in cover."
- Cause: tension word chosen before the claim named its subject; acronyms assumed known.
- Rule: COVER-PLAYBOOK §1b; PLAYBOOK T67. Check: carousel.py gate "Cover plain words" (short forms + vague phrases).

## E-069 · 2026-11-29 · Claim verbs stronger than the source · evening-2026-11-29-2 v1/v2
- Symptom: desk-editor: "hid" for an advisory, "traded"/"changed hands" for off-exchange quotes, "premium promised", "price" for a premium, unsourced "biggest" (regressed once in v2 loop 1).
- Cause: the case-file voice rewards drama; wording was not checked against the source's own verb.
- Rule: PLAYBOOK T69; storyteller picks the source's verb. Check: desk-editor final checks every verb and superlative against notes sources (3 fixes in v1, 3 in v2).

## E-070 · 2026-11-29 · Artwork-shelf step skipped in the run · evening-2026-11-29-2
- Symptom: the run never offered or recorded a bookmark choice; the editor caught it (own art is fine, skipping the step is not).
- Cause: step lived only in prose, nothing failed when it was absent.
- Rule: PLAYBOOK T70. Check: carousel.py gate "Artwork shelf" needs artShelf {bookmark|none, why}; poster-artist looked at ~50 bookmarks and took none, with a reason.

## E-071 · 2026-11-29 · Re-rendering a v2 cover removed its carousel from RM Inbox · evening-2026-11-29
- Symptom: `poster.py render evening-2026-11-29-v2-cover` deleted `studio/previews/carousels/evening-2026-11-29/` and its index entry.
- Cause: `previews.prune_index` matched covers by `<slug>-cover` only; `<slug>-v2-cover` shared the carousel's family, so the newer poster won "newest per family" and the carousel was dropped.
- Rule: a carousel's cover/slide poster (`<slug>[-vN]-cover|-sN`) never counts toward a family and is the one dropped when its carousel exists. Check: engine/previews.py `prune_index` (tested: carousel kept, v2 cover dropped).

## E-072 · 2026-11-29 · Colorist chose with zero Coolors palettes, silently · midday-2026-11-29
- Symptom: palette-seeds.json had `seeds: []` — Coolors timed out on all 5 pages from the GitHub runner, colormind 403; the colorist built from COLOR.md alone and nothing told the editor.
- Cause: seeds were fetched live per post, on GitHub runners Coolors doesn't answer, and an empty fetch was allowed ("seeds never block a post").
- Rule: the RM kick (cloud session, reaches Coolors) saves the top 20 trending every day into `studio/palettes/library.json`; posts rank the library, not the live page. Check: `palette_seeds.check_rows` (colour gate) fails a library-backed post whose color.json `seeds.used` names no library palette.

## E-073 · 2026-11-29 · Follow slide pitched IPOs on a story that isn't one · midday-2026-11-29(-v2)
- Symptom: the Tata Sons post (a holding company that MAY list) ended "New IPO? Know the price before you apply." — the editor: "Ipo has what relevance to the tata story."
- Cause: engine/follow.py tagged "listing" as `ipo`; a line only had to score, never to fit; slide 3's "day's biggest market story" line was generic too.
- Rule: a follow line (slide 3 and the solo last slide) shares a theme tag with THIS story ("any" alone is not enough); none fits → the editor's general line `stay-ahead` ("For stock market news like this, follow Rupee Mechanics to stay ahead."), which never rests. Check: engine/carousel.py gates "Follow slide" / "Follow on slide 3" via follow.fits_story; "listing" no longer means IPO.

## E-074 — palette library full of one-colour sets and near-copies (2026-11-29)
- Symptom: RM Inbox → Palettes showed nine shades of blue, ladders of browns and grey ramps, many near-identical; a post's seed sheet
  repeated the same look. Editor: "some palettes are of same colour … I would usually want at least one colour to be different or of
  contrast … for carousel slides it will not look good".
- Cause: `palette_seeds.py` saved every card of every tag page (earthy/vintage pages are mostly monotone) and matched duplicates only
  on exact hexes; the seed set took the top-ranked palettes with no variety check.
- Rule: a palette is saved only with a contrasting colour (`one_hue()`), a near-copy (every colour within ΔE 10) refreshes the saved
  one, tag pages keep their top 10, the seed set skips a palette sharing ≥ 3 close colours with one already picked; `tidy` cleaned
  the library (443 → 94: 348 one-hue dropped, 1 near-duplicate merged). Check: enforced in `lib_merge`/`fetch` itself, so no
  palette that fails can enter the library or a seed sheet.

## E-075 · 2026-11-29 · Bodoni Moda renders with broken letter spacing in Chromium · evening-2026-11-29-v4
- Symptom: gaps inside words on the cover ("Kaly an", "borrow s"); editor: "font is screwed. Change the font style."
- Cause: unknown; likely the variable/optical-size build of Bodoni Moda in Chromium.
- Rule: zoom every display word on the render before it ships; a face that breaks is flagged in studio/type/roster.json with "broken" until fixed and not picked. Bodoni Moda flagged "letter gaps in Chromium (2026-11-29)".

## E-076 · 2026-11-30 · Noir/earth palette and round shapes kept coming back; colour plan ignored; artwork skipped in silence · premarket-2026-11-30
- Symptom: editor: "we decided to get away with this noir earthy tags … also that round round design coming in slides we keep repeating, how do we stop it and bring fresh angles"; "was no artwork referred?". Today's post: espresso/umber/stone grounds on 7 of 8 slides, `theme: noir`, a sun disc on slides 1, 2, 4, 7, 8; the colorist planned dark 2/4/6 + paper 3/5/7 and the build shipped the opposite; 50 unused bookmark pictures offered, none taken, no reason written.
- Cause: the 2026-11-29 fix removed tags from the seed fetch only — carousel.json still required an engine `theme` (10 of 18 posts "noir"), the colorist was told to "deepen the ground to a true black point" and turned sector materials (boardroom wood, bullion, dawn) into brown grounds, and the seed sheet still printed names like "Earthy Tones". Look rotation compared look NAMES, so a renamed sun passed; "carry a thread from the cover" was read as "put the sun on every slide". No gate compared the build with the colorist's per-slide plan, and an artwork "none" left no trace.
- Rule: no theme tag (colour = color.json, gate "Theme tag retired"); ≤ 2 earth grounds, ≤ 4 dark, no dark cover after a dark cover ("Earth / noir budget"); build the colorist's slide plan ("Colour plan followed"); every slide declares a `motif`, ≤ 1 round slide and 0 after two round posts, measured in the slide's page by engine/motif.py ("Motif declared", "Motif repeat", "Round shapes"); carry the idea, never the shape (VISUAL-MATRIX §3, §4b fresh angles); seed sheet shows ids only; a bookmark offer is answered in coverTest.artwork ("Artwork decision"). Checks in engine/carousel.py audit + engine/motif.py.

## E-077 · 2026-11-30 · Repetition comes back in a new shape every time · investigation of premarket-2026-11-30
- Symptom: editor: "How many detectors we will make … today its round sometime later its going to be something else. Can you find more holistic way or find the reason why it lands back to such designs repetitive."
- Cause (measured): (1) copied builds — premarket-2026-11-30's slide page overlaps premarket-2026-11-27 / postmarket-2026-11-27 / evening-2026-11-27 by 0.45–0.49 in structure (independent builds ≤ 0.35): the skeleton carried the corner glow, depth vignette and horizon prop; (2) memory by name only — no agent looked at the last posts before concepting; (3) one medium — every slide hand-drawn SVG, whose cheap primitives are circles, arcs, bars and glows; (4) the clock as the idea — pre/post-market worlds were dawn / dusk / night → a sun on a horizon; (5) thread rules read as repeating the cover's prop.
- Rule: freshness agent (brief before concepts with recent.jpg + resting list; review after render naming every element into studio/carousels/sameness.json; anything in ≥ 2 of the last 5 posts rests) — gate "Sameness review"; gate "Fresh build" (structure overlap ≤ 0.40); gate "Medium mix" (≥ 3 media, ≤ 4 slides each); no time-of-day worlds on pre/post-market; artwork 60/40 with the taste sheet (gate "Artwork 60/40"). Checks in engine/carousel.py + engine/sameness.py.

## E-078 · 2026-11-30 · The freshness reviewer could miss repeats by naming them differently; layout and medium never changed
- Symptom: editor: "The reviewer judges its own run. Its weak point is naming the same thing the same way every time … fix this"; "Rotate the layout too, keep only the type fixed"; "Figure out more ways to do this than more SVG. Opus has great capabilities".
- Cause: the review counted repeats by exact wording chosen by the same model that built the post; every slide used one composition (flush-left stack from x 72) and one medium (hand-written SVG), so posts converged whatever the gates said.
- Rule: engine/sameness.py v2 — canonical elements (synonyms, stems, weighted concepts, each element's defining shape) decide sameness, the review is blind (pictures only), gate "Composition echo" measures composition with no words and fails a review that misses a measured echo, `sameness.py flag` rests an editor-called repeat for 10 posts. Every slide declares `layout` (gate "Layout rotation"; spacing consistent per layout) and `medium` (≤ 3 hand-drawn SVG, ≥ 2 picture media); studio/MEDIA.md + engine/library.py, recipes engrave/riso/collage, engine/runtime/stage3d.js, engine/runtime/shader.js. Checks in engine/carousel.py + engine/sameness.py.

## E-079 · 2026-11-30 · The editor's finished photo was redrawn as flat 2D vector
- Symptom: midday-2026-11-30 cover: the editor's tote-bag photo (note: "replace the text on the bag with a headline") came back as a flat SVG figure with rounded-rect fingers, extra props and a code-drawn bag. Editor: "the artwork I had shared was already in the best shape just the text maybe needed to add … we want to use the same aesthetic play and design language as well."
- Cause: COVER-PLAYBOOK §7f made "Redraw in code" the default for any small picture, so the 504 px photo was treated as a sketch of an idea; §7b's "code-built by default" pushed the same way; nothing checked that the editor's picture actually reached the post.
- Rule: COVER-PLAYBOOK §7g — when an editor picture is the cover's base, its own pixels carry the post (upscale with engine/upscale.py, clean old text/marks, our words in its type language, coverTest.base = the cleaned file); a code redraw only when the picture is itself a drawing (coverTest.artIsDrawing). Flat-vector redraws of photos are bad vocabulary V-05. Gate "Editor art kept" in engine/poster.py.
- Extended 2026-11-30 (editor: "This is good … keep it like this" + "use it in the same aesthetic manner like the bag OR same aesthetic language but a fresh perspective"): §7g now has two modes, `keep` (the tote) and `reimagine` (Dino TV inflation, the F1 garage); the gate requires `coverTest.mode`, keeps the medium, and a photo always reaches the poster as an `<img>`.

## E-080 · 2026-11-30 · A photo cover with drawn slides behind it; a redo had no way to replace a dated post
- Symptom: after the tote cover was approved ("This is good, keep it like this") the carousel's other slides were still the old flat drawn world (code-drawn bag on a quay, departure board); the editor asked for the full post redone, saved without the date. The redo then failed rotation/sameness gates against its own predecessor (same story, new slug).
- Cause: §7g only covered slide 1; no rule said the cover's language sets the whole post; gates identified a post's drafts only by `-vN` suffix.
- Rule: COVER-PLAYBOOK §7g "the whole post follows the cover" + gate "Cover family" (carousel.py); AGENTS.md carries both rules; `replaces` field (carousel.json / poster.json) makes a renamed redo the same post as the one it replaces (carousel.py `same_post`/`post_id`, sameness.py `base`, poster.py `replaced`). Also learned: never swap a colour token just to pass a gate (colorist `approve`); a text-reading (OCR) gate can fail on small coloured text beside a dark photo block: fix the layout, not the gate.


## E-081 · 2026-12-01 · A deep dive ran 3 times and spent a whole 5-hour session (midday-2026-12-01)
- Symptom: the 12:30 midday deep dive took 2 h+ and 101 % of a session (95 % on one account, 31.9M tokens, 29.5M of them cache reads), was cut at its 125-min budget mid cover fix, then re-queued on the other account although the post was rendered.
- Cause: (1) `build_now.py output_of` looked only for `out/01.png`; a deep dive's slide 1 is `out/01.mp4` (cover loop), so a finished run read as "no render" → claude_run.sh failed over and finish() queued a retry. (2) The cover loop was shot at the still's 2× through software WebGL (~25 min) and re-shot after every cover fix; the Depth gate was only measured on that video. (3) Long renders were waited on by polling, each check re-sending the whole run. (4) The run's coordinator was Opus.
- Rule: `first_slide()` accepts 01.png or 01.mp4; the loop is shot at 1× (≈ 4× faster) and ONCE, last, after audit + freshness + desk PASS (SHAPES §5, deepdive.md, build-now prompt); `poster.py` audits Depth on the cover still; long renders run as one foreground call with `timeout: 600000`; build-now's coordinator is Sonnet (`vars.BUILD_MODEL` to change), creative agents keep their own model.

## E-082 · 2026-12-01 · The origami post left the artwork's language after the cover (the tote-bag problem again)
- Symptom: midday-2026-12-01 took the editor's photographed pink papercraft (on a blue cutting mat) as its cover base, but the cover became a clean CG low-poly pig and slides 2–8 became riso numerals, gradient cards, a 3D tank, a chart and a duotone photo. Editor: "It should be like the original art guy created the 2 pieces of artwork … It again is same problem we had when we created the bag carousal post of US Tariffs."
- Cause: E-080's "whole post follows the cover" only fired for `artMedium: photo`; the agent called the art "papercraft", so nothing held the slides; gate "Medium mix" (≥ 3 media, none on > 4 slides) actively pushed slides out of the art's medium; the palette had to come from a trending library seed, not the art.
- Rule: COVER-PLAYBOOK §7g "One artist, one series" — every editor-art cover (keep or reimagine) makes each slide a new piece by the same artist (medium, material, light, surface, finish); a photographed craft stays photographic, never a CG render; data built from the material. Gate "Same artist" (carousel.py: slides 2…n−1 `medium: editor-art`, `coverTest.language` declared); "Medium mix" waived for such posts; colorist measures the palette from the art (`seeds.from: "editor-art"`, palette_seeds gate accepts it); desk-editor judges each slide beside the art in the batched review. A principle, not a recipe — the editor: "If I give too many rules … you will not have the independence to use your own creative visual art."

## E-083 · 2026-12-01 · A carousel costs a whole session; covers barely move
- Symptom: deep dives 47–125 min and up to 101 % of a 5-hour session; the engine renders a whole carousel in ≈ 1 min, so the time is agent work. Cover loops moved 1–4 % of the frame (invisible on a phone).
- Cause: ~11 agent calls per post, 7 on Opus, each cold-loading ~50 KB of house rules; audit (3) + freshness (2) + desk (2) fix loops run one after another, often one finding per re-render; poster-artist up to 4 loops; no motion bar.
- Rule: target ≤ 50 % of a session per carousel (Studio shows each post's %); one batched review (freshness + desk-editor in the same turn, audit ✗ merged) and at most 2 fix rounds in all; poster-artist ≤ 2 loops; every agent on Sonnet except the poster-artist; every carousel's slide 1 is a cover loop with visible motion (≥ 10 % peak, ≥ 5 % mean, `poster.py loop` + gate "Cover moves"), shot once, last. No CTA line on the second-last slide (editor 2026-12-01).

## E-084 · 2026-12-01 · ~100 blocking gates caged the creative agents
- Symptom: every check (78 carousel + 24 poster) failed a post, ~30 of them taste rules (rotation, rests, medium mix, depth, layout, motif); runs optimised to pass gates (an hour nudging the cover from 58 % to 55 % flat; the 3-media rule pushed the origami post off its art). Editor: "with our rules we cagehold the Opus capabilities to be creative … increase its ceiling … prevent downside".
- Rule: three tiers. FLOOR = every gate not in `studio/gates.json` (facts, legibility, size, brand, colour gate, the art's language, visible cover motion, structure) — blocks. TASTE = the names in `studio/gates.json` — shown as ◦ signals, the batched review fixes each or writes why the post is better without it (`## Taste calls`). CEILING = the poster-artist sketches 3 cover concepts (faithful · push · wild, `poster.py concepts`), judges floor + "better than the reference in one named way", the push wins unless it fails the floor; `studio/LOVED.md` (loved posts + why) is read first instead of the rulebook; the editor rates in one tap and can switch the cover concept in RM Inbox (`studio/cover-picks.jsonl` teaches the judge).

## E-085 · 2026-12-01 · Earth / noir only had a budget
- Symptom: editor, seeing "Earth/noir budget" in the taste list: "remove Earthy Noir bullshit from everywhere".
- Cause: E-076 allowed ≤ 2 earth grounds and ≤ 4 dark ones per post, and the reel themes `ember` / `noir` and named palettes (Furnace Floor, warm-black, raven black) still offered the look.
- Rule: gate "No earth / noir" (floor): no earth ground (warm black, espresso, brown, umber, tan, stone) and no noir ground (black / graphite / charcoal, L* < 22 at chroma < 10) on any slide of a post made from 2026-12-01; themes `ember` / `noir` retired from the director's menu; the colorist and COLOR.md never offer them. Saturated deep colours (navy, bottle, deep violet) stay allowed.

## E-086 · 2026-12-01 · The motocross cover: the editor's printed illustration redrawn as flat SVG/canvas (V-05 again)
- Symptom: postmarket-2026-12-01 took bookmark 20261130-173110-shots-23 (a printed editorial illustration: halftone 3D bars, painted dust, detailed riders on white) as the cover base and "reimagined" it as a code-drawn flat rider on gradient bars; slide 3 drew the rider again. Editor rated it wrong: "Is it not the same 2d flat art? Where are coming back and back to this." Then: "Can we stop svg illustration totally. Upscale images and use."
- Cause: (1) gate "Editor art kept" blocked a flat redraw only for photos — `artIsDrawing: true` let a drawing be "redrawn in its own style" in code, and nothing checked the style; (2) the picture was 246 px, and §7f offered "rebuild it in code" before upscale-and-use; (3) "Same artist" (E-082) started at 10:00Z, the job at 09:57:37Z; (4) "Depth (not flat)" read gradients/hatching as depth; (5) `medium` is self-declared ("editor-art" on a code drawing); (6) §7b "code-built by default" and §7c "faces drawn in code" kept pointing the agents at SVG.
- Rule: SVG/canvas illustration is stopped for every post made from 2026-12-01. Gate "No SVG illustration" (floor, poster.py + carousel.py) scans the code behind each slide — > 24 inline SVG shapes or > 40 2D-canvas drawing calls on a non-chart slide fails (3D/shader canvases excepted), and `medium` code-illustration/isometric fails; "Editor art kept" requires the editor's picture as a visible, upscaled `<img>` for keep AND reimagine; "Same artist" applies from 2026-12-01 00:00Z; COVER-PLAYBOOK §7b/§7c/§7f/§7g, MEDIA.md, VISUAL-MATRIX, poster-artist rewritten: pictures are pixels, small pictures are upscaled and used, never redrawn. Bad vocabulary V-06.


## E-087 · 2026-12-01 · A one-tap "wrong" blocked a palette everywhere; small pictures sent agents hunting online
- Symptom: the editor's one-tap "wrong" on postmarket-2026-12-01 (a verdict on the flat redraw) put its lilac/mulberry accent+ground on the shelf as "never again" for every post. Editor: "the palette I had said no via app earlier was for that artwork and not in general — it can be used in certain other way." And on small pictures: "Establish rules and SOP of upscaling. Don't spend tokens going online finding something."
- Cause: palette_seeds.py treated every "wrong" as global; /rate turned any one-tap verdict into a colour verdict; COVER-PLAYBOOK §7f told agents to reverse-search for a high-res original first; engine/assets.py rejected photos under 1200 px and searched again.
- Rule: shelf "wrong" verdicts carry `scope` — "art" (default: that artwork and the post's redos) or "global" (only when the editor's words fault the colour itself); `palette_seeds.py shelf add --scope`. Upscale SOP studio/UPSCALE.md for images and clips in every pipeline (engine/upscale.py now does video; assets.py upscales small photos/logos instead of rejecting them); gates "Picture resolution" (poster.py, style_audit.py) and "Photo resolution" (carousel.py, clips too). Cover options (COVER-PLAYBOOK §11): 3 options (same art · new palette · wild) × the first 3 slides as stills, the run stops for the pick (`carousel.py --options`, `jobs.py block "COVER OPTIONS …"`, auto-pick after 60 min on unattended runs).

## E-088 · 2026-12-02 · The editor's chat fix sat in the queue for 90 min: build-now never started
- Symptom: premarket-2026-12-02 — the 08:53 cover auto-pick and the editor's 09:44 RM Inbox chat fix ("use the wild cover, no link between Buffett's death and the market") both showed "waiting for GitHub to start it" until 10:20 IST. Editor: "Make sure it doesn't happen — if I do something within chatbox it works."
- Cause: (1) automerge's `gh workflow run build-now.yml` got HTTP 500 from GitHub once, with no retry, and `set -e` aborted the rest of that step; (2) the chat Action queues a build request but pushes it with the workflow token, which starts no other workflow, and chat.yml never dispatched build-now itself; (3) build-now's `:11/:41` cron and the hourly schedule cron didn't fire that morning, and schedule.yml only dispatched when it queued something itself.
- Rule: every workflow start goes through `engine/dispatch.sh` (6 tries over ~3 min, never fails the job); chat.yml starts build-now after every message that leaves a request waiting; automerge (every RM kick) and schedule.yml are watchdogs — they start build-now / chat whenever `build_now.py more` / `chat.py more` says something waits, not only when they queued it. rules_check "Dispatch" fails a bare `gh workflow run` in a workflow.

## E-089 · 2026-12-04 · Structured poster credit stopped carousel rendering
- Symptom: the selected cover passed its poster audit, but the carousel stopped before composing the slides.
- Cause: the poster stored its credit as an object. The carousel copies caption-ready strings into the caption.
- Rule: store poster credits as caption-ready strings and keep detailed provenance in the source notes.

## E-090 · 2026-12-08 · Cover loops were parallax and cut-outs, not motion in the objects
- Symptom (editor, verbatim): "In the recent post of Oil hit 90, the ground is weirdly shaking. More creative choice could have been something movement in car like engine running, or smoke from the car some glare coming of the car glasses … software lifts the market the laptop half body remains there, and human goes up or down … our concept of adding motion and instructions to model is all wrong. We don't want parallax or something. We want some actual motion in the objects. In the closing bell, while the bell movement is good the black square which comes behind is off. It could have been two halves of bell comes to bang and then goes in other direction."
- Cause: (1) the loop was made by cutting rectangles out of ONE flat picture and sliding or darkening them in `coverLoop(t)` — nothing behind a moved piece, so it left a hole (the bell's dark square), split an object (half the laptop stayed while the man rose) or moved the ground (the oil reflection, shifted 95 px and wobbled); (2) the briefs asked for it ("cut-out layers at different speeds", "subject masks"); (3) the gate rewarded it — ≥ 10 % of pixels changing is cheapest by sliding a big area.
- Rule: the cover's picture comes from Seedream, its motion from **Seedance** (`engine/seedance.py`, image-to-video, first = last frame = the type-free plate, camera locked; `poster.py loop` lays the type back over every frame). The brief is `poster.json motion.action`: one or two physical verbs of the objects (the engine idles, smoke curls, a glint crosses the glass, the bell halves strike and rebound). Never parallax, a sliding crop, a moving ground or background, a zoom, a rectangle that opens as a window. Code motion is the fallback only, and moves only separately generated cut-outs (alpha PNGs) over a clean plate, or light. Gates: `poster.py loop` "no cut-out window" (biggest moving region < 92 % of its box) + "nothing slides as one piece" (no third of the frame translated ≥ 4 px as one piece) + named action; carousel "Cover motion honest" + "Cover motion reviewed" (`motion.review` "pass: …" after looking at loop-strip.jpg). Bad vocabulary V-07.

## E-091 · 2026-12-08 · Cover loops cut at 4 s, jumped back, froze; text boxes floated; the action was too small
- Symptom (editor, verbatim): "The animation on moving lady is good. However it abruptly ends on 4 secs without coming on the initial pose and form 4-8ssecs is weird cutting animation. Also some black boxes are being animated which is hovering up and down. I think animation should only be of the image/character/ and text umbers black boxes for texts should be stationary in a way that it does nt overlap with animation areas. Same with the whiskey scotch . the drink glass is animated with water being up and down and ends abruptly and then 4-8 secs are jittery parallax type animation only. Also the animation of water splashing is too less it should be moving weel else it will appear as stationary image. There is some issue in image coming back to original place at the end of second 4, maybe if we are able to perfectly we can just loop first 4 second again to put it in a seamless way."
- Cause (measured on postmarket-2026-12-08 and midday-2026-12-08): (1) Seedance 1.0 returns 832×1120 (3:4) and centre-crops a 4:5 plate to it (best match: 996 px of 1080 wide); `composite_clip` zoomed that back to 4:5, so every frame sat ≈ 8 % larger than the cover (clip Δ 19, the loop's own gate already failed) and the last 0.6 s dissolved back to the still — the "jump"/"parallax" at 3.4–4.0 s; (2) slide 1 then froze for 3 s (`hold`), so 4–7 s was a dead still; (3) `HIDE_TYPE_JS` hid the words but not the boxes behind them (`.tag {background}`), so Seedance animated the black chips; (4) the Scotch brief asked for "only the lantern flame flickers" — motion in 31 % of frames.
- Rule: the plate goes to Seedance padded to 3:4 (`loop-plate-sd.png`) and every frame is registered back onto the cover (`register_clip`); the take becomes ONE seamless unit (`loop_unit`: `motion.loop` cycle | pingpong) and slide 1 plays it back to back to ≈ 8 s with no hold (`carousel.py cover_loop_clip`); every box carrying words is hidden from the plate and laid back still; the action repeats, keeps moving and stays off the type. Gates: `poster.py loop` "seamless loop" (seam ≤ 2.5× a frame step), "moves the whole loop" (≥ 80 % of frames), "type clear of the motion" (≤ 15 %), "clip matches the plate" now ≤ 9 after registration; carousel "Cover loops seamlessly" (posts from 2026-12-08 18:00 UTC). SHAPES §5.

## E-092 · 2026-12-09 · An opaque plate was laid behind "Swipe →" on the cover
- Symptom (editor, verbatim): "This box is which agent doing is very odd. Not in middle of center … Can you incorporate the learnings not to repeat" (midday-2026-12-09: a butter 240×100 rounded box on the orange seat, bottom right).
- Cause: the poster page added `.swipeplate` to guarantee contrast for the carousel's own "Swipe →" overlay; the colorist's swipe ink (soft ink) was weak on the new orange seat, and a panel was the quick fix instead of a better ink or a calmer corner. The run record keeps roles, not per-file authors; poster.html was written in the build-now cover run (Flash coordinator, Opus poster-artist directing).
- Rule: nothing sits behind "Swipe →" — no plate, box, pill or scrim. Keep the picture's bottom-right calm in the Seedream prompt and set `slide 1 chromeColors.swipe` to the most legible approved token (ink on an orange/dark picture). Gate "No box behind Swipe" (poster.py, posters from 2026-12-09). COVER-PLAYBOOK §11.

## E-093 · 2026-12-09 · The Flash coordinator cost $0.71 on one post (cache reads of a huge context)
- Symptom (editor): "how come deepseek consumed so much of tokens and .7 USD for one post. It was supposed to be so cheap".
- Cause (studio/carousel-usage.json, midday-2026-12-09): run 1 = 104 requests, 24.5 M tokens, $0.19; run 2 (cover pick → slides 2–8 → loop) = 248 requests, 86.6 M tokens, $0.52. 99 % of the tokens are cache reads: Claude Code re-sent a ~350 k-token context on every tool call and nothing compacted it. Price is per request × context, not output (254 k out).
- Rule: the Flash run auto-compacts at 150 k (retired by E-094: the lean worker replaced Claude Code on Flash); builders read files by grep/ranges, not whole; heavy reading goes to a subagent whose context is thrown away. Watch: a post whose coordinator spend exceeds $0.30 gets a line in the run note.

## E-094 · 2026-12-09 · Flash still paid for one giant context; the coordinator burned Claude/Sol sessions
- Symptom: E-093's 150 k auto-compact capped the bill but every call still re-sent the whole run; the Sonnet fallback coordinator used 23 % of a session on one revise.
- Cause: Claude Code as the Flash harness carries the whole history plus CLAUDE.md/AGENTS.md (~53 KB) into every call; one coordinator context did everything.
- Rule: build-now runs planner + workers (`engine/planner_studio_run.sh`). The planner (Sonnet ⇄ Sol) reads only the job, the request, the command file and worker reports, and writes 15–40-line stage briefs. Each stage is `engine/flash_agent.py`: a fresh context, our own tool loop, append-only history (prefix cache hits), tool output ≤ 6 k chars, old results trimmed past 220 k chars, ≤ 45 turns. Copy style: the planner's per-slide copy brief quotes VOICE.md; it reads `engine/copy_lines.py` and fixes weak lines itself. Test: engine/test_flash_agent.py. The per-stage log (`flash-stages.jsonl`) shows calls and cached tokens; a stage over 40 calls gets split.


## E-095 · 2026-12-10 · Two failed revises cost three Claude passes each (planner ×2 accounts + Sonnet coordinator)
- Symptom: premarket-2026-12-10 revise: Sonnet planner 12 % of a session (60 min, two accounts) + Claude Sonnet coordinator 19 % + Flash $0.50; evening-2026-12-09 revise the same shape (17 % + planner). Both ended "failed".
- Cause: (1) a Flash copy stage wrote carousel.json in one reply, the reply was cut at the token limit and the stage ended "no report" twice → the planner blocked the job (correctly); (2) claude_run retried the blocked planner on the next account from scratch; (3) Bash's 10-min cap made the planner background long stages and poll them; (4) a planner exit 1 went to the Sol coordinator → Sol limited → the Claude Sonnet coordinator restarted the whole build on a post 8 slides in.
- Rule: flash_agent nudges a cut (`max_tokens`) or empty reply up to 3× and its system prompt says one edit per slide; the copy stage is two stages (2–4, 5–8); the planner runs with `CLAUDE_RUN_NO_FAIL_RETRY=1` and 30-min Bash timeouts, stages in the foreground only; studio_run.sh hands a planner failure to nobody (only "Flash unavailable", exit 3, goes to the Sol coordinator). Worker context trimmed earlier (140 k chars, tool output 4 k). Test: engine/test_flash_agent.py CutReplyTests.

## E-096 · 2026-12-10 · Flash spent most of its calls finding things, not doing them
- Symptom: Fed post $0.60 / 19 M tokens, HFCL $0.68 / 20 M against a $0.20 plan; postmarket-2026-12-10 revise = 17 stages, 552 calls, ~26 k tokens a call. Cost split ≈ 40 % new input, 35 % cached input, 25 % output: all three scale with the number of calls.
- Cause: every stage started blind (ls, cat carousel.json, grep color.json, read audit.txt) and ran one tool per call, each call re-sending the stage history; the planner also briefed whole stages just to render and report; only run totals were logged, so no one could see which stage burned.
- Rule: `engine/flash_pack.py` puts the post's context pack (folder, files, colour tokens, one line per slide, failing gates, commands; ≤ 5 k chars) at the top of every stage brief (flash_agent `--slug`, default $SLUG); the worker prompt asks for parallel tool calls and && chains; the planner plans ≤ 8 Flash stages, gives one stage a whole related job and runs plain commands (render, audit, digest, jobs.py) itself; each stage row (turns, tools, est_usd, output, thinking_chars) is kept in the run's measurement `per_stage`. With #301 (10 k context, 25 calls, $0.04 a stage, $0.20 relay cap). Test: engine/test_flash_agent.py PackTests.

## E-097 · 2026-12-11 · Tata Sons post shown with storybook cows; the editor's "use the leaders' faces" rule was never written down
- Symptom: evening-2026-12-10 (Tata Sons v. RBI) cover = a garden keeper with "no real person, no likeness", cows in the art; Noel Tata / N Chandrasekaran never appeared.
- Cause: the rule lived only in chat. Nothing in COVER-PLAYBOOK, AGENTS.md, the poster-artist brief or any gate carried it; §7c/§7d pushed the other way ("never a fake of a real person", "not a hard rule"), and the bookmark's storybook style steered the strategy.
- Rule: COVER-PLAYBOOK §7h + `studio/leaders.json` + poster-artist brief + AGENTS.md; gate "Business face" (carousel.py) fails a post (≥ 2026-12-11) that names a listed group with no `leaderFace` photo or reasoned `none`.

## E-098 · 2026-12-12 · Flash got cheaper but stopped finishing; Sonnet redid the work. The leader-face gate fired too late
- Symptom: after #301 (25 calls / $0.04 a stage) Flash cost fell to $0.02–0.11 a run, but 42 of 54 stages (12-10 → 12-12) stopped at the 25-call cap at ~$0.017 (less than half the dollar budget). The planner then did the work itself, so Claude went from ~15–45 % of a run's LLM tokens (12-09) to 75–95 % (12-11/12), revises at ~10 M Sonnet tokens / 20–22 % of a session. Half the posts since 12-11 stalled before the audit (premarket/postmarket-12-11) or ended with 10–12 failing gates. Separately, gate "Business face" ran only at the final carousel audit, after the editor had picked a cover.
- Cause: the call cap, not the budget, was the binding limit, and the planner's rule "on BLOCKED do the fix yourself" turned every capped stage into Sonnet work. The face check had no step before the cover options.
- Rule: flash_agent defaults 50 calls / $0.06 a stage (dollars are the cap; the call count only stops a runaway), relay cap $0.40 a run (model-routing budget_usd); a capped stage reports CONTINUE with the files it changed and its last note, and the planner runs one `-cont` stage instead of redoing it (its own fixes ≤ 3 small edits). Watch `python3 engine/claude_share.py`: Claude ≤ 25–30 % of a run's LLM tokens is the target. Leader faces: `engine/leaders.py` is the one matcher (30 groups, face names match too); `poster.py concepts` stops a carousel cover whose cover-strategy.md names neither the leader nor a `No leader face: <reason>` line; the Flash context pack prints "Leader face REQUIRED"; carousel.py's gate uses the same check. Tests: engine/test_leaders.py, engine/test_flash_agent.py.

## E-099 · 2026-12-13 · The 11th's posts sat 35 h; Flash still looped at 50 calls
- Symptom: premarket/postmarket-2026-12-11 blocked at the strategy stage (Flash cap) before any cover option existed; nothing retried them until 12-13, and the 60-min cover auto-pick never fired. Re-run with 50 calls, copy and compose stages still hit 50 (and their -cont) without finishing.
- Cause: (1) autoqueue continues chat jobs only and the cover auto-pick needs a "COVER OPTIONS" block, so a GitHub job blocked by a worker limit had no restart; (2) flash_agent trimmed every call once past 40 k chars and kept only the last 4 tool results, so the worker forgot what it had read, re-read it until the cap, and each cut broke the prefix cache.
- Rule: `jobs.py autoqueue` → `worker_stall_retry`: a GitHub job blocked by a worker limit (not an editor question) for 30 min is queued as a build-now `resume` with the hand-over, once per checkpoint, ≤ 3 times, posts ≤ 2 days old. flash_agent trims once at 100 k chars down to 55 k, keeps the last 10 results whole and a 160-char head of older ones; each stage row now logs `repeats` and `last_calls`. Several leader faces per company: studio/leaders.json roles + `for` words, `leaders.py suggest`, leaderFace as a list (§7h). Tests: engine/test_jobs_stall.py, engine/test_flash_agent.py, engine/test_leaders.py.

## E-100 · 2026-12-13 · Captions carried credits, paths and a letter-per-line tail; the flow-chart footer didn't look like our logo
- Symptom: gold-rebound's caption ended "Statue artwork: the editor's supplied image (studio/editor-assets/…)"; midday-2026-12-12's caption ended in one character per line ("T R M g z …"); other captions carried Wikimedia credits and bookmark ids. The flow-chart reels signed off with a black "R" badge + small wordmark.
- Cause: carousel.py appended the poster's `credits` (and CC-BY music credits) to the caption, looping over `credits` as a list. When it was a string, every letter became a line. Nothing checked the caption. The flowviz brand block was a placeholder badge.
- Rule: no credits, sources, paths or links in any caption (they stay in poster.json / notes.md). `engine/caption.py` cleans captions when caption.txt, the RM Inbox preview and the poster registry are written. Gate "Caption" (posts from 2026-12-13): first sentence ≤ 125 chars, a hook not a "Topic: facts" label (engine/CAROUSEL.md § Caption). Flow-chart footer = the editor's logo in small (red disc, ₹, rule, serif caps), colours from engine/brand.json `logo` (the editor's own palette, injected at render, not a post colour). Tests: engine/test_caption.py.

## E-101 · 2026-12-14 · The 11 December posts: overlapping headers, run-on paragraphs, art under text, briefs printed, one picture cropped four times, an "RM" disc for a logo
- Symptom (editor): the kicker/date label sat on the wordmark ("Act II · The close" at 78 px under the 58–98 px wordmark; "11 December · Open" over it on the pre-market cover); Nifty and Nifty Bank in one five-line paragraph; Brent/Fed/consequences as a nine-line run-on; the motorcycle under the Eicher text (1.1:1); slide 5 Swiggy with headline, figure, portrait frame and riders all on top of each other (every line < 2:1); "NOTES — the stage stays open on the numbers" and "GOLD POOL · AUTOS" printed (they were the follow note and the art brief); the Tata file sandwiched between a text band and two strips; the cracked-ice slab picture on slides 2, 5 and 6 (crops of one Seedream image) and a metaphor where a market picture belonged; the end card's "RM" disc in place of the logo; no line under any headline saying what it means.
- Cause: every bespoke slide page invented its own structure (top: 78 px everywhere, free paragraphs, free picture placement), and Flash builders copied briefs into the page. Spacing measured only the page, never the engine wordmark over it; no gate read text over pixels, printed words against the script, picture reuse, or the logo. The spacing gate did fail, but nothing stopped a cheaper model from shipping the slide.
- Rule: `studio/SLIDE-GRAMMAR.md` — one structure decided once by the planner (Sonnet/Sol) in carousel.json (`dek`, `block` + items, `picture`), filled by builders with `engine/runtime/grammar.css`; a slide failing twice goes back to the planner. Post-market slides 6 (numbered) and 7 (bullets) are permanent. The end card draws the editor's logo (`carousel.py brand_logo`). Gates (posts from 2026-12-15, floor): Header band · Headline + dek · Paragraphs · Body block · Text on clear ground · Picture sandwich · Script words only · One picture, one slide · Picture plan · Close format (`engine/grammar.py`) + Brand logo (carousel.py); poster.py COVER_BAR 124 and the cover dek out of the cover budget. Calibrated on postmarket/premarket-2026-12-11 (every note above fails; the liked slides 6 and 7 pass on text). Tests: engine/test_grammar.py.

## E-102 · 2026-12-15 · Flash budgets built nothing; the money went to reasoning and re-reads, not to work
- Symptom (editor): "we created budget of flash calls per session so that tokens are consumed less however it ended up with nothing gets constructed". On 2026-12-15 pre-market, midday, post-market and evening all blocked ("Flash hit its 750k token cap in facts-plan / cover-options / fix-1"); no post finished. Finished posts of 10–12 Dec cost $0.36–0.81 of Flash.
- Cause: the stage/run caps counted raw tokens (cached re-reads at full weight) and stopped stages at $0.03-0.06; the redo runs then paid again for the same discovery. The ledger (129 stages, $1.35, 10–15 Dec) shows where the money went: output 44 % (about half hidden reasoning), uncached input 37 % (incl. a compaction every ~22 k chars, each re-sending the history at full price), cached re-reads 19 %; 910 of 4,224 calls (21 %) repeated an earlier call.
- Rule (editor: "Token economics doesn't mean we put up a gate … remove all gates/budget"): no budget, ceiling or call cap anywhere on Flash (relay, worker, planner, jobs). Economics by design in engine/flash_agent.py: reasoning only on a stage's first call and after a failure; old reasoning dropped from the history; a repeated identical read/grep/command answers with a pointer to the earlier result; `edit` answers with the changed lines; one rare deep trim, no rolling compaction. The only stop left is a loop guard (the same call asked 5 times = stuck, not spent). Target $0.20 of Flash a post as a yardstick: `python3 engine/edition_budget.py report`; each run prints its Flash cost. Tests: engine/test_flash_agent.py, engine/test_edition_v23.py.

## E-103 · 2026-12-16 · Every post of the day blocked on "Flash relay HTTP 400"
- Symptom: pre-market (slide-build), midday and post-market (cover-concepts) all blocked with "Flash relay returned HTTP 400" on every retry; short stages (menu, flowviz, facts, plan) finished.
- Cause: E-102 (2026-12-15) dropped old reasoning from the history AND switched reasoning back on after a failed tool call. In a running tool loop, a thinking-enabled request whose earlier assistant tool_use turns have no thinking block is invalid → 400. So the first failed command in any long stage killed it; the 400 fallback then dropped the `thinking` field (the model's default kept reasoning on) and 400'd again. The response body was thrown away, so the reason never reached the logs.
- Rule: reasoning only on a stage's first call; `flash_agent.call` refuses to enable it once an assistant turn is in the history; after a failure the worker gets a one-line "say why, then fix it" nudge instead; a 400 retries with reasoning explicitly disabled; every HTTP error prints its body. Test: engine/test_flash_agent.py FailureMidLoopTests (a strict fake relay that 400s exactly like the API).

## E-104 · 2026-12-16 · Cover headline printed over the art; "unblocked" covers re-queued their auto-pick on every kick
- Symptom: evening-2026-12-16 cover had a 930 px headline and 640 px dek running across the art column (left card showed no art, only its alt text); postmarket/evening sat at "choose a cover option" with a pending auto-pick that never ran, and postmarket got two.
- Cause: (1) layout sized text wider than its cream column and no gate compares text boxes with the picture. (2) `jobs.ts()` parsed only `…Z` stamps; build requests carry IST `+05:30`, so it read them as 1970 and the "pick already queued for this checkpoint" check in `cover_pick_fallback` never held. The job's unblock is also never committed (only studio/schedule is), so each kick picked again.
- Rule: `ts()` parses offset stamps; the fallback skips a post that already has a pending/running auto-pick revise. Cover text sits in its own zone, never over the picture (SLIDE-GRAMMAR); the art is upscaled to its shown size. Check: audit gate "Text over art" still to add in poster.py.

## E-105 · 2026-12-16 · Lazy writing passed every gate: mood headlines, repeated figures, glued definitions, "paid this"
- Symptom: premarket-2026-12-16 ("Heat leaves the chip", "The Fed is the US central bank" after a line that never named the Fed, Nifty/GIFT figures in the dek, the rows and again on slide 7) and midday-2026-12-16 (Rico Auto: "Freight burned the profit", "Rico Auto Industries Ltd paid this", "Rico Auto Industries Ltd" on every line, slide 5 restating five figures) shipped with audit PASS and the desk's own "Cold read: PASS".
- Cause: our own rules produced the slop. The copy draft (edition.py) ran on Flash with a prompt that said "explain jargon at first use" and a check that the word "central bank" sat beside "Fed" (→ a glued dictionary sentence) and that the `who` phrase appeared verbatim (→ "Indian investors: …"). The full-name gate wanted the legal name on every line. The checks only counted things; nothing asked whether a headline named anything, whether a figure was said twice across slides, whether "this" pointed at a named thing, or whether a reader who never saw the brief could follow it. The desk's cold read knew the story.
- Rule: headlines hold a name or a number; one home per figure in the post; plain words or an in-sentence explanation, never "X is the Y"; "this/that" after the thing is named; the legal "Ltd" name once, then "Rico Auto". Claude Sonnet writes the copy draft (Flash only as fallback) with the editor's before/after pairs (studio/COPY-LESSONS.md, grown by the learner from every critique). Check: `engine/editorial.py check <slug>` before render, gate "Writing: named, one home, no gloss" in carousel.py, gate "Header band clear in art" (the pre-market slides printed the wordmark twice), and the fresh reader `engine/cold_read.py` (a separate Sonnet that sees only the exports, bound to their hash; jobs.py done needs its PASS) from posts dated 2026-12-17.

## E-106 · 2026-12-17 · Flash cost $7.95 in a day (posts $1.5–2.8) once the call caps were gone
- Symptom (editor): "Audit why deepseek token got exhausted so much in yesterdays post. We had lowered it to .20 to .10 usd per post." 2026-12-16: 5,088 Flash calls (850 on 12-15), 16 stages over 100 calls, the longest 646 (midday fix-1, $1.32); 43 k cached tokens a call (15 k before); $1.62 with no stage row; postmarket stopped on HTTP 402 (balance empty).
- Cause: E-102 removed every call cap, so stages ran until done, and every call re-sends the stage's history: cost grows with the square of a stage's calls. `trim()` only shortened tool results; the worker's own commands and notes stayed whole, so past ~100 calls the history could not get under its target and the "rare" trim fired on nearly every call (simulated 299 of 400), breaking the prefix cache each time (3 k uncached tokens a call vs 1 k). Fix stages chased the same gates with no end; re-runs redid facts; the freshness review on Flash (which cannot see images) took 278 calls; a 402 or a killed stage exited before writing its row. The $0.10 days (12-12/13) were cheap because stages were cut off unfinished (E-098), not because finished posts cost that.
- Rule (no budget, nothing stops the work): flash_agent hands a stage to a fresh context every 50 calls (`economics.handover_calls`, RM_FLASH_HANDOVER): the worker writes a hand-over, the stage continues on pack + brief + note. The trim is deep (90 k → 36 k chars) and also shortens the worker's own old calls; a history it cannot trim hands over instead. A gate failing 3 audits in a row inside a stage is sent back to the planner ("SEND BACK: <gate>", row `sent_back`). The context pack lists what is already done on disk and gives reader roles their material (freshness: the measured `sameness.py` checks, never decoded image bytes; desk: every printed line). The planner splits fixes by gate family and never re-runs facts/picks when notes.md exists. Every stage row is written in `finally` (402, crash, SIGTERM) and the run log prints long stages and spend outside stage rows. `engine/flash_balance.py`: below $1 a build starts on the Sol coordinator instead of running dry; below $5 the run note says top up. Measured by replaying the old and new worker against a prefix-cache relay calibrated to 12-16 (83 calls $0.056 vs $0.055 real, 312 calls $0.58 vs $0.53): 312 calls $0.58 → $0.16, 646 calls $1.91 → $0.33, flat ~$0.0005 a call. Report: studio/FLASH-COST-AUDIT-2026-12-16.md. Tests: engine/test_flash_agent.py HandoverTests, GateGuardTests, RowAlwaysWrittenTests, PackDoneTests, BalanceTests.

## E-107 · 2026-12-17 · Cover headline lines sat inside each other ("the heading of this cover was not readable")
- Symptom (editor, postmarket-2026-12-16 cover): "The EU pact ghosted India. The Sensex fell 861." in Archivo condensed, three lines whose ascenders ran into the descenders above ("ghosted" over "India", "fell" over "861"). The poster audit passed.
- Cause: the builder set the headline `line-height: .64` (118 px type on 75 px lines). No gate measured leading; "Cover typography" checks the grid and stroke width at 360 px, not the space between lines. The dek also repeated "861", which the readability gate only flagged once the dek moved.
- Rule: wrapped mixed-case lines need line-height ≥ 0.9 × size (≥ 0.82 for all caps without descenders). The poster measure records each text's `lh`; gate "Leading" in poster.py (posters created from 2026-12-17). Fix on the cover: leading 0.92, headline 100 px (two lines), dek without the repeated 861 (one home per figure, E-105).

## E-108 · 2026-12-17 · A finished post cost $1.5–2.8 of Flash instead of ~$0.20 (editor: "earlier it was .20 usd")
- Symptom: 2026-12-16 posts cost $1.49–2.78 of DeepSeek each; five fix stages took 1,606 calls and $2.53 (midday fix-1 alone 646 calls, $1.32). The cheap 14–15 Dec runs had stopped at caps before finishing; finished posts on 10–11 Dec cost $0.43–0.81.
- Cause: every worker wrote its own ~200-line build/make_pages.py per post (the day's two were ~90 % the same) and fixed the mechanical gates (header contrast, spacing, paragraphs, text on ground, follow footer) by hand, rendering and auditing after each edit.
- Rule: the engine builds the slide pages (`engine/compose.py <slug> --audit`, mechanical gates pass by construction) and fixes what a rule can settle (`engine/autofix.py <slug>`, run by the planner after the first render); a fix stage batches all its edits and renders once; every run's stage rows are kept with the post and summarised in the run note (`engine/stage_report.py`, long stages flagged). Checks: engine/test_compose.py; gate "Fresh build" leaves engine-composed pages out (engine/sameness.py). No cap or stop was added (editor 2026-12-15).

## E-109 · 2026-12-18 · the 60-min cover auto-pick still came at 87 min
- Symptom: premarket-2026-12-18 blocked for cover options at 07:27 IST; the studio's pick was queued at 08:55 (87 min).
- Cause: the pick ran only on clocks: build-now's :11/:41 cron (GitHub ran 2 of 48 that day), hourly schedule.yml, the 2-hourly kick.
- Rule: a build that ends on a cover block starts `cover-timer.yml` (jobs.py pickwait → sleep → engine/pickdue_push.sh → build-now),
  so the pick no longer depends on any cron. Test: engine/test_jobs_stall.py test_pick_wait_seconds.

## E-110 · 2026-12-18 · DeepSeek cost $0.68–1.39 a post against a $0.20 budget
- Symptom: premarket-2026-12-18 billed $0.77 for 1,432 Flash calls; the two fix stages alone 585 calls. 12-16 posts $0.68–1.39.
- Cause: workers worked as shell programmers (throwaway Python heredocs, render-audit-edit loops) and nothing bounded a post's spend;
  the $0.20 target was a yardstick only, and the stage estimates used a price table 1.75× the bill.
- Rule: one DeepSeek budget per post across all its runs (engine/post_budget.py, billed spend + calibrated live estimate), enforced
  in the relay (HTTP 402 budget_exhausted); repairs by engine/repair.py first (no-AI + one tool-free call per slide, figures locked,
  ≤ 2 attempts); a worker fix stage needs the repair hand-on and stops at 40 calls; mandatory gates in studio/audit-classes.json.
  Tests: engine/test_post_budget.py.

## E-111 · 2026-12-18 · Codex login died silently; posts parked as "a usage limit", RM Inbox Codex bars frozen
- Symptom: midday, post-market and evening 12-18 parked "Codex reached a usage limit"; the Codex card still showed 14 Dec.
- Cause: OpenAI rotates the refresh token on use; every hosted run wrote CODEX_AUTH_JSON into a temp CODEX_HOME and threw the
  refreshed login away, so the stored one went stale (~14 Dec). Auth failure was recorded as a 12 h "reset", and the usage
  reader (access-only) published nothing when the login failed, so the app kept the last good reading.
- Rule: engine/codex_auth.sh carries a refreshed login through the job and a separate step saves it back to the secret
  (RM_SECRETS_TOKEN, fine-grained, Secrets read+write); an auth failure writes /tmp/codex_auth_failed and build_now.py says
  "Codex login expired"; provider_usage publishes reason "login" and RM Inbox shows the renew hint. Test: engine/test_codex_auth.py.

## E-112 · 2026-12-18 · A mid-session index figure shipped as "17 Dec close"; fact checks verified 0 of 9 facts
- Symptom: premarket-2026-12-18 slide 2 said "Nasdaq +3.86% 24,353.43 (17 Dec close)"; the close was 24,420.18, +4.14%.
  The discovery bench verified 0 of 9 facts (5 single, 4 no match, even against the cited source).
- Cause: Mint and ET both printed the same pre-close reading, so two-source agreement passed it; fig_meaning wanted the
  exact digits ("4.1%" ≠ 4.14%) and the exact name ("FIIs" ≠ "foreign portfolio investors", "Nifty" ≠ "Nifty50").
- Rule: a dated index close (second_source.corroborate, Yahoo) decides that index's level and % whatever the news said —
  a mismatch drops the fact; a text may round its source (never add digits); names fold through fig_meaning.ALIASES.
  Tests: engine/test_fig_meaning.py, engine/test_second_source.py test_close_overrides_news.

## E-113 · 2026-12-19 · A post marked done with 7 failing gates; one 555-call stage; a budget note blocked a post
- Symptom: midday-2026-12-19 closed with Edition copy (a figure no fact held), Follow slide 3, Script rulebook and Type case
  failing — all readable from carousel.json before any render; evening-2026-12-18 ran one facts-plan stage of 555 calls and
  then blocked itself at $0.317 on an advisory budget.
- Cause: those checks ran only in the final audit, after the art was bought; `done --force` passed everything; Flash stages
  had no per-kind limit, no idle stop, and research and planning shared one stage; "BUDGET" was still a block reason.
- Rule: `engine/preflight.py <slug>` runs the spec-only checks before the first render (planner prompt); a FINANCIAL line
  blocks `jobs.py done` even with --force; flash_agent refuses a facts+plan stage, observes per-kind limits
  (model-routing `stage_safeguards`), stops at 150 calls or 25 calls with no progress; `jobs.py block` refuses a budget
  reason while `budget.enforce` is false; FTSE and other market acronyms join carousel.ACRONYMS.
  Tests: engine/test_preflight.py, engine/test_flash_agent.py SafeguardTests, engine/test_post_budget.py Advisory.

## E-114 · 2026-12-19 · Checks only at the end, "done" meant "published", the planner re-read 21k tokens a turn
- Symptom: a post closed as done with 7 failing gates and RM Inbox showed it like any finished post; a worker could write
  facts and plan in one stage under a new name; one failure repeated until the idle stop; the planner spent 21–69 % of a
  Claude session a post.
- Cause: preflight was an instruction, not code; one status for built and ready; stage separation went by stage name only;
  the planner works as an agent loop with the house rules re-sent every turn.
- Rule: carousel.py runs preflight `--fix` before every full render and refuses a financial line; `preflight.py --visual`
  measures cover/slide pages with placeholder art before Seedream; jobs.py done writes `ready` / `needs-repair` (+ issues),
  `published` by command, shown in RM Inbox → Studio; done also needs an audit newer than carousel.json; flash_agent refuses
  a plan write in a stage that wrote facts (any name) and stops on the same failure 3 times in 5; the editorial coordinator
  (engine/editorial_coordinator.py, off) plans the post in 1–3 bare calls (claude_run.sh CLAUDE_RUN_BARE, codex_run.sh
  CODEX_RUN_BARE: no tools, no CLAUDE.md/AGENTS.md). Tests: test_preflight, test_flash_agent LoopGuardTests, test_recovery,
  test_editorial_coordinator.

## E-115 · 2026-12-19 · Spend on "failed" runs, a dashboard gap of 18.8 %, stale jobs that never died
- Symptom: DeepSeek's dashboard showed $0.85 for 19 Dec while the repo recorded $0.69; $0.42 of it sat on "failed" runs.
  midday-18, postmarket-18, midday-19 (and premarket-18) failed at the very end on "Record the Seedream artwork path before
  finishing." after all their spend; evening-18 died at its budget; 21 open/blocked jobs from 1–18 Dec stayed listed.
- Cause: the finishing gate read only `seedreamAsset`, which the workers rarely write (the page's `art` / `coverTest.base`
  already pointed at the verified file); the old reconcile used IST dates while DeepSeek bills China days (UTC+8) and
  benchmark workflows spend from the same key outside the ledger; "failed" mixed recovered work with waste; nothing ever
  retired a stale job, and build-now retried a died runner's request three times regardless of the post's history.
- Rule: seedream.cover_source takes the cover's Seedream path from `seedreamAsset`, else `art`/`art.src`/`coverTest.base` when it
  sits in the cover's assets/seedream folder (real misses still fail); `jobs.py reap` (hourly schedule + kick) marks open or
  blocked jobs dated > 3 days dead — never retried, never listed; build-now buries the studio's own retries (auto-resume,
  stall-retry) once the job is dead, the post failed 2 runs or spent 2× the $0.20 advisory (an editor request always runs; the
  cover auto-pick always runs); `spend_audit.py day` reconciles each China billing day: production · repair · failed-recovered ·
  failed-wasted · testing · unattributed, alert over 5 % or $0.02; usage.yml keeps a 35-day balance history and reads it at
  21:34 IST. Tests: test_dead_runs.

## E-116 · 2026-12-19 · A repair made the post worse and kept it; Sol's first production call failed with no reason
- Symptom: evening-2026-12-19's cold-reader correction hit the 150-call stop and left 11 failing gates where it found 9, and that
  half-revised export stayed as the post; the coordinator's Sol call failed (Sonnet took over) and the ledger had only "failed 1".
- Cause: corrective worker stages edit the live post with no copy of the last valid version; the role server ran the
  coordinator's Codex call on the planner's live CODEX_HOME while the planner's own turn was running (the bench never did);
  the coordinator's row kept counts, not the failing call's exit and message.
- Rule: flash_agent snapshots the carousel and its cover (not the bought pictures) before any corrective stage (fix, repair,
  correct, cold, mandatory, revis, polish) and restores it when the stage's own audit shows more failing gates (status
  rolled-back, report "ROLLED BACK"); the coordinator's Sol call gets its own Codex home with the current access token and no
  refresh token; coordinator.jsonl keeps every attempt (provider, exit, seconds, error, fallback). Tests: test_dead_runs.
- Correction to E-115: the dashboard draws days in the browser's local time (19 Dec's 23:30 IST bar holds the evening run), so
  spend_audit.py reconciles IST days by default (`--tz cn` kept) and usage.yml reads the balance at 00:04 IST. The $0.69 China-day
  match was a coincidence. evening-2026-12-19 has no bill (the balance was topped up mid-run), so its $0.573 is an estimate; the
  dashboard's evening bars read ≈ $0.31.

## E-117 · 2026-12-19 · A cover plan that could never pass "Editor art kept"; a workflow file that did not parse
- Symptom: Essar's cover (evening-2026-12-19) chose an editor picture, then had Seedream redraw it as a generated plate; the
  finish gate "Editor art kept" failed and a 40-turn fix changed nothing. Separately, usage.yml broke on an unquoted
  `Accept: …` in a plain run line and every balance reading stopped until PR #375.
- Cause: nothing checked, before money was spent, that the plan's chosen editor picture is the art itself (the gate wants a
  visible `<img>` of the editor's pixels in keep and reimagine modes); the option's coverTest never reached poster.json; no
  test parsed the workflows.
- Rule: creative_director.problems() rejects, before any purchase, an editor picture used only as a Seedream reference, an
  option without `coverTest.artwork {offered, chose, why, taste}` or a mode, `artwork.chose` ≠ the editor art.src, and a
  reimagine without `language {medium, kept, fresh}`; cover_build.finish() carries the option's coverTest into poster.json and
  sets `base` to the art. engine/test_workflows.py yaml-parses every workflow (jobs, triggers, no run line read as a mapping).
  The creative bench records each call's problems (`first_pass_rate`).
- Correction (C2 bench, same day, first pass 2/9): the gate reads `coverTest.artwork.chose`, so an editor picture is either the
  BASE (chose = art.src, keep|reimagine) or TASTE only (chose null, may be a Seedream ref, mode own); the first rule also banned
  taste refs. The engine now settles the bookkeeping itself (`normalize`: chose = an editor art.src, mode keep unless the answer
  describes a reimagine), and a copied-seed problem names each clashing token and its ΔE. Re-measured as C3.

## 2026-12-19 · Evening cover stall and empty paragraphs
- Essar's saved poster showed a generated plate without the required visible editor base. A correction spent
  40 turns without an edit. Different shell commands counted as progress. Track cover source changes separately.
- The archived export has empty paragraph lists on slides 5 and 7. Structured planning must keep approved
  headings while completing the bodies. Reject a copy repair if composition fails or the audit regresses.

## E-118 · 2026-12-23 · Old audits passed crashed renders; dead runs paid again or blocked for good
- Symptom: a crashed render was accepted on the last run's PASS. A run that died after Opus answered asked Opus again. A saved
  "running" checkpoint blocked every later run. A post planned again kept the last plan's pictures (test 11 of
  premarket-2026-12-22: a gold-loan counter under "Capri Global raises money"). A second cover pick was skipped as done.
- Cause: audit.txt was read whoever wrote it; no record between "asked" and "saved"; a dead run was judged by file mtime, which a
  checkout resets; later stages were outdated only in the memory of the run that redid an earlier one; pictures were named by slide.
- Rule: render() deletes the old audit first. Every structured model call goes through `engine/paid_calls.py`; Seedream and Seedance
  write a note before the request leaves. An unknown outcome is never asked again in the same run, and asked once more by the next.
  Checkpoints carry their request, run and time. A changed brief gets a new file name; a slide with a new story drops its picture.
- Check: `engine/test_failure_paths.py`.

## E-120 · 2026-12-23 · A failed picture review locked the post; repairs could not touch the line that failed
- Symptom: premarket-2026-12-22 could not pass its render whatever changed. In tests 4 to 6 the copy repair was refused each time
  ("field 'heading' is locked") and a DeepSeek worker loop followed. A failed render or review ended the controller.
- Cause: any `sameness.md` without a current PASS makes "Sameness review" a ✗; the render refuses every ✗, and the new review is
  only paid for when no ✗ stands. Sol's headline and dek were locked against every repair, also when they were the defect.
- Rule: a review that failed is retired before the next render. A locked field opens when the finding names it;
  its figures stay. A failed render, loop or review gets one limited round (`engine/repair_round.py`), then the run reports what is
  left by owner. A refused picture or loop is bought again once, told why; the second review looks at the changed slides
  (`engine/recheck.py`). A provider outage is no failure of the work: the stage waits and runs again alone (`provider_ready.outage`).
- Check: `engine/test_repair_round.py`, `engine/test_recheck.py`, `engine/test_provider_wait.py`.

## E-123 · 2026-12-23 · Old job files merged every branch, before its tests had finished
- Symptom: PR #437 landed on main by itself on 2026-12-22, minutes after main was merged into its branch and before any build had run on it.
- Cause: automerge.yml read every job file of the branch. premarket-2026-11-30 and postmarket-2026-12-03 keep `merge_requested` for
  good, so any push touching studio/jobs, studio/schedule/build or studio/palettes merged the whole branch. Nothing looked at tests.
- Rule: `engine/automerge.py` counts only what the branch itself changed since main: a new `jobs.py merge`, a build request newly set to
  pending, or a kick. If the branch changes code, its engine tests pass first (on that commit, merged with main), and the tested commit
  is what lands. Runs, requests and kicks without code land at once, as before. A failed test leaves the branch alone.
- Limit: a push runs the workflow file of the pushed branch, so a branch cut earlier keeps the old behaviour until it has this change.
- Check: `engine/test_automerge.py`.

## E-119 · 2026-12-23 · A post's usage was missing its largest part, and "one call" was several

**Symptom.** premarket-2026-12-22's scorecard said "13 Codex calls, 13 unread"; its receipts held one Sol call. Builds that Sol
directed through `planner_studio_run.sh` from the night of 19 Dec said "Codex unavailable" with no tokens, while builds measured on
the other path used 3–22 million Sol tokens each. Step rows for the plan, creative and review calls carried no tokens or turns. The
Sonnet review was one invocation but opened its files with the Read tool over several model requests, and could have read the facts
before its "blind" answer. Fresh test runs read the first ten saved articles, which were an earlier run's.
**Cause.** `codex_run.sh` measured itself only when `RM_CODEX_USAGE_LOG` was set, and the planner never set it. The role server
measured its calls but its replies left the numbers out. The reading order was a sentence in a prompt. `fact_pack.sources` only appends.
**Rule.** Every model call returns its usage with its answer, and an unread meter is reported as unread, never as zero or "ok".
`python3 engine/post_cost.py <slug>` is the one total for a post (every run, revision, cover pick and recovery; report only). What a
reviewer must not see yet is not sent yet (`engine/claude_stream.py`). A stage redone fresh rebuilds its list of sources.
**Checks.** `engine/test_post_cost.py`, `engine/test_inline_review.py`, `engine/test_fresh_sources.py`.
**Also (reports).** Run 1 of test 11 made 4 DeepSeek requests, and its error text read "502 Flash calls · $0.25": the post's total since
the morning. The scorecard showed an earlier run's 33,422 Claude tokens. Now a run's report holds that run only, spend is kept beside
the error (`cost_note`) and never inside it, tests are totalled apart from production, and
`python3 engine/post_cost.py --finished 2026-12` gives the cost per finished post with the failed ones included.

**Also (too few stories).** Run 3 of test 11 stopped with 2 usable facts while ranked candidates sat unread, and the check counted
facts, so two facts from one article passed as two stories. `engine/reserve_stories.py` counts different stories, reads the next
ranked articles in one extra DeepSeek call (new keys, old rows untouched), then allows a 7 or 6 slide pre-market post; post-market stays
at 8. Checks: `engine/test_reserve_stories.py`, gate "Format slides".

## E-124 · 2026-12-23 · A new post on the controller could not wait for the editor's cover, and the tap bought the cover call again
- **Symptom** (offline rehearsal of premarket-2026-12-23, before any live run): the cover options showed, but the request ended "failed"
  and the 60-minute studio pick never fired. A tap then re-ran the Opus cover call and the options; a Retry after a failed render too.
- **Cause:** the planner used to start the job record, so a brand-new post had none and `jobs.py block` refused, unread. `same_inputs`
  compared notes.md and cover-spec.json, which later steps rewrite (GIFT Nifty read again at the tap, the cover's HOOK, type fitting).
  Tests on premarket-2026-12-22 could not show it: that post has a job record and takes the studio's pick.
- **Also:** slide 2's words were checked before the GIFT Nifty sentence went on (test 13: 54 of 50 words after a "valid" answer).
- **Late, repeated or changed pick:** the loop stage wrote the clip into carousel.json without listing it, so a second tap (or any later
  run) rendered, animated and reviewed the finished post again. Two different taps each built a whole post, and a retry of the older one
  put its cover back. A changed cover kept the old cover's clip, and "Cover moves" passed on it. Now the latest tap wins
  (`produce_end.wanted_pick`), the same tap again runs no paid stage, and a changed one redoes the cover, render, one clip and the review.
- **Rule:** the controller starts the job record itself and a pick that cannot ask the editor fails; a file several steps write is never
  a reason to re-buy an earlier step; a slide's words are counted as they will be printed. Checks: `engine/test_live_pick.py`.

## E-121 · 2026-12-23 · Midday and evening still ran as agent loops; one failure after the cover pick re-read the whole post
- Symptom: midday-2026-12-21 made 835 DeepSeek requests (386 for facts, plan and copy). evening-2026-12-21's step after the cover pick
  used 22.4M Sol tokens in 81 tool calls. A post-market post on the controller would have read the morning's stories.
- Cause: the controller only knew the pre-market's start (candidates.json, a roundup), and anything it could not finish went to a
  planner, also when only code-run stages were left. `fact_pack.candidate_urls` read `candidates.json` for every edition.
- Rule: an edition differs in its start, never in a copy of the stages (`engine/edition_flow.py`). After the cover pick a failure on
  those editions stops with its stage named; Retry continues there. A rule the plan can meet is asked for in the plan call.
- Check: `engine/test_edition_flow.py`, `engine/test_edition_plan.py`.

## E-122 · 2026-12-23 · The cover call was the largest cost of a post, and half of it was avoidable
**Symptom.** Test 15 of premarket-2026-12-22: Opus used 58,385 of the run's ~80,000 text-model tokens. Call 1 took 6 requests, because it
opened its three sheets with the Read tool. Call 2 (14,205 tokens) only took "#C9C0F7" out of two picture prompts.
**Cause.** A hex in a prompt was a check for the model to fix, not for code; a repair had to write the whole answer again.
**Rule.** What code can settle never costs a call: `creative_director.named_inks` turns palette hexes into token names and drops a hex that
sits beside its colour word (every post). Switch `13_lean_creative` (test slug only until measured): sheets travel inside the message,
one request, and a repair returns only the changed parts, laid over the answer and checked again as a whole.
**Also (what a call is sent).** Every controller call was rebuilt offline: none carries an earlier conversation, repository instructions or
shell output. The lean cover brief drops repeats (source columns, ids inside paths, long example text): 19,079 → 14,370 characters.
**Also (one run, one count).** The scorecard of a run reads the provider receipt (test 15: DeepSeek 4 requests, Claude 3 %; the card had
shown neither), and `run_report.reconcile` sets the metered requests against the stage records, with ✗ where they differ.
**Check.** `engine/test_lean_creative.py`; `python3 engine/run_report.py <run>` shows requests and tokens per stage.

## E-125 · 2026-12-23 · A brand-new post could not finish on the controller, and each stop came after the pictures were paid for
**Symptom.** Tests 11 to 15 of premarket-2026-12-22 each stopped at a new failure. A rehearsal of every stage after slide copy, with
stand-ins for the paid answers, found the rest in one pass, on the saved post and on a new one: no poster.json (both covers bought
first); slide 1 without `poster`; slide 3 without slot, `textOn`, `coverEcho`, `followCarrier`; the end slide without its second line;
a cover figure ("8%") missing from slide 1's fact, and cited to "8 crore shares"; a three-sentence dek; a fully emphasised cover line
read as overlapping the next; the plan's rehook gone once the slide words were rewritten; "AMD" printed "Amd"; slide colours of the
last palette kept after a new creative call; an art stage that passed with a picture missing; and `jobs.py done` asking for a
slide-review.json that nothing wrote. Refused slide
pictures passed too: the art stage said done, and the render's gates passed eight slides with no picture on them.
**Cause.** Fields the old planner agent wrote by hand had no stage of their own, and the test post still carried its old ones, so the
tests never showed it. Checks ran at the render that needed no picture.
**Rule.** Before a paid test or a controller change goes live, `python3 engine/rehearse.py <slug>` and `… --fresh` reach `done`. What a
live test still finds goes into the rehearsal's inputs or into `engine/test_fresh_post.py`. A field a gate reads has a stage that
writes it; a check that needs no picture runs before the purchase.
**Check.** `engine/rehearse.py`, `engine/test_fresh_post.py`.

## E-126 · 2026-12-23 · A run after the slide pictures bought the Opus cover call again
**Symptom.** Offline rehearsal of brand-new midday and post-market posts: every run that started after the `art` stage ran `creative` again.
**Cause.** `cover_build.finish` writes the cover's sentence into the HOOK line of notes.md. The `creative` stage reads notes.md and `art` did
not declare it as an output, so `same_inputs` read our own edit as new facts. Every edition was affected, pre-market included.
**Rule.** A stage declares every file it writes (`Stage.outputs`), or an earlier stage that reads the file is bought again.
**Also found on brand-new posts.** `produce.atomic` failed when the post had no folder yet. A deep dive held back a dated event its source
printed. The post-market index rows failed "Plain English" as sentences. "Full company names" failed the ticker tag the "Cover ticker" gate
asks for (NSE: BELRISE), and a name set over two lines. A cover's short company name was only found after the pictures were bought: the
cover call is now told, and its answer checked first. A subject in leaders.json no longer stops, because `leaders.py record` fetches the photo.
**Check.** `test_edition_flow.py::test_the_art_stage_never_buys_the_cover_call_again`, `test_edition_plan.py::test_the_covers_company_name…`.

## E-127 · 2026-12-23 · No post on the controller could be closed: its slide review record was never written
**Symptom.** Offline rehearsal: brand-new midday and post-market posts passed every gate and the review, then `jobs.py done` refused them
("missing or stale slide-review.json"). Everything had been paid for by then.
**Cause.** Only a planner's desk-editor ever filled slide-review.json. The controller's one combined review (E-119) replaced that agent.
**Rule.** The combined review also describes slide 3 and the rule it checked; `certify` writes the record from the reviewer's own words
(`slide_review.from_review`). A sentence the review left out stays empty and stops the post. Code never makes one up.
**Also.** A `-v2` test slug now follows its edition's 8-slide format (`carousel.FORMAT_SLUG`).
**Check.** `test_slide_review.py::test_the_combined_review_fills_the_record`.

## E-128 · 2026-12-23 · The last slide's words were first checked after every picture was bought
**Symptom.** A brand-new midday post, rehearsed offline on main, bought two covers and six slide pictures and then failed "Follow slide".
**Cause.** The slide needs a head, a second line, "Follow The Rupee Magazine", ≤ 24 words and a word shared with the story. The plan prompt
asked only for "this post's own line" and `validate` checked only that one existed. Pre-market passed because its plan happened to fit.
**Rule.** The prompt states what the slide needs, and `editorial_coordinator.last_slide` runs the gate's own function on the plan's words.
**Also.** The gate's "tied to this post" test read a slide's heading and dek only when it had no body copy; it now reads all three.
**Check.** `test_editorial_coordinator.py::test_validate_names_shape_problems`.

## E-129 · 2026-12-23 · The first real repair round refused its own good rewrites, and a slide printed without its picture
- Symptom (test 18 of premarket-2026-12-22): the round fixed slides 1, 3 and 7 and refused 2, 4, 5 and 6, so the refused loop was not
  replaced either. Slide 4 printed blank under its text and every render gate passed.
- Cause: a paragraph had to keep its number of lines, also when the desk asked for a shorter one; a figure from another confirmed fact was
  "new", also when the desk's own wording used it (F02's record date); a refused answer had no second try. The leader photo's file ending
  was cut from the address's query ("….org&utm_campaign=…") and compose.py skips a file it does not know, without a word.
- Rule: a refused slide is asked once more, told why. A paragraph may lose a line. A finding that names another confirmed fact's
  figure opens that fact, and the slide's record names it. compose.py stops on a picture it can't use. A leader's portrait in a wide
  box is shown whole, never cut to the box.
- Check: `engine/test_repair_round.py`, `engine/test_leader_record.py`.

## E-132 · 2026-12-23 · A second new story found what the first could not: text past the grid crop, and one follow sentence for every post
**Symptom.** Rehearsing premarket-2026-12-23-v9 from its real plan and cover answer: "Grid crop" (a text box from 60 with a width of 972
ends at 1032) after both covers were bought; "slide 3's follow carrier echoes premarket-2026-12-22"; and the longer GIFT Nifty sentence made
slide 2 a four-line paragraph. "Say what happened" and "Plain English" failed slide 3's words only at the render, after every picture was bought;
`slide_build.problems` now reads both when the words are written.
**Cause.** `cover_build.SIDE` was 48 while the gate asks for 54. `slide_fields.cover_echo` wrote one fixed carrier sentence, so every second
post echoed the first. The new GIFT Nifty wording was not measured.
**Rule.** A limit a render gate checks is the same number where the box is made. Code never writes one fixed phrase into a field a freshness
gate compares. Rehearse at least two different stories before a paid test.
**Check.** `test_fresh_post.py::test_two_posts_never…`, `::test_cover_text_ends_inside_the_profile_grid`, `test_gift_nifty.py`.

## E-130 · 2026-12-23 · Enlarging one bought cover picture took 12 of the art stage's 14 minutes
Symptom: test 16's art stage ran 14 minutes; its cover step was silent for 12 min 20 s, and test 17, which reused the enlarged copy,
did the same step in 18 s. Cause: Real-ESRGAN on a runner with no GPU makes a ×4 copy of a 1280×1600 picture (208 tiles) that is then
shrunk to ×1.69. Buying the slide pictures alongside would save 99 s at most. Rule: switch `14_fast_cover_upscale` (on for every post since
the editor chose it on 2026-12-23): a Seedream cover picture that needs less than ×2 is enlarged with Lanczos in about 2 s; the editor's art,
photos and smaller pictures keep Real-ESRGAN. Check: engine/test_fast_upscale.py.

## E-131 · 2026-12-23 · A post stopped before its cover options, and the editor's picture never reached the cover
**Symptom.** The first rehearsal of a brand-new story failed at the cover options: "Seedream could not complete the image request".
**Cause.** Seedream took the request and what came back could not be used; the exact error was swallowed, so this is read from the saved
notes, not proven. Separately, the creative call names the editor's bookmarks by a shelf path nobody had made: a reference was dropped in
silence, and a base picture would have crashed the stage.
**Rule.** An answer that arrives broken is asked for once more and counted in the spend; a timeout is still never resent in the same run.
An unexpected picture error names its kind and line. `cover_build.shelve` copies the named bookmark into the post's editor-assets; only a
base picture on a real edition reserves it.
**Check.** `test_failure_paths.py::test_a_broken_seedream_answer_is_asked_once_more`, `test_live_pick.py::test_an_offered_bookmark_reaches_the_cover`.

## E-134 · 2026-12-23 · A clear date label failed the gate once the cover became a clip
**Symptom.** Rehearsing premarket-2026-12-23-v9: "Date label" passed on the still cover and failed on its clip, though "23 December · Open"
was plainly there. The repair round was then taken back for a fault the post did not have.
**Cause.** The label sits right above a huge headline. Read in 320 px bands at 1080 px, OCR took "Open" for "hat".
**Rule.** A gate that reads by OCR and finds nothing looks again in narrow strips before it fails a post. The words it wants stay the same.
**Check.** `test_fresh_post.py::test_the_date_label_is_read_above_a_huge_headline`.

## E-135 · 2026-12-23 · A slide whose saved words fail could never be written again by a redo
**Symptom.** premarket-2026-12-23-v9, slide 3 was written before two copy gates were read at that stage. A redo of `slides` said "no open
slides", and the copy stage then refused the same words every time.
**Cause.** `slide_build.plan` called a slide finished when it had a heading, whatever its words said.
**Rule.** With no slide left to write, `plan` checks the ones it wrote and asks again for those that fail, with the reasons. The
planner's locked heading and dek stay, and so do slides it did not write.
**Check.** `test_fresh_post.py::test_a_redo_rewrites_only_the_slide_whose_words_fail`.

## E-133 · 2026-12-23 · A brand-new post bought both covers and could not show them
**Symptom.** Rehearsal 3 failed at the cover pick: "no cover options", with both covers made.
**Cause.** Slide 1's `poster` field was written by the old planner only. The saved test posts had it, so no replay noticed.
**Rule.** `cover_build.link_cover` writes it before the covers are bought and again before the pick.
**Check.** `test_live_pick.py::test_a_brand_new_post_names_its_cover`.

## E-136 · 2026-12-23 · The live 7:00 post died on a headline a few lines too tall
**Symptom.** premarket-2026-12-23, 07:13 IST: "a: claim sets 620 px tall, over 32% of the cover" after two Opus calls; the build stopped.
**Cause.** Type was fitted by code only in the cover stages after the creative answer; the answer itself was judged unfitted. Five lines at
124 px are 620 px. Shrinking alone gives 84 px, a size the type ladder refuses.
**Rule.** Line breaks and type sizes are the code's to set. `cover_build.fit_type` sets the claim's own words again, on fewer lines at a
ladder size, and accepts a setting only when the browser and the cover checks pass it. Only what is left goes back to Opus.
**Check.** `test_cover_build.py::test_a_claim_too_tall_is_set_again_by_code`.

## E-137 · 2026-12-23 · The plan passed a headline the render refuses
**Symptom.** premarket-2026-12-23, slide 7 "Oil bills may climb for fuel users": passed at the plan, failed "Writing: named, one home, no
gloss" at the render (rehearsed, nothing bought).
**Cause.** The plan check joined each slide's lines into one string, so "Oil", the first word of a bullet, read as a name in mid-sentence.
**Rule.** A check run early reads its text split the way the render's gate does.
**Check.** `test_fresh_post.py::test_a_bullets_first_word_is_no_name_for_the_headline`.

## E-138 · 2026-12-23 · A build waiting for the cover pick was marked failed
**Symptom.** premarket-2026-12-23, 07:49 IST: both covers were bought and shown in RM Inbox, the job waited for the pick, and the build
request ended "The assigned poster-artist stage did not complete."
**Cause.** `studio_role.run_creative_director` recorded the model as "opus (creative-director)"; `studio_models.verify_roles` accepts "opus".
**Rule.** A step records the plain model name of `studio/model-routing.json`.
**Check.** `test_fresh_post.py::test_the_cover_step_records_a_model_the_final_check_accepts`.

## E-141 · 2026-12-23 · The chosen cover was never applied: 40 calls for one engine command
**Symptom.** premarket-2026-12-23, 09:09 IST: "Flash cover-select reached 40 calls without completing or recording the selection; no
selection command is available". The post stopped with both covers bought.
**Cause.** On the planner path the pick was a brief for a DeepSeek worker. The command that does it, `cover_build.py finish`, was named only in
the handoff of the creative call, one run earlier.
**Rule.** What one engine command does is run by the engine: `planner_studio_run.sh` applies the pick (`produce_end.py apply`) before a
planner starts, and tells the planner it is done, or which command failed and why.
**Check.** `test_live_pick.py::test_the_planner_path_applies_the_pick_in_code`.

## E-142 · 2026-12-23 · A post's checks and its supervision cost more than its writing
**Symptom.** premarket-2026-12-23 used 2.42 M Sol tokens and 71 DeepSeek requests before it stopped. The two plan calls were about 33,000 of
those tokens. One worker spent 25 calls running checks that are Python.
**Cause.** The post was not on the controller, so three planner sessions briefed and supervised workers for stages the engine runs alone.
Nothing said how many model calls a post may make, or which stages may make none.
**Rule.** The plan is one Sol call and at most one correction (`call_limits.LIMITS`). A controller stage whose model is "none" cannot reach a
model at all (`produce.stage_env`), and `call_limits.POST_CALLS` names the only stages that may, with their counts.
One list puts a post on the controller: a post named there but not in the planner's and the review's own lists stopped at the plan or at
certify (rehearsal of premarket-2026-12-24, before its run).
**Check.** `test_model_budget.py`; the rehearsal fails a stage that asks for more (`rehearse.over_budget`).

## E-139 · 2026-12-23 · A post moved to the controller would have bought its cover call and covers again
**Symptom.** Found offline before the run: premarket-2026-12-23 had its Opus answer and both covers saved, and the controller asked again.
**Cause.** `produce.adopt` stopped at the slides stage, although that stage was already done, so it never looked at the saved cover call.
**Rule.** Adoption passes over a finished stage it does not adopt itself. An unfinished or outdated one still ends it.
**Check.** `test_produce.py::Adopt`.

## E-137 · 2026-12-23 · Every controller post stopped at the fresh reader, with nothing else wrong
**Symptom.** None of the 12 saved fresh reads passed (scores 2–3). Test 18 and others stopped at review after the repair round
although the figures, desk, freshness and the clip passed.
**Rule (Archit, decision card 2026-12-23: "Yes, finish as needs-repair").** After the review's one repair round, a post whose only
open findings are the fresh reader's confusions, score or unsaid sentence finishes as needs-repair, with them listed on the job and
in RM Inbox. Figures (preflight), the audit, the desk's own fixes and voice, freshness, the cover loop review, the slide review, a
stale audit and a figure told twice still block. `engine/reader_accept.py`, read by produce.py (review), produce_end.py (certify)
and jobs.py done; the marker is bound to the exports.
**Check.** `engine/test_reader_accept.py`.

## E-139 · 2026-12-23 · No saved post could be followed by a fresh reader; the lead story's fact was thrown away
**Symptom.** The fresh reader passed none of 12 saved posts: terms nobody explained, moves with no cause, figures with nothing to size
them, repeated lines. "Nvidia fell 5.3%", the night's lead, was marked DROPPED on all three pre-market posts of 22 and 23 December.
**Cause.** The fact call returned bare figures, and read only paragraphs with a number, so the sentence that says why never reached any
writer. `fig_meaning.names` read "(AI)" as the owner of Nvidia's 5.3% ("Nvidia was one of the biggest drags, with shares of the
artificial intelligence (AI) chipmaker falling 5.3%"), and "Tuesday's" as a company.
**Rule.** The calls already made carry each story's cause, background and comparison, kept only when an article says so; code reads the
draft for repeats, unexplained terms and moves with no period (`engine/clear_copy.py`, switch `15_clear_copy`, test posts first). A slide
that starts another story drops the old story's label with its picture.
**Check.** `test_clear_copy.py`; `python3 engine/clear_copy.py <slug>` on any saved post.

## E-140 · 2026-12-23 · The next morning's post was one switch list short of the code path, and no report said so
**Symptom.** premarket-2026-12-24 was named in `10_lean_roles` only: all 17 stages would have run in the old planner loops.
**Cause.** Posts are switched on in seven lists by hand, and `readiness.py` read the phases without the post's name.
**Rule.** `engine/route_report.py` names the real maker of every stage from the build's own switches. It runs at 18:00 IST the evening
before and at 06:45, and a pre-market post left on the old path is an alert.
**Check.** `engine/test_route_report.py` (also fails when a controller post misses one of the lists).

## E-143 · 2026-12-23 · The line under the headline hid the cover's subject, and the animation was bought and refused
**Symptom.** premarket-2026-12-23, first real run past the cover choice: "the words sit over the moving part", one clip lost.
**Cause.** The picture came back with its balloon higher than briefed. Code laid a white box behind the line, on top of the balloon.
**Rule.** `cover_build.make_room`: words that run onto the subject first move up, then the picture moves down (at most 8 %), with 40 px
of calm ground kept under them. The white box is the last resort.
**Check.** `test_cover_build.py::CoverBuild::test_words_on_the_subject_move_off_it_before_any_plate`.

## E-144 · 2026-12-23 · A hung tool download held the whole build queue
**Symptom.** Test 19 (run 51315377687) sat in "Tools (studio engine, browser, ffmpeg, Claude Code)" for over 20 minutes; the step takes one.
The next build waited behind it.
**Cause.** None of the step's downloads had a time limit, so only the job's 150 minutes could end it. Which download hung is not known.
**Rule.** Every download in the set-up has a limit and one retry, the step ends at 20 minutes, and a retry is printed as a warning.
**Check.** `engine/test_setup_limits.py`.

## E-145 · 2026-12-23 · A build that died could buy finished work again
**Symptom.** Audit of 2026-12-23: prove that an interrupted build repeats no model call and buys no picture twice. Four holes:
1. evening-2026-12-09 ran 2 h 35 min on GitHub and pushed nothing: the 150-minute limit ended the machine before "Save to main".
2. A crash after the paid facts answer, in a stage the request asked to redo or with reserve articles: the pages were read again, the
   text had changed by a line, and the changed request was paid for a second time.
3. The Sonnet review outside the inline switch had no saved reply: a stop before certify was noted as done bought it again. After a
   repair round the same stop bought a third review (`.review-passed.json` now says these slides passed in this build).
4. A build killed while its repair round waited for the words stopped for good: the review's failure was "blocked", the round never ran.
   A round killed later left half-changed slides, so its next request would have differed from the one paid for.
**Cause.** Saved answers and pictures left the machine only in the run's last step; an article was fetched once per stage run, not per request.
**Rule.** Paid work is pushed when it arrives (`engine/run_save.py`, branch `run-save`), and a build request reads each page once
(`fact_pack.read_once`). A new stage that reads something live saves what it read before it asks a model.
A repair round notes its files and findings before it changes anything (`.repair-start/`); the next run puts them back and starts it again.
**Check.** `python3 engine/rehearse_crash.py <slug>` kills the build at every answer, picture and stage and counts the requests; `--lost`
takes the machine away too. Run it after a change to the controller's stages or to a paid call. Tests: `test_run_save.py`, `test_fresh_sources.py`.

## E-146 · 2026-12-23 · The first review of a live story: a see-through balloon, and good rewrites thrown away
**Symptom.** Run 2 of premarket-2026-12-23 reached the Sonnet review and stopped. The cover clip showed the balloon twice, see-through,
and let it rise over the words; six slides kept their unclear words; slide 2 held a 17:41 GIFT Nifty reading; slide 5's face had no name.
**Cause.** The loop's cut dissolves its last frames into the first, so a take that never returned read as a perfect seam. The repair
round refused a paragraph sent as text instead of a list, dropped a whole answer for one bad field, and counted the reader's leftover
confusions as a stop, so nothing it had fixed was looked at again. Every run read GIFT Nifty afresh, also after the open.
**Rule.** A cycle whose cut is far from its opening plays forward and back; a subject that passes behind bare words is refused by code
before the paid review. The repair keeps every field that passes. Only the reader's lines may stay open. A reading after 09:15 never
replaces the morning's. A leader's photo carries the name.
**Check.** `test_loop_ghost.py`, `test_repair_round.py` (last three), `test_gift_after_open.py`, `test_compose.py`.

## E-147 · 2026-12-23 · The slide writer was offered a picture kind the check refuses
**Symptom.** Run 3 of premarket-2026-12-23 stopped at the slide words: metaphor pictures on four body slides, a layout its neighbour has,
"% of what?" on one line, the same after the second call.
**Cause.** The writer's own format said `"kind": "literal|metaphor"`; a body slide may not carry a metaphor. Its answer replaced the plan's valid picture.
**Rule.** A prompt never offers a value its check refuses. Code keeps the planned picture, moves a repeated layout and completes "lost 8%" itself.
**Check.** `engine/test_slide_merge.py`.

## E-152 · 2026-12-23 · A headline figure on which the two sources disagreed passed as confirmed

**Symptom.** The unpublished test reel flow-2026-12-23-v2 (Trent) said "keeps ₹18.36 of every ₹100 as operating profit" and passed every gate
and the desk. The filing gives ₹1,078 crore, Screener ₹1,057 crore: ₹18.36 against ₹18.00.
**Cause.** Screener counts a one-off of ₹21 crore among the costs. `flow_filing.py` accepted a different cost total when the filing printed
the one-off that explains it, but the profit drawn from that total no longer agreed with the second source.
**Rule.** An explained difference is still a difference: every drawn figure, derived ones included, agrees in both sources or the company is
skipped.
**Check.** `test_an_operating_profit_the_sources_disagree_on_refuses_the_company` (engine/test_flow_build.py).

## E-150 · 2026-12-23 · A rerun took a new GIFT Nifty reading under a slide that still printed the old one
**Symptom.** Test 19 (premarket-2026-12-22, from review): the desk refused slide 2's printed "25,547.00" and "+0.23%" as having no
confirmed fact; the repair round could not remove them ("the figure is still there").
**Cause.** planner_studio_run.sh runs `gift_nifty.py notes` on every pre-market run. The rerun put a new reading (25,476.00) in
notes.md `F90`; the repair round's render (preflight.fix) wrote it into carousel.json, but re-rendered only the slides it repaired.
**Rule.** Once slide 2 is rendered (out/02.*), the reading stays; a new one only goes in before the slides exist (with E-146's
after-the-open rule). `gift_nifty.printed`.
**Check.** `test_gift_nifty.py::test_a_rendered_slide_two_keeps_its_reading`.

## E-151 · 2026-12-23 · A cover clip the review had refused stopped every later try of the post
**Symptom.** premarket-2026-12-22, test 19's second try: "Review held (no call): audit.txt is not PASS". Nothing ran, nothing could.
**Cause.** The repair round left the refused clip open, so the audit kept "✗ Cover motion reviewed". A ✗ holds the review, and only a
review's findings start a repair round: each waited for the other.
**Rule.** When that ✗ is the only one, a new build request first takes the loop again once, told why it was refused
(`repair_round.loop_again`), and then the review runs with its own repair round left.
**Check.** `test_repair_round.py::test_a_new_request_takes_the_refused_loop_again_instead_of_holding_the_review_forever`.

## E-151 · 2026-12-23 · No leader photo on a run, although two earlier posts held the same person's
**Symptom.** Test 20 (premarket-2026-12-23-v9) stopped at art: "Business face: Vedanta", after the covers were bought; the step
said only "no story slide names the business, or no photo found".
**Cause.** Wikipedia gave no photo of Anil Agarwal on that GitHub run (once, no retry), while premarket-2026-12-22 and -23 held
his checked photo; the reason went to stderr, which the controller does not show.
**Rule.** `leaders.record` uses a photo of the same person an earlier post already used (with its source), else asks Wikipedia
twice, and returns the exact reason when there is none.
**Check.** `test_leader_record.py::test_an_earlier_posts_photo_is_used_when_wikipedia_gives_none`.

## E-153 · 2026-12-23 · One slide four words too long threw five finished slides away
**Symptom.** Run 4 of premarket-2026-12-23: five of six slides passed, slide 7 had 42 words of 38 after three calls, and the next run would have written all six again.
**Cause.** A planned post saved its slide words only when every slide passed. The fix line said "too long", not how much room each bullet has.
**Rule.** Finished slides are saved; only the open ones are asked again. At most two open slides get up to two more short calls that name the exact room.
**Check.** `engine/test_slides_last_round.py`.

## E-154 · 2026-12-23 · "None" printed on four slides, and a GIFT Nifty fact that was no longer in the notes
**Symptom.** Test 20 stopped at render: "None" beside row values (Script words only), and "F90: missing market baseline".
**Cause.** The writer sent `"change": null` for rows with no change and the composer printed it. The facts were written again, so notes.md
lost its GIFT row, while the rules that keep the saved reading left without writing it back.
**Rule.** An empty cell prints nothing. A reading that stays is also in notes.md.
**Check.** `engine/test_slide_merge.py`, `engine/test_gift_after_open.py`.

## E-155 · 2026-12-23 · A date label at 4.6:1 passed here and failed on GitHub
**Symptom.** Run 5 of premarket-2026-12-23 stopped at the cover options: "local contrast below 4.5:1" on the date label. The same page passed on the next look elsewhere.
**Cause.** The label's ink was kept at 4.6:1. The pixel gate reads small neighbourhoods, and a hair over the line falls either way between two machines.
**Rule.** Small type within 0.25 of its limit takes the approved darker ink.
**Check.** `engine/test_cover_build.py`.

## E-158 · 2026-12-23 · The spacing check measured a ruled rows table by its cell boxes
**Symptom.** Test 20 (premarket-2026-12-23-v9) stopped at render on "Spacing · slide 3: tag→tag gap 12 px < 16" between two
row names that sit 60 px apart on the slide.
**Cause.** spacing.py reads element boxes. A `.g-rows` cell carries the row's 18 px padding and is baseline-aligned to the taller
value; when a name wraps to two lines its box fills the row and the next name's box starts 12 px lower.
**Rule.** Cells inside `.g-rows` are measured by their lines of text (the Range box); every other block keeps its element box.
premarket-2026-12-18, -21, -22 and -23 measure the same verdicts as before.
**Check.** `test_spacing_rows.py`.

## E-156 · 2026-12-23 · "None" printed in three tables, and stepped lines under wrapped rows
**Symptom.** Test 20 (premarket-2026-12-23-v9) bought its slide pictures and stopped at render: "None" on slides 2, 3 and 5, rows 12 px apart.
**Cause.** The slide words answered `"change": null` for an empty cell and the merge kept it. `.g-rows` drew its line and padding per cell, so
a name of two lines had its line lower than its value's and sat too close to the next row.
**Rule.** Empty cells leave the answer before it reaches carousel.json (`slide_build.cleaned`); a table row owns its line and padding, and a
table with no third cell sets its values at the right edge.
**Check.** `test_clear_copy.py::test_an_empty_row_cell_never_reaches_the_slide`, `::test_a_table_row_draws_one_rule`.

## E-157 · 2026-12-23 · A run resumed from render lost the GIFT Nifty row again
**Symptom.** The free rehearsal of test 20 from render, on code with E-154, still failed "Two real sources · F90".
**Cause.** Only the facts stage writes the F90 row (`gift_nifty.py notes`). A resume from render skips that stage, and the notes
saved by the earlier run no longer held the row.
**Rule.** `produce_end.py draft` calls `gift_nifty.keep()` before every render: a pre-market post with a saved reading gets its row
back in notes.md, with no new fetch (the slides already print that reading).
**Check.** `test_gift_after_open.py::test_a_render_puts_the_saved_reading_back_without_fetching`.

## E-159 · 2026-12-23 · A cover subject that floats into the headline stopped the post, twice paid
**Symptom.** Run 6 of premarket-2026-12-23 passed the render and stopped at the cover loop: the balloon took off through the words in the
saved take, and the one new take was refused as well.
**Cause.** The clip was judged whole. The model turns "swells and sinks back" into a flight, but only after the first 0.7 s.
**Rule.** A take is used up to the frame where its subject reaches a word, played forward and back; every motion gate judges that part.
Only a take with no usable start is refused.
**Check.** `engine/test_loop_ghost.py`.

## E-161 · 2026-12-23 · Tool set-up lost to one slow mirror, twice in a row
**Symptom.** Run 7 of premarket-2026-12-23 ended in the Tools step after 9 minutes; the post was never started.
**Cause.** apt waited on a stalled mirror until its limit. The second try found dpkg locked by what the first had left running.
**Rule.** apt drops a stalled connection after 15 s and asks again; leftovers are stopped before a second try; Chromium is installed
without the system packages when those can't come, and must open once before the build starts.
**Check.** `engine/test_setup_limits.py`.

## E-160 · 2026-12-23 · A resume from render kept the pages an older page builder set
**Symptom.** Test 20 (premarket-2026-12-23-v9) resumed from render on GitHub after the "None" fix (E-154) and still stopped on
"Script words only · slide 2: None" and Spacing. The free rehearsal from `copy` had passed.
**Cause.** The art stage sets build/slides.html with compose.py. A resume from render skips art, so it rendered the pages the
19:13 build had set with the old compose.py. The rehearsal starts at `copy`, runs art again, and so set fresh pages.
**Rule.** compose.py stamps build/.builder with a hash of compose.py + grammar.css after setting every page; `produce_end.py draft`
sets the pages again when the stamp is missing or differs (free: no picture is bought). `rehearse.py --from render` starts on the
saved pages as a resume does; it reproduced the GitHub failure without the fix and passes with it.
**Check.** `test_fresh_post.py::test_pages_set_by_an_older_page_builder_are_set_again`.

## E-162 · 2026-12-23 · One closing slide's rewrite, five words too long, stopped a post whose other findings were settled
**Symptom.** Run 7 of premarket-2026-12-23: the repair settled slides 1, 3, 4, 5 and 6; slide 7 stayed at 43 words of 38 after two tries.
**Cause.** The repair was told the slide's limit, not how many words its own fields may have, and the desk's wording printed the figure
the reader wanted gone.
**Rule.** The room is given for the fields the answer may change. A rewrite refused only for its length gets a third short call. Two findings
that pull against each other are asked as one.
**Check.** `engine/test_repair_round.py` (last two).

## E-163 · 2026-12-23 · A cover clip refused as too small came back as small
**Symptom.** Test 20 (premarket-2026-12-23-v9) stopped at the cover loop. The coral kite moved across 4.5 % of the frame, and the
repair round's new take moved across 5 %, against the 6 % floor. That was two Seedance takes, $0.18.
**Cause.** The new take repeated the same action with only "the last take was refused: the action was too small". The kite is small
in the picture, and the man holding it was never asked to move.
**Rule.** When the refusal says too small, `repair_round.new_take` adds one sentence to the action: the subject travels across about a
third of the frame, and everything attached to it moves with it (the arm, shoulder and body of a person holding or pulling it, cloth,
string, tail). The 6 % floor is unchanged.
**Check.** `test_repair_round.py::test_a_take_too_small_to_see_asks_for_a_bigger_action`.

## E-165 · 2026-12-23 · Two refused cover clips ended a finished post with no post
**Symptom.** Test 20 (premarket-2026-12-23-v9): render passed, then both Seedance takes were refused (5% of the frame moved at the peak,
the floor is 6%; the kite also flew through the headline) and the post stopped, $0.18 spent.
**Cause.** The creative brief let a small free-flying thing be the cover's motion, and nothing followed a second refused take.
**Rule.** The cover's moving thing is a fifth of the frame or more and moves where it stands. When poster.py judged and refused both takes and
nothing else is open, the post goes on with its still cover and ends as needs-repair, the missing animation named (decision card
2026-12-23). An outage, another finding or a clip the review refuses still stops it; a new request tries a clip again.
**Check.** `engine/test_still_cover.py` · `python3 engine/rehearse.py <slug> --fault clip`.

## E-164 · 2026-12-23 · One heading without a name took back a finished repair of six slides
**Symptom.** Run 8 of premarket-2026-12-23: all six slides got accepted words, the render after them failed "Writing: named, one home, no
gloss" on slide 7 ("Rising crude can lift company costs"), and the whole round was taken back.
**Cause.** The post's writing rules were first looked at after the repair's render; the model was told to drop $91 and not that a heading needs
a name; "Brent" counted as no name because no line used it mid-sentence. The reader's "told twice" also named the two follow calls.
**Rule.** A repaired slide is checked against the writing rules before it is accepted, and asked again with the reason. Market names are names
wherever they stand. The house's two follow calls are never a repeat.
**Check.** `engine/test_repair_round.py` (last two).

## E-171 · 2026-12-23 · Word problems found only after the pictures were paid, and rules the writer was never told
**Symptom.** 12 of 14 Sol plans needed a paid correction, slide words took three calls in most builds, 5 of 5 paid reviews failed on a
closing slide that told slide 2's story again ($91 on both), and word gates of the audit first ran after the Opus call and the pictures.
**Cause.** Each step read its own copy of a rule. The plan was held to 38 words on slides the render allows 50; slide 3 got its slot after
its words were written; "Nasdaq slides …" and "India-US …" counted as nameless; "declined 349.60 points, or 1.40%" gave 1.40% no sign; the
prompt let the closing look back, and never said which facts are one story. A date nobody added to the switch lists ran the old planner path.
**Rule.** `engine/early_checks.py` calls the audit's own word functions while the slides are written; the plan is told which facts are one
story and its closing takes one no slide has told, or prints no earlier figure. `engine/dry_run.py` runs the whole render and audit with
stand-in pictures before the first purchase (stage `dry`), and stops only for what no later repair owns. `engine/enrol.py` gives a new
date the settings of the post named in `controller.carry_on`. The first two are on per post: phase "17_early_checks".
**Check.** `engine/test_early_checks.py` · `python3 engine/rehearse.py --suite premarket` (every saved story, one report).

## E-166 · 2026-12-23 · The desk's own wording kept printing the figure the reader wanted gone
**Symptom.** Run 9 of premarket-2026-12-23: slide 7 was refused three times; two answers copied the desk's quoted "Brent above $91 …" although the
reader's "told twice" asked for $91 to go.
**Cause.** Both findings went out side by side with only a note. A refusal named the first fault, 40 words of 38, and not the figure.
**Rule.** Quoted wording that prints a figure to remove goes out as a gap. The ask lists `must_not_print`. A refusal names every fault. Only the GIFT
Nifty sentence leaves a paragraph, not the whole paragraph. "Fell 8%" gets its "of its value" from code. An answer that is only too long goes to
the short try whole.
**Check.** `engine/test_repair_round.py` (last three).

## E-168 · 2026-12-23 · Correct figures and plain words refused by checks that read names too narrowly
**Symptom.** On three saved 21 December stories the fact check threw out 5 of 19 correct figures, and on three real pre-market posts it kept
28 of 42 facts where 32 were backed. "Drivers rent the battery" failed as a shortened "Battery Smart".
**Cause.** The check wanted the company's name in the same sentence as its figure, did not read "Rs" as ₹ or "risen/grew/fallen" as a
direction, and split a clause at "as much as". The short-name check ignored capitals.
**Rule.** In a source article only, a sentence about "the stock", "the company" or "its" belongs to the last company named, else the headline's.
A slide's own words still name the owner. A short name counts as written or in capitals.
**Check.** `engine/test_edition_case.py`.

## E-169 · 2026-12-23 · The writing rules were first read at the render, after every picture was bought
**Symptom.** Three rehearsed stories (midday, evening, post-market) passed the plan, words and copy stages and all stopped at the render on
"Writing: named, one home, no gloss": a glued definition, a slide opening on "It", a line ending on "this". The next run stopped there on
"Jargon explained".
**Cause.** The slide words call and the plan never ran that gate (the plan knew only its headline part).
**Rule.** `slide_build.check_all` runs the audit's own `editorial.writing_issues`, `jargon_issues` and `carousel.short_names` on the slides it wrote, so the words call fixes them; the
plan is refused for a locked headline or dek that opens on "It/This" or is a definition.
**Check.** `engine/test_edition_case.py::WritingRulesBeforePictures` · `python3 engine/edition_case.py run all`.

## E-170 · 2026-12-23 · A past day's post was rebuilt with the next day's market data
**Symptom.** premarket-2026-12-22, rebuilt on 23 December, stood on articles published at 14:27 and 21:26 on the 22nd; the desk found the
mixed dates. premarket-2026-12-23 wrote "today's close" before that day had opened. A midday post rebuilt at night was told its day had closed.
**Cause.** Every step read the wall clock: the market check, the article reader, the GIFT Nifty reading.
**Rule.** The market stage writes `market-context.json` once (`engine/edition_clock.py`): edition day, market state, last session, data cutoff,
replay or live. The market check stands at that hour, an article published after the cutoff is no source, a GIFT Nifty reading from after the
open is never saved, and "today's close" is refused before that close exists. The facts, plan and slide words calls get the dates as one line.
**Check.** `engine/test_edition_clock.py`.

## E-167 · 2026-12-23 · A test post of an earlier day was refused, and would have read tonight's news
**Symptom.** Test 21 (premarket-2026-12-18-v2, a fresh pre-market post from 18 Dec's articles, run on 23 Dec) stopped before any
call: "Pre-market intake unavailable: Pre-market request date differs from today's session".
**Cause.** trial_start.prepare allowed only today's slug, and would otherwise have gathered tonight's feeds. Behind it was one more
leak of later data: the facts stage fetched live blogs, which read tonight carry that day's session and the days after. (The market
session and the article cutoff of an earlier day: engine/edition_clock.py, PR 508.)
**Rule.** An earlier day's pre-market post reads that day's saved shortlist frozen (no gather; refused when none is saved), and
candidate_urls leaves live blogs out of it. A later day is still refused.
**Check.** `test_trial_start.py`, `test_market_gate.py::test_an_earlier_days_post_leaves_out_live_blogs`, `test_live_pick.py`.

## E-168 · 2026-12-23 · Good rewrites of slide 7 were 39 and 50 words where 38 fit
**Symptom.** Run 10 of premarket-2026-12-23 stopped at slide 7 for the fourth time; slide 5's record-date dek, asked for by the desk, was not set.
**Cause.** The model got one total for the slide and does not add up its fields. A dek refused for room was not tried again once the body was
shorter. The reader's "told twice" also counted the cover and the one body slide that tells its story, which the house allows.
**Rule.** Each field gets its own number of words. Fields refused for room get a second pass. The cover may preview one body slide.
**Check.** `engine/test_repair_round.py` (last three).

## E-171 · 2026-12-23 · Right figures, misleading sentences about market events
**Symptom.** premarket-2026-12-23 printed "shareholders must hold the shares by Tuesday, 29 December" (the record date), "today's close" before the
market opened, and "Brent above $91 lifts fuel costs" (the source gives a price, no cost). The final review refused the post on them.
**Cause.** No step that writes words knew these distinctions. Two of the three came from the repair round, after the first draft had passed.
**Rule.** The plan, the slide words and the repair round share `engine/event_words.py`: prompt lines only for the events their facts hold, code
puts those three sentences right from the facts, and dividend, IPO, results, fundraising and tariff slips steer a rewrite that is made anyway.
**Check.** `engine/test_event_words.py`; `python3 engine/event_words.py <slug>` reads any saved post free.

## E-172 · 2026-12-23 · Text calls fell and the money moved to pictures and video
**Symptom.** Archit: "seedream token went to almost .44 usd. how is that a smart achievement, we shifted cost from one to another". The 22 and
23 December stories bought 34 pictures ($0.67) and 7 cover clips ($0.62). The $0.44 is five clips for the 23 December cover, one still in use.
**Cause.** Every cover movement was a bought four-second take, also for a balloon that only sways, and a refused take was bought again. The
scorecard had one total, so a saving with one provider hid the spending with another.
**Rule.** Cloth, a balloon or a tree that moves where it stands is bent by code from the cover's own pixels (`engine/soft_motion.py`, phase
18_free_motion), judged by every clip check and the review; a refusal goes to a real take. A bought take is 2 s, not 4 (phase
19_short_clip). A clip already bought is never replaced or paid again. Pictures and video have their own lines and targets on the scorecard.
**Check.** `engine/test_soft_motion.py`, `engine/test_seedance.py`, `engine/run_report.py <build> --card`.

## E-175 · 2026-12-23 · A one-article deep dive stopped on too few facts though the article held them

- **Symptom:** the paid midday test on the IPO lock-ins ended at the facts stage: six facts written, three confirmed.
- **Cause:** (1) the model read only the first 2,600 characters of a 6,800-character article, so it saw one company out of eight; (2) the
  figure check refused correct facts: "National Stock Exchange" against the article's "NSE", a sentence that names nobody and goes on
  about the last company, a company followed by an aside ("Aditya Infotech, the company behind CP Plus, …"), a sentence-first word read
  as a company; (3) an unrelated IPO story joined because it shared "IPO" and "March".
- **Rule:** a deep dive reads its one or two articles nearly whole (`fact_pack.ONE_STORY_CHARS`); the check follows the article's own
  short forms and carries the owner on (`fig_meaning.short_forms`, `lower_openers`, `named_clauses`); a related story shares at least one
  long word that not every market story uses (`edition_flow.EVERY`). A figure given to the wrong company is still refused.
- **Check:** `engine/test_edition_case.py` holds the real article with seven right facts and three wrong ones; `engine/test_edition_flow.py`.
- **Also found by rehearsing that story free (`studio/fixtures/midday-2026-12-21-v4`):** a broker that only reports a figure ("Nuvama says")
  was read as its owner; "It sold shares at ₹1,785" was refused because the fact ties "shares" to a percentage; a trade word in a headline
  counted as unexplained although the line right under it explained it.
- **Late stop it caught before money was spent:** the render's jargon check never read headlines and deks, so "lock-in", explained on slide 2,
  counted as unexplained on slide 8 after every picture. It now reads the whole slide, and the plan check reads the last slide's lines.
- **Test 21 (18 December post) lost two Accenture facts the same way:** "the company" became the manager named before it, and "Consulting
  revenue rose 5%" made a company of "Consulting" (`studio/fixtures/articles/accenture-q1.md`).


## E-173 · 2026-12-23 · "On the National Stock Exchange" took back six accepted slides
**Symptom.** Run 11 of premarket-2026-12-23: every slide's new words were accepted, the render after them failed "Voice not copied" on "on the
national stock", and the whole round was taken back.
**Cause.** An institution's name counted as a newspaper's phrase, the check ran only after the render, and any new open gate undid every slide.
**Rule.** An institution's name is one word to the phrase check and never makes a phrase its own. A repaired slide meets that check before the render. When the audit names the slides at
fault, only those lose their repair; when it names none, or the cover, a clip or a picture changed too, all of it goes back as before.
**Check.** `engine/test_repair_round.py` (last two).

## E-174 · 2026-12-23 · A words-only repair cost the post its freshness sign-off, and desk wording broke our own limits
**Symptom.** ChatGPT's audit of the 22 and 23 December posts. 23 December ended "FAIL — 1 gate(s)" for a missing `sameness.md` although its freshness
review had passed and only words changed after it. The desk's dek for slide 5 was copied twice, 53 words on a slide of 50, and refused twice.
**Cause.** The repair retired the review; no second review follows when a desk finding stays open. Proposed wording was not held against the
slide's facts and word limit before the request was paid for. The same cover video, encoded on another machine, counted as a changed slide.
**Rule.** Desk wording meets the slide's facts and limit first (`repair_round.desk_settled`). A freshness PASS comes back only when nothing but words
changed (`give_back_review`), else it stays pending and blocks. The audit's first line tells refused from pending; RM Inbox shows needs-repair with
both listed. A refused rewrite is kept, so the same request is never paid twice. A needs-repair post is not a finished one (`post_cost.outcome`).
An unchanged cover video keeps its file (`build/clips.json`).
**Check.** `engine/test_audit_signoffs.py` (cases R04, R10 to R16).

## E-175 · 2026-12-23 · Slide 7 told slide 2's story again, or somebody else's
**Symptom.** premarket-2026-12-23 cited the Brent fact on slides 2 and 7. premarket-2026-12-22 printed "Chip shares across Asia" on the oil
slide. The paid review found both, after every picture.
**Cause.** The plan gave a slide one fact and nothing said which facts are one story, so a post short of stories was padded to eight slides and
a slide short of facts borrowed another slide's.
**Rule.** `engine/allocation.py` groups the facts into stories before the plan. Every slide between the cover and the follow slide has its own
main fact; a told story comes back only as a second development when none waits. The same story's other facts are opened to its slide. A
line of another slide's story is refused. Pre-market runs 7 or 6 slides on a thin day. On per post with phase "17_early_checks".
**Check.** `engine/test_allocation.py`.

## E-176 · 2026-12-23 · Four slides of bare index closes on a day the Nasdaq rose 4.14%
**Symptom.** Test 21 (premarket-2026-12-18-v2): the plan was "Nasdaq closes at 24420.18", "S&P 500 closes at 7196.60", "Dow finishes at 48973.79",
"Sensex ends at 83586.55". No slide said how the day went.
**Cause.** The facts call is asked for a bare close and the day's change, which the market data holds, was never put beside it. A Nifty close was
dropped because the range in its own "(compare: …)" was read as the close. Three Wall Street closes counted as three stories.
**Rule.** A confirmed index close carries its change from the same market data. A comparison is not judged as the close. Facts that open on a US
index are one story, and so are those that open on Nifty or Sensex.
**Check.** `engine/test_second_source.py` (last), `engine/test_allocation.py`.

## E-178 · 2026-12-23 · A slide citing the GIFT Nifty row was refused as "not in the fact table"
**Symptom.** Test 21, second try (premarket-2026-12-18-v2), stopped at the slide words: "slide 3: cite ['F90'] is not in the fact
table", after 5 DeepSeek calls that could not pass.
**Cause.** gift_nifty.py writes F90 into notes.md after the fact pack wrote facts.json. The plan reads notes.md and gave GIFT Nifty
a slide of its own; slide_build's fact table read only facts.json.
**Rule.** slide_build.facts() adds the market-data rows of notes.md (F90 pre-market GIFT Nifty, F91 post-market index row) that the
fact pack never held, with their figures and status. Rows the pack dropped stay out.
**Check.** `test_slide_build.py::test_a_market_row_in_the_notes_is_in_the_fact_table`.

## E-179 · 2026-12-24 · Asked for more words than the slide holds, and a model rewriting around code's sentence
**Symptom.** Run 12 of premarket-2026-12-23 kept two of four repaired slides. Slide 7: 41 words where 38 fit, three times. Slide 2: a paragraph of
four lines, with "Nifty futures open higher" beside a reading of -0.04%.
**Cause.** The desk's own two bullets could not fit beside the locked dek. The reader's question was about the GIFT Nifty sentence only code may
write, and it went to the model, which filled the space around it. The three-line limit was read only after the render.
**Rule.** When the desk's lines do not fit, the dek opens and the request says how many words are left for it. A question about code's sentence is
settled by code (it now says the previous close is the futures') or left on the list, never sent to a model. Three lines are checked before the render.
A slide whose body passed but whose asked-for headline or dek was refused is asked once more for that field, and stays on the list if it fails: slide 5
had been called repaired with "must hold the shares by Tuesday, 29 December" still in its dek. The round also applies the event wording rules by code.
**Check.** `engine/test_repair_round.py` (last four).

## E-180 · 2026-12-24 · Four calls could not bring one slide under its word limit, and the post stopped

- **Symptom:** the second paid midday test passed the facts and the plan, then stopped at the slide words: slide 6 had 55 words of 50 after
  four calls. Slide 3 read "Worked example (₹) uses the 17 December price of Rs 2,629".
- **Cause:** (1) a model does not count words, and code only removed repeated lines; (2) facts kept the article's "Rs", the plan must print ₹,
  and "₹2,629" was refused as a number the fact does not hold, so the plan wrote around it.
- **Rule:** from the first correction on, `slide_build.shorten` drops a bracketed aside or a whole sentence from the end, never one that limits a
  claim, and keeps the result only when every check passes. Facts, plan and words all write ₹ (`fig_meaning.rupees`).
- **Check:** `engine/test_slide_build.py`; the case `midday-2026-12-21-v4` now holds the facts and both plan answers that test paid for.

## E-181 · 2026-12-24 · The second review asked again for what our own rules refuse
**Symptom.** Run 13 of premarket-2026-12-23 repaired every slide, and the second review still stopped it: delete the GIFT Nifty sentence (every pre-market
post must have it), use a headline code had refused for naming nothing, and write a company's full name on a slide next to the one repaired.
**Cause.** The first review's prompt states the rules a proposed wording has to meet; the second review's did not, and was told to check that its
last wording was used. A full name was repaired only on the slide the finding named.
**Rule.** Both reviews carry the same rules. The second judges what the slide says now; figures, dates, names and misleading lines still block. A full
name the desk gives is written by code on every inner slide that shortens it, unless that breaks a rule there.
**Check.** `engine/test_repair_round.py` (last two).

## E-182 · 2026-12-24 · Five rounds of slide words could not stop repeating the heading's price
- Symptom: test 21's third try (premarket-2026-12-18-v2) stopped at slides: slide 5's body said "to $3,706.70 per ounce" under the heading "Spot gold climbs to $3,706.70 per ounce". Five DeepSeek rounds each kept the repeat ($0.004, 4 minutes).
- Cause: the heading is the planner's, locked. The model is told the repeat, but the price is the slide's own fact, so it keeps it in the body.
- Rule: code takes a figure out of the body when the heading or dek already gives it (`slide_build.heading_echo`, after every round), with its "to/at/of" and its unit; a line left with fewer than five words goes when another remains. The "% vs previous close" market line stays whole. Test in engine/test_slide_build.py.

## E-186 · 2026-12-24 · Five calls asked a slide for a change it may not make, and the post stopped

- **Symptom:** the third paid midday test stopped at the slide words. Slide 4: "59 words (≤ 50) · 222.04 crore already said on slide 3".
- **Cause:** slide 4 holds the figure in its locked dek; slide 3's body, written by the call, repeated it. The repeat was reported on slide 4,
  the only one asked, so every answer failed again and code could not shorten it either. A line of the plan that had passed was thrown away.
- **Rule:** a repeat is reported to the slide that can change (`slide_build.blame`). When the rewrites of a slide keep failing, the plan's own line
  is used if it passes. A fact without a figure counts for a deep dive when one passage of the article says it (`fact_pack.stated`): the caveat
  that not all of the shares will be sold was held back three times.
- **Check:** `engine/test_slide_build.py`, `engine/test_edition_case.py`; the case `midday-2026-12-21-v4` holds this test's facts and plans.

## E-183 · 2026-12-24 · A line the desk asked to replace was skipped, and slide 3's own picture was refused
**Symptom.** Run 14 of premarket-2026-12-23 stopped in its second review on slide 3: the body still repeated the dek, and a hot-air balloon
stood on a story about chips.
**Cause.** The first answer held a good body and a dek without the slide's group. The second held only the dek, and the slide was called repaired. The
balloon is the cover's object, which slide 3 has to show again; neither review was told, and the second reopened a picture the first had passed.
**Rule.** The fields of a refused answer come along with the next one. A field the desk asked to replace counts as repaired only with new words. Both
reviews know slide 3's rule. The second is told what changed, and opens the rest only for a wrong figure, date or name, or a misleading line.
**Check.** `engine/test_repair_round.py` (last two), `engine/test_recheck.py`.

## E-188 · 2026-12-24 · A four-line paragraph reached the trial render
**Symptom.** premarket-2026-12-18-v2, free trial render: "slide 6: a 4-line paragraph (≤ 3)". Its words were under the word limit.
**Cause.** The words stage counted words; the render counts lines, and one slide's long words ran to 201 characters on four lines.
**Rule.** The words stage measures the paragraph's lines in the slide's own font (`compose.para_lines`; 176 characters can take four lines). When length is all that is wrong, code shortens it: the
shortest bracketed aside first, then a sentence that limits nothing, never the GIFT Nifty line. A finished slide with this fault costs no call.
An index close with more to say ("closed at 24,420.18 on Thu 17 Dec, with chipmakers rallying") gets its day's change too.
**Check.** `engine/test_slide_build.py` (last three), `engine/test_second_source.py` (last).

## E-184 · 2026-12-24 · A finished review could not finish the post
**Symptom.** Run 15 of premarket-2026-12-23: the desk passed, every figure and date was confirmed, only the reader's confusions were left. The post
still stopped at review: "describe motion1 specifically in slide-review.json".
**Cause.** The cover clip had passed an earlier review, so the second one was not asked about it, and the record read only the second. A new request
would then buy a whole new review of slides that already had their answer.
**Rule.** The record takes the clip's passing review from poster.json when the newest review does not speak of it. A saved second review of the same
exports, made after a repair round, with only reader confusions left, finishes the post as needs-repair without a new call.
**Check.** `engine/test_slide_review.py`, `engine/test_reader_accept.py` (last).

## E-187 · 2026-12-24 · "6:33 am" on the cover was refused against the fact's "06:33"
- Symptom: test 21's fourth try (premarket-2026-12-18-v2) passed slide words, copy, the cover call and layout, then the free dry run stopped: "preflight (financial): slide 1: numbers outside fact ['6']". The cover's dek said "GIFT Nifty was up 0.29% at 6:33 am."; notes F90 says "06:33 IST". Nothing was bought.
- Cause: the financial check compared figures as typed, so a leading zero made one time two numbers.
- Rule: figures are compared without leading zeros (`edition.same_number`, used by `edition.copy_errors` and `editorial_coordinator.nums`). A wrong time still stops the render. Test in engine/test_edition.py.

## E-190 · 2026-12-24 · "Lock-ins temporarily prevent shareholders …" was refused as unexplained, and one wording line stopped the plan

- **Symptom:** the fourth paid midday test stopped at the plan after two Sol calls: slide 2, "'lock-in' unexplained", quoting the sentence that
  explains it.
- **Cause:** the check knew an explanation only by "is", "means", a colon or a bracket. And after the last call any left-over wording line stopped
  the post, although the slide words were still to be written.
- **Rule:** a sentence that says what the term does (bars, prevents, lets, measures …) explains it, anywhere on the same slide. After the planner's
  last call an unexplained word on slides 2 to 7 is passed on: the words call is told and must explain it before any picture is bought.
- **Check:** `engine/test_edition_case.py`; two paid plans are replayed in the case `midday-2026-12-21-v4`.

## E-192 · 2026-12-24 · The first full midday post stopped at its second review on lines the repair had written

- **Symptom:** the fifth paid midday test (midday-2026-12-21-v2) reached the review for the first time, 14 stages in 16 minutes, about $0.24.
  The first review gave finished sentences for slides 3 and 5. The repair printed others: "On 21 Dec 2026, stockholders can first sell.", "Actual
  sales could be far smaller, as the slide notes." The second review stopped on those, and on two lines it again wrote out in full.
- **Cause:** the reviewer's words went to the writer model as a request. A review after the repair had no way to act on its own finished words.
  The desk's pack did not show the paragraph on a slide. The capitals check wrote "the cp Plus maker" over a finished headline.
- **Rule:** the review returns finished words as fields ("set"; "clearer" for the reader's own confusions). Code prints them through the same checks
  as any answer; only a slide whose words are refused goes to the writer. When the second review writes out all that is still wrong, code
  prints that once more and one last look follows. The two follow lines are never listed as a repeat. A name the facts print in
  capitals keeps them. The deep-dive plan is told to introduce a company, give a move its starting point and make a point once.
- **Switch:** `20_reviewer_words` (engine/reviewer_words.py), on for the midday test only until it passes a paid review.
- **Check:** `engine/test_repair_round.py` (last eight), `engine/test_preflight.py`.

## E-195 · 2026-12-24 · A cover clip whose motion died out was retried with only "move wider"
- Symptom: test 21's fifth try (premarket-2026-12-18-v2) reached the review for the first time. The cover clip (light sweeping a chip wafer over Mumbai) was refused twice: "61% of frames show visible motion, want ≥ 80% — the action dies out". Two takes, $0.089; the post went on with its still cover.
- Cause: the retry (`repair_round.new_take`) added only the "too small" sentence, so the second take moved wider but still stopped.
- Rule: a refusal that says the action dies out adds STEADY to the retry's action: motion in every frame, no pause or settling, the end flowing into the start. Test in engine/test_repair_round.py.

## E-193 · 2026-12-24 · Four good repaired slides were taken back over a sentence no slide prints

- **Symptom:** the sixth paid midday test (from the review, 4 minutes): the reviewer's finished words went on slides 3, 5, 6 and 7, then the render
  opened "Script rulebook" and the whole repair was undone.
- **Cause:** preflight looks for the slide sentence that replaces a reworded REHOOK line. It split all slides as one text; a headline has no full
  stop, so the headline and the paragraph under it became one "sentence", which stands nowhere.
- **Rule:** sentences are read line by line. The reviewer is also told the exact words the copy check refuses ("not", "never", "nothing", "no one").
- **Check:** `engine/test_fresh_post.py`.

## E-194 · 2026-12-24 · Score 5 and a desk PASS, stopped for one repeated point whose new sentence was already written

- **Symptom:** the seventh paid midday test: reader score 3, 3, then 5 over three looks, desk PASS at the last. One repeat (slides 5 and 7) was
  open, with the reviewer's finished sentence for slide 7 beside it, and the run ended there.
- **Cause:** code could print the reviewer's words once after the repair round, never again. A new request would have bought a whole new review.
- **Rule:** the words are printed again as long as each look leaves fewer findings than the one before. A new request on the same exports takes up
  that last answer first. The follow slide's line may be reworded too. All of it is behind `20_reviewer_words`.
- **Check:** `engine/test_repair_round.py`.

## E-197 · 2026-12-24 · The first finished midday post read "failed", and its follow slide kept the old line

- **Symptom:** the eighth paid midday test ran every stage to done (desk PASS, reader score 4), but the build said "The assigned poster-artist stage
  did not complete". Slide 8 still printed the line the reviewer had reworded, so the post ended as needs-repair.
- **Cause:** the check for the cover call looked only at this run's calls; the call was kept from an earlier run. The follow slide prints `cta`, and
  the repair changed `dek` alone.
- **Rule:** a finished cover call that this run kept counts. A new line on the follow slide goes to both fields. A new request on a needs-repair
  post also takes up the last answer first.
- **Check:** `engine/test_repair_round.py` (last two).

## E-199 · 2026-12-24 · A corrected headline one line too long sent the flow reel back to the planner
**Symptom.** The first live code-built reel (flow-2026-12-24, TCS) passed facts, words and layout, then stopped at the desk; the planner
rebuilt it with 111 DeepSeek requests and 2.72M Sol tokens.
**Cause.** The desk rightly asked for "other running costs" in the headline and sent one, but its first line had 38 characters against
a limit of 32 the desk was never told. The code refused it and stopped. The words "running costs" were also the code's own.
**Rule.** Code breaks a model's headline into lines; a line's length is never a reason to refuse it. A corrected headline that fails a real check
is replaced by the code's own, and the desk judges that. The code's own headline names a band exactly as the chart does.
**Check.** `test_the_desks_headline_is_broken_into_lines_or_replaced_by_code`, `test_the_codes_own_headline_fits_every_company_and_names_the_band`
(engine/test_flow_build.py).

## E-196 · 2026-12-24 · "Revenue rose 5%" was refused as "% of what?", and the rule taught "1.3% of its value"
- Symptom: test 21's sixth try (premarket-2026-12-18-v2): the desk's own replacement for slide 3, "Consulting revenue rose 5% in the quarter ended 30 November, …", was refused by the copy rule "% of what?". The same rule had pushed the writer to "Gold climbed 1.3% of its value from the earlier trading level", which the reader called muddled twice.
- Cause: `carousel.english_problems` wanted the word "of" in every sentence with a %, so a move (rose 5%) counted as a share with no base.
- Rule: a % right after a move word (rose, fell, gained, climbed, up, down …) says what moved and passes (`carousel.MOVED`). A bare "% " with no move and no "of" is still refused. Tests in engine/test_fresh_post.py.

## E-200 · 2026-12-24 · New words that never reached the last slide bought a whole new review, which failed what had passed

- **Symptom:** the ninth paid midday test cleared slides 7 and 8. The reviewer then asked for a new heading on the follow slide; code wrote it,
  the slide still printed the old one, and a full review (50k tokens) raised four new points and failed the cover clip it had passed three times.
- **Cause:** carousel.py prints the follow slide from `line` and `cta`; the repair changed `heading`. No export changed, so there was
  nothing for the short second look, and the full one ran. A clip's verdict was asked again for the same clip.
- **Rule:** a repair of the follow slide goes to the printed fields. A round that changes no export is no repair: its findings stand and no look
  is bought. A clip that passed keeps that verdict while it is the same clip. A new request takes up a full last look too, not only a short one.
- **Check:** `engine/test_repair_round.py` (last three).

## E-198 · 2026-12-24 · The 7:00 post stopped on "basis points", a term the writer had been told of and left

- **Symptom:** premarket-2026-12-24, its first live run on the controller: nine stages done, then the dry run stopped the post, "slide 7: explain basis
  points at first use". No picture had been bought.
- **Cause:** the slide words stage only advised on unexplained terms, while the dry run refuses them. The plain words for the term took five more words
  than the slide had room for (38), so the writer had no way to obey.
- **Rule:** code writes "25 basis points" as "0.25 percentage points", the same number in as many words, in the facts and on slides saved before. Any
  other term the dry run checks gets its bracket from code where it fits; what is left is a finding the writer must fix in the words stage.
- **Two more stops stood behind it** (seen by running the dry run again before the restart): "in the third quarter" counted as a line copied from
  a front page, and slides 4 and 7 were refused for a ground code itself had swapped, because the planned one breaks the no-earth rule. A calendar
  period is now one word to the copy check, the words stage reads its own body lines with it, and the colour gate expects the swapped ground.
- **Check:** `engine/test_plain_terms.py`.

## E-206 · 2026-12-24 · Every deep-dive plan paid for a second planner call

- **Symptom:** four plan runs of midday-2026-12-21-v2 took 8 Sol calls, 158,218 tokens; the second call of the last run was bought for a
  27-word dek, 43 words on slide 7 and one unexplained "lock-in".
- **Cause:** the plan's draft body was counted and read for trade words, though the slide words call writes every body anew and is held to the
  same rules. The limits were given as maximums, and the planner lands one or two words over them.
- **Rule:** when only an unexplained trade word or an overlong draft body is left, the plan stands and the words call settles it. The planner
  is asked for less than the limit (dek 22 words, heading 10). Any other fault still goes back, with these beside it.
- **Check:** `engine/test_edition_plan.py`.

## E-201 · 2026-12-24 · "Regenerate the picture … Replace the body with …" belonged to nobody, so a post one repair away from done stopped

- **Symptom:** the 7:00 post's review named three pictures or clips to renew (slide 3, slide 7, the cover clip) and the round bought none of them:
  "art or engine", "other findings are open". The next request would have bought a clip and a whole new review first.
- **Cause:** one desk fix held two orders, and the words "body" and "footer" in it read as a layout fault. Slide 3's brief led with a bank building
  and named the cover's mitt last, so the picture showed the building. "Replace the body with '…'" was not taken as finished words, and the writer
  went over the slide's words three times with the desk's own shorter line in front of it.
- **Rule:** a desk fix is read order by order: a redraw is a picture, the rest is words. Lettering inside a picture is the picture's. Slide 3's brief
  leads with the cover's object. A new request repairs what the last round left, once, and then has only the changed slides looked at again.
- **Check:** `engine/test_repair_round.py`, last five.

## E-204 · 2026-12-24 · Every review of the midday test opened with the same gaps: "up 552%", "below their IPO price", "as the slide notes"

- **Symptom:** the first review of midday-2026-12-21-v2 scored 3 and named a gain with no starting point, a price level with no size or date, and a
  drafting note printed as copy. Each needed a repair and a second look.
- **Cause:** the plan's checks read figures against facts, never whether a move says from what. The words check let a note about the slide pass.
- **Rule:** on a deep dive a move names what it is measured from, and "below its IPO price" carries a number; the plan is refused otherwise. A line
  that speaks of the slide or announces "the key point" is refused at the slide words stage.
- **Check:** `engine/test_edition_plan.py`, `engine/test_clear_copy.py`.

## E-210 · 2026-12-24 · Every new build request paid for a whole review before repairing what the last one had found
- **Symptom:** 18 full Sonnet reviews on three test stories in one night. The exports show that 4 of them read slides nobody had touched since the last look,
  and 7 more read a post where one to four slides had changed.
- **Cause:** the round's record, which tells the short second look what changed, belonged to one build request. The next request knew nothing of the last look.
- **Rule:** a review's record says which files, pictures and facts it judged (`cold_read.save` + `post_state.basis`). Code picks the next step from it and
  writes the reason down before any call: reuse, repair first, changed slides, full review, or hold (`engine/post_state.py`). A changed fact cancels the
  approval of the slides on it. A slide back at a refused version, or three looks of one engine without fewer findings, buys nothing more.
  Two workers cannot buy one request twice, and a stage finished on one machine counts on another. A cover clip given up for a still
  (01.mp4 → 01.png, the 24 December post's fifth run) is slide 1 changed, not another post.
- **Check:** `engine/test_post_state.py`, `test_produce.py` (last), `python3 engine/post_state.py <slug>`.

## E-202 · 2026-12-24 · The layout cut the mitt out of its own picture, twice, and a third clip of a twice-refused cover would have been bought

- **Symptom:** the 7:00 post's second look: slide 3 "cut-off orange sliver" (as in the first look, after a new picture), slide 7 half a banner at
  the top edge, the cover clip refused again. Slide 4 was about to print "US pce prices".
- **Cause:** `compose.py` cut every picture at its middle. Slide 3's bought picture held the mitt and ball whole, below the middle, so any new
  picture would have been refused too. Refused clips were counted per build request only, so the next request started at none.
- **Rule:** the cut follows the cover's coloured object on slide 3 and quiet rows elsewhere, near the middle (`crop_at`); `cutAt` on a slide sets
  it by hand. Refusals of a cover's clips are kept on its `motion.refusals`: after two, whoever refused them, the still cover (needs-repair)
  and no purchase, until another cover is picked or `controller_redo` names `loop`. A desk order about slide 1's clip is the clip's. A word in
  capitals inside a fact's own sentence (PCE) keeps its capitals.
- **Check:** `engine/test_picture_crop.py`, `engine/test_still_cover.py` (last four).

## E-203 · 2026-12-24 · The freshness review had named what two posts share, and the engine did not hear it

- **Symptom:** the 7:00 post passed its review (desk PASS, freshness PASS) and stopped at the sign-off: "measured close to midday-2026-12-11 but the
  review names nothing they share".
- **Cause:** both reviews had said it ("picture strip at the foot" and "photo strip fading into the foot"; "top picture band" and "illustration card
  at the top"), but names are matched by concepts, and the place words are left out of those.
- **Rule:** the same picture place named in both reviews is a shared name. A review that names neither still fails, and so does anything resting. The
  taste signal "Composition echo" stays as it was. Note for later: with a still cover, slide 2 is measured too; with a clip it is not (`echo`).
- **Check:** `engine/test_sameness_names.py`.

## E-226 · 2026-12-24 · A finished post was reported as a failed run

- **Symptom:** the last run of premarket-2026-12-24 signed the post off ("done"), and its request said "failed: the studio run ended (success)
  before completing the build stage", so its spend counted as a failed attempt.
- **Cause:** a change request counted as built only when slide 1's file was newer than the run. A run that only had the last checks left makes none.
- **Rule:** a post whose job was marked done during the run is found, new file or not.
- **Check:** `engine/test_signed_off_revise.py`.

## E-205 · 2026-12-24 · Posts from the page builder look alike, and it was found out after the review was paid for

- **Symptom:** six saved posts measured 0.74 to 0.85 against the last five posts (0.75 is an echo). The audit noted it as a taste signal, nobody
  acted on it, and the sign-off could stop on it with every review already bought.
- **Cause:** the page builder has few arrangements and nothing compared them with recent posts before the review.
- **Rule:** before the first render's audit, code sets the slides with the picture above and below the words, measures both against recent posts
  and moves as few pictures as bring the post under the limit (`engine/vary.py`, about 15 s, nothing bought). Slide 3 and reviewed posts stay as
  they are. If a moved picture opens another gate, it goes back.
- **Check:** `engine/test_vary.py`.

## E-211 · 2026-12-24 · Score 5, nothing open, and the post still stopped: "describe slide3Visual"

- **Symptom:** midday test 31 passed the review and failed the sign-off, because the review's sentence on slide 3's picture was empty.
- **Cause:** a short look at slide 5 answers `"slide3": ""`, and `recheck.merged` let that empty answer replace the first look's sentence.
- **Rule:** an empty `slide3` or `rule` in a short look says nothing and replaces nothing.
- **Check:** `engine/test_recheck.py` (last).

## E-213 · 2026-12-24 · A bought picture showed invented stock names and prices
**Symptom.** premarket-2026-12-18-v2, second review: "slide 4: replace or crop the picture so no stock name, price, change or index level is readable".
**Cause.** Its prompt asked for them: "a trading screen displaying the Nifty 50 index level … Glowing numbers". The cover's prompt is checked for
letters, a slide's was not.
**Rule.** When the words call writes a picture prompt, code takes requests for names and figures out, asks for unlabelled chart shapes on any
screen, and ends it on "No readable text, no numbers, no names, no logos". A prompt already saved keeps its wording, so its picture is not
bought twice.
**Check.** `engine/test_slide_build.py` (last two).

## E-214 · 2026-12-24 · Code left "AMD fell of its value" on a slide, and corrections asked for far more than was wrong
**Symptom.** The saved DeepSeek answers of five posts, played again through the words stage: "AMD fell of its value on Tuesday", "Nifty fell or
0.38%", "0.25 percentage points, hundredths of a percentage point", and a slide refused twice for printing its own fact's ₹574. The
first live post of 24 December took four word requests; 9,300 of its 15,300 tokens were corrections.
**Cause.** The code that drops a figure told twice cut the number and left what hung on it, and took "50" in "Nifty 50" for the number behind it. A
comparison joined to a fact later kept "Rs". A correction sent the whole first request again and got pictures, layouts and
answers back for every slide. A repair read two thirds of the first draft's rules, so the render found the rest.
**Rule.** A figure goes with the words that hang on it, or it stays and the writer rewords the line. A correction asks for the wrong words alone. The
words stage asks three times at most. First draft, repair and replay read the same rules (`engine/copy_contract.py`). A repair is told a word limit a
little under what fits: slide 7 of 24 December came back one word over and cost two more requests.
**Check.** `python3 engine/carousel_replay.py` (free, no network): past faults, five saved writing sessions, 21 audit cases. A new failure
becomes one entry in `engine/fixtures/replay/faults.json`.

## E-215 · 2026-12-24 · A cover line two characters too wide was refused twice, and the two requests changed nothing
**Symptom.** The fourth run of premarket-2026-12-24 asked DeepSeek twice for a clearer cover dek. Both answers were good and both were refused: "the new
dek does not fit where the old one stood". The reader's question stayed open.
**Cause.** Each printed line was measured on its own, although the first line had 14 characters free. The refusal gave no numbers.
**Rule.** Code lays a cover dek out again over the lines it has before it refuses it, and a refusal for width says the limit and the length found.
**Check.** `test_a_cover_dek_with_room_on_its_other_line_is_laid_out_again_by_code`.

## E-212 · 2026-12-24 · Printed: "Indian futures follow below", a note to the layout, not to the reader
**Symptom.** Slide 2 of premarket-2026-12-24 printed it because the review itself had proposed it. The fresh reader took it for a layout note, and
stumbled over "previous close of 25,488.00 in futures" in the line under it.
**Cause.** No rule read a sentence that talks about the page, and the reviewer's own words were printed as they came.
**Rule.** A sentence never points at another part of the page. The first draft, a repair and the review's own wording are read alike.
**Check.** Rule `points-at-the-page` in `engine/copy_contract.py`, with an entry in `engine/fixtures/replay/faults.json`.

## E-220 · 2026-12-24 · Free rehearsals of three new stories stopped at the facts, each before a paid call

- **Symptom:** the Rico Auto case fetched a US biotech's fall and two stock tips as extra sources. A stock post's cover label ("NSE: RICOAUTO") wrapped in its box, which buys a second Opus call. The gold-loan case planned the same figure in two headings, which the words call cannot change. It also lost the gold price forecast, and a headline with "7% to 17%" was refused.
- **Cause:** "while" counted as a word that two stories share. "The brokerage estimates … 10%" was not matched to "JPMorgan estimates … 10%". "7-17%" was read as 7 and minus 17%. A sentence about the article's own company failed because it did not repeat the company's name.
- **Rule:** joining words and number words are no shared subject; a broker only reports a figure; both ends of a range are figures; the company in the article's headline need not be named again; "to 150 basis points" is a level, 1.5%; a label's width counts its capitals; the plan check reads repeated figures across headings and deks.
- **Check:** `engine/test_fig_meaning.py`, `engine/test_plain_terms.py`, `engine/test_edition_flow.py`; the saved stories midday-2026-12-17-v2 and midday-2026-12-19-v2 (`engine/edition_case.py run <slug>`).

## E-218 · 2026-12-24 · A Friday post promised "Tomorrow", and a word repaired late never reached its slide

- **Symptom:** test 21 (premarket-2026-12-18-v2, a Friday): the follow slide's "Tomorrow brings Indian investors another look at chip stocks", when
  the next market day was Monday. The review found it, and no rule did.
- **Cause:** nothing compared "tomorrow" with the market calendar. Behind it stood a second fault: words that code repairs while a render starts were
  saved, but a post taken up at its review kept the old words in the slide's picture.
- **Rule:** when the next NSE market day is not the next calendar day, code writes its name (`engine/next_day.py`): always on the follow slide, on
  others when the sentence is about the market. An event the slide's fact puts on that day keeps "tomorrow"; any other one goes back to the writer
  (rule `next-market-day`). Slides whose words the render repairs are set again first (`preflight.set_again`). The cover's words are not covered.
- **Check:** `engine/test_next_day.py`, and a case in `engine/fixtures/replay/faults.json`.

## E-217 · 2026-12-24 · Half of every Sol plan call was Codex's own prompt, and a two-line correction sent the whole plan again
- Symptom: test 21's plan (premarket-2026-12-18-v2) took two Sol calls, 18,583 + 17,378 tokens, against Archit's target of 25,000 for planning. 9,216 tokens of each were Codex's built-in instructions, tool definitions and context blocks, though the call answers one JSON object from the prompt alone. The correction asked about two lines (slide 3's headline and the follow line) but sent all the rules, the house voice, the whole notes and the whole plan again.
- Cause: the bare coordinator call kept Codex's default prompt and tools; `prompt_for` built every correction like a first call.
- Rule: behind phase switch `21_lean_plan` (engine/codex_lean.py), the call replaces Codex's instructions with engine/prompts/codex-lean.md and turns the shell, image, permission, app, environment and collaboration blocks off. A lean call that fails for any reason except a usage limit is made once more as before. A correction carries only the refused slides and parts and the facts they cite (`editorial_coordinator.narrow` / `correction`); a problem that names no slide or part sends the whole plan back as before. Measured on test 21's saved correction: 5,728 → 2,843 prompt tokens before Codex's own share. Tests in engine/test_codex_lean.py.

## E-216 · 2026-12-24 · The Opus cover call spent most of its output thinking and sent a 5 MP sheet
- Symptom: test 21's one Opus cover call cost 26,812 tokens against the plan's 20,000: 15,763 in (brief plus three sheets inside the message) and 11,047 out, of which the JSON answer was only about 4,000.
- Cause: the call ran at the CLI's default thinking effort, and recent.jpg (2400 × 2120) went at full size, about 4,800 tokens where a 1.15 MP copy reads the same.
- Rule: behind phase switch `22_lean_opus` (engine/creative_director.py), a sheet above 1.15 MP is sent as a resized copy and the call runs with `--effort medium` (claude_run.sh `CLAUDE_RUN_EFFORT`). The saved-answer key still names the original sheets, so a resume never buys the call again. On for test 21 until a measured run. Test: engine/test_lean_creative.py.

## E-223 · 2026-12-24 · Good cover clips refused for our own cut, and each refusal bought another
- Symptom: premarket-2026-12-24 went out with a still cover after two bought clips. The first showed the mitt folding over the ball just as
  briefed; the review refused "faint see-through copies of the fingers". The balloon of 23 December was refused for the same double.
- Cause: the loop dissolved its last 0.32 s into the opening. The check for a subject that had not come back (E-146) compared the
  difference with the whole picture (17 %), so a mitt that fills 15 % of it always passed. The refusal then bought a new clip.
- Rule: a bought clip is cut again, never filmed again. `engine/loop_cut.py`: a dissolve only when the subject is really back or the action
  is a flow (water, smoke); else the take's own frames forward and back, to its turning point, whole, up to the words, or only its
  opening. `poster.py loop` takes the first cut that passes its checks; a refusal by the review gets the next one (`motion.cut`); with no cut left
  the post keeps its still as needs-repair. No check was loosened. On the 31 clips saved in git, 23 have a cut that passes.
- Check: `engine/test_loop_ghost.py`, `engine/test_repair_round.py`, `engine/test_still_cover.py`.

## E-219 · 2026-12-24 · The closing headline's figure was refused on the slide that cannot change it
- Symptom: test 33 (premarket-2026-12-17-v2) stopped at slide words after 3 DeepSeek requests: the plan's closing headline "Patanjali Foods sets ₹400 buyback ceiling" was refused because slide 4's body said "It offers up to ₹400 per share".
- Cause: early_checks.closing put every repeated figure on the closing slide, but its headline and dek are the plan's; the words call may only rewrite bodies.
- Rule: a figure the closing slide's headline or dek states, which the earlier slide holds only in a body line, goes back to that earlier slide ("leave it out of this slide's body"); a figure in both headlines stays a closing-slide problem. Test: engine/test_early_checks.py.

## E-221 · 2026-12-24 · RM Inbox's list of posts was saved as cut-off tool output, and every cover pick stopped

- **Symptom:** a free rehearsal stopped at the cover pick with "Expecting value: line 1 column 1". `studio/previews/index.json` on `main` began with "Warning: truncated output" and had lost most of its 32 reels and 72 carousels.
- **Cause:** the hand-finished flow reel (PR 562) wrote the file from the shortened print of a command, not from the file.
- **Rule:** shared JSON is changed by code that reads and writes the file, never pasted from a tool's output.
- **Check:** `engine/test_shared_json.py`: every tracked JSON in `studio/` and `studio/previews/`, `studio/schedule/` and `news/` parses.

## E-230 · 2026-12-24 · A test post's cost note said $0.000 after two runs that had cost $0.004

- **Symptom:** test 33 (premarket-2026-12-17-v2), second run: "Whole post, every run so far: DeepSeek $0.000". The token ledger was right.
- **Cause:** two. Receipts file a "-v2" under its edition, so `post_budget.past` found no run of it (and gave its cost to the edition). And a DeepSeek balance that has not moved yet reads $0.00, which was taken as a bill.
- **Rule:** a run belongs to the post its build request names; $0.00 for a run that sent requests is no bill, the price-table estimate stands in.
- **Check:** `engine/test_post_budget.py` (a_zero_bill…, a_rebuild…).

## E-224 · 2026-12-24 · A whole-post words run checked only the slides it wrote
- Symptom: test 33's second run (premarket-2026-12-17-v2) rewrote slide 6 with one DeepSeek request and passed slide words, then the copy stage stopped the build: slide 4, written in the run before, now held the closing headline's ₹400 (E-219).
- Cause: `slide_build.plan` checks only the slides it asks; a rule that reads two slides can refuse a slide finished earlier, and only the copy stage reads every slide.
- Rule: a whole-post run (no slide numbers given) ends by checking every slide it wrote before, as the copy stage will, and writes again the ones refused now. Test: engine/test_slides_last_round.py.

## E-222 · 2026-12-24 · The writer was never told which amount another headline had taken
- Symptom: slide 4 of premarket-2026-12-17-v2 printed the closing headline's ₹400. Two runs stopped on it (E-219, E-224) and asked DeepSeek four times.
- Cause: the plan's headlines are fixed before the words call, so the clash was known, but only the check after the answer said so.
- Rule: the first request names, for each slide, the amounts another slide's locked headline or dek prints. Test: engine/test_slide_build.py (last).

## E-225 · 2026-12-24 · Test 34 stopped at slide words for three things no writer could put right
- Symptom: evening-2026-12-21-v3, three DeepSeek requests, then "slide 3: 'Belrise' alone (Belrise UK Holdings)" and "slide 5: 54 words (≤ 50), 'margin' unexplained".
- Cause: the subsidiary's own full name was read as Belrise Industries cut short. "Margin" stood in the plan's locked dek, the body had no room to explain it, and an "X is the …" sentence is refused too. Code shortened paragraphs and lists, never a table. The refused answers were thrown away, so the run could not be replayed.
- Rule: a longer company name with its own Holdings, Group or Ltd is whole. Code writes "margin" as "profit margin". A row "Margin | what is left of each sale" explains it. A table over its room loses brackets, side clauses, then a row without a figure. Refused DeepSeek answers stay in the receipts under `refused_reply`, never used as an answer.
- Test: engine/test_slide_build.py (last two), replay case R26.

## E-227 · A paid deep dive stopped on words code could settle (2026-12-24)
- **Symptom:** test 34 (evening-2026-12-21-v3, Belrise) stopped at the slide words after three calls. "Belrise UK Holdings", the buyer's own name, was refused as a short form of Belrise Industries; "margin" stood in the locked dek, which the writer may not change; "AE Group" was printed "Ae Group". Seven slides said "Belrise Industries shareholders", and teaser lines stood in table cells.
- **Cause:** the name check knew one company per first word. A row's `note` was planned, counted and never drawn (compose.py prints name, value, change), so the explanation was lost. The affected group had to stand word for word on each slide.
- **Rule:** what a check refuses and the writer may not touch is code's to put right, before the first call. A field the plan writes must have a cell that prints it.
- **Check:** `engine/test_edition_plan.py` (the six tests of test 34).

## E-229 · A company's short name stopped a paid run (2026-12-24)
- **Symptom:** test 35 (evening-2026-12-21-v3) stopped at the slide words: "'Belrise' alone — write 'Belrise Industries'", in a row's label. Three calls had left it. The same slide said "AE Group keeps more of its sales as profit. Its shareholders …" and meant Belrise Industries' shareholders.
- **Cause:** the check knew the exact words to write and still asked a model to write them.
- **Rule:** a finding that names its own replacement is applied by code (`slide_build.whole_names`), never sent to a writer.
- **Check:** `engine/test_edition_plan.py` (last).
- **Replay:** the run's three real answers are the session evening-2026-12-21-v3 of `carousel_replay.py`.

## E-231 · 2026-12-24 · The writer was asked for things the finding had already answered
- Symptom: six saved writing sessions sent 24 slides back to DeepSeek; two went a third time.
- Cause: "add “the world oil price” in the sentence that uses it" names the exact words, and code still asked for them. A figure in the plan's fixed headline and fixed dek was sent to a writer who may touch neither. "In the 12 months through November" was no period.
- Rule: a finding that names its own remedy is settled by code (`engine/settle_words.py`) after each answer; a change that opens a new finding is taken back.
- Check: engine/test_settle_words.py. The same sessions now send 16 slides back, none a third time.

## E-260 · Three rewrites replaced a table that was already right (2026-12-24)
- **Symptom:** test 36 (evening-2026-12-21-v3) stopped on slide 6 alone: "figure(s) ['2', '2022'] are not in this slide's fact rows" and "'margin' unexplained". The plan's own table on that slide passed every check; only its picture prompt was missing.
- **Cause:** the fallback to the plan's own words (E-186) covered paragraphs, not tables or lists. "Q2" was read as the figure 2, and "margin" behind a digit was not completed.
- **Rule:** when rewrites keep failing, the plan's own body of any kind is used if it passes. A quarter is written in words when the fact says it in words.
- **Check:** `engine/test_slides_last_round.py` (last two).

## E-228 · 2026-12-24 · The cover call was paid, then its headline stopped the post at the dry run

- **Symptom:** test 33's third run (premarket-2026-12-17-v2) passed slide words, copy, the Opus cover call and layout, then stopped at the dry run: option c's headline "Three falls. Now the open." names nothing a reader can check (gate "Writing: named, one home, no gloss").
- **Cause:** the cover call's own validation (`creative_director.problems`) never read the option headlines against `editorial.headline_issues`; only the dry run did, after the call was paid and could no longer correct itself.
- **Rule:** `creative_director.cover_headlines` holds every option's headline to the same check inside the cover call, so the call's correction settles it before layout and the dry run. Test: `engine/test_cover_headline.py`.

## E-232 · 2026-12-24 · A small editor picture was enlarged once and failed "Picture resolution"

- **Symptom:** test 33's fourth run (premarket-2026-12-17-v2) bought its cover options, took option a (the editor's 380×210 picture, mode keep) and stopped at the art stage: the cover render failed "Picture resolution", 1520×840 shown at 1080×1350 (needs a short side of 2160).
- **Cause:** `engine/upscale.py --min-short` stopped at ×4, and `cover_build.sharpen` reused any `-x<need>.png` already there without checking its size. studio/UPSCALE.md step 2 (a second pass when ×4 is still short) was never in code.
- **Rule:** past ×4 a second Real-ESRGAN pass runs on the first, brought down to a quarter of the target so it lands on it (max ×16); `sharpen` makes an existing copy again when it is short of the size. Test: `engine/test_upscale_passes.py`.

## E-233 · 2026-12-24 · A refused wing clip and a refused blank page were each asked for again

- **Symptom:** test 37 (evening-2026-12-21-v3) stopped at its second review: the bought cover clip's wing swung over the dek in both cuts, and slide 7's blank sheet with a pen had been bought twice.
- **Cause:** a refused bought clip went straight to the still cover, though code could move the wing from the cover's own pixels. The slide's picture was a document, and a document without readable words is a blank page; the second request repeated the first with the refusal added.
- **Rule:** when no cut of a bought clip passes and `soft_motion` can move the subject, the free loop is made once (`motion.free`) before the still cover, and never leads to another purchase. A page refused as empty is replaced by the thing the news is about (`repair_round.other_subject`); the plan and slide prompts no longer ask for a page as the subject. The reviewer's own dek for slide 6 was one word over and its margin explanation went unread, so a model was about to be asked again: code now drops the dek's empty word, and "EBITDA margin is the sales share left after …" counts as an explanation. Tests: `engine/test_still_cover.py`, `engine/test_repair_round.py`, `engine/test_slide_build.py`, `engine/test_edition_plan.py`.

## E-234 · 2026-12-24 · The first re-cut a review judged was refused, and the next one moved even more
- Symptom: evening-2026-12-21-v3's bought wing rose through the dek. The review refused the cut to its turn, then the whole take, though a cut that
  stops below the dek was free and never tried.
- Cause: `engine/loop_cut.py` offered the cuts widest first, and a post ends with its still after two refusals.
- Rule: the tamest first: up to the words, to the turn, the opening, the whole take last.
- Check: `engine/test_loop_ghost.py`.

## E-235 · 2026-12-24 · A repeated idea was laid on the wrong slide and stopped the post

- **Symptom:** test 38 (evening-2026-12-21-v3) passed the desk, freshness and cover motion, and stopped on "holding company of AE Group" being told on slides 2 and 3.
- **Cause:** a repeat always went to the later slide. The review had written slide 2 a new dek without the phrase, so its own words already settled the repeat, but nothing looked there.
- **Rule:** a repeated idea belongs to the slide whose finished words from the review drop it (`repair_round.leaves_out`); code prints them. A reader complaint about slide 3's follow line, which no repair could reach, puts the plain "Follow The Rupee Magazine" there (`plain_follow`). Test: `engine/test_repair_round.py`.

## E-240 · 2026-12-24 · Seedream's empty balance failed the art stage instead of making it wait

- **Symptom:** test 33's fifth run (premarket-2026-12-17-v2) stopped at the art stage at 13:51 IST: "Seedream returned HTTP 403 · check BytePlus billing and available credits" for slides 3, 5 and 6, and the run counted as a failed attempt.
- **Cause:** `provider_ready.OUTAGE` knew DeepSeek's empty balance (HTTP 402) but not Seedream's, which BytePlus sends as a 403 with a balance code; the stage read it as a failure of the work.
- **Rule:** the balance wording `seedream.py` prints for that 403 is an outage: the stage waits and runs again alone after a top-up (the growing pauses of `WAITS_MIN`), with no new attempt. A 403 for model activation or permissions stays a failure. Test: `engine/test_provider_wait.py`.

## E-236 · 2026-12-24 · Correct facts were dropped, so one fact filled two slides and every review found it told twice

- **Symptom:** evening-2026-12-21-v3 stopped at its last review in tests 37, 38 and 39, each time on another repeat of the same deal.
- **Cause:** the story had five confirmed facts for six slides. "AE Group estimates revenue of €43 million, EBITDA of €14 million" was dropped although the article prints it: the check took EBITDA for the company. The plan could use one fact twice without looking for a free one. The last repeat was only the phrase saying who AE Group is.
- **Rule:** EBITDA, PAT, EPS and the like are measures, never owners, and must be the same measure in the source (`fig_meaning.same_measure`). A deep dive's fact gets a second slide only when no confirmed fact waits (`edition_plan.waiting`). A phrase that introduces a company is no repeat (`cold_read.introduces`). Tests: `engine/test_fig_meaning.py`, `engine/test_edition_plan.py`, `engine/test_reader_accept.py`.

## E-241 · 2026-12-24 · "For <group>, …" opened the deks of 10 of 22 posts

- **Symptom:** Belrise (evening-2026-12-21-v3) went to a second whole Sonnet review; 4 of the first review's 7 reader findings stood on deks such as "For shareholders, an estimate and one quarter's figure may differ in method." Of the 22 saved posts from 17 Dec, 10 open deks with "For <group>," (23 of 131 story slides), premarket-2026-12-24 on five slides in a row.
- **Cause:** the affected-group check (`edition.copy_errors`) asks that the slide's `who` be printed; the quickest way to satisfy it is to bolt the group on in front of a sentence about something else. The pre-market plan prompt never forbade it; nothing in code refused it.
- **Rule:** `edition.FOR_GROUP` refuses a dek sentence opening "For <group>,"/"For <group>:" at the plan and at the slide words (shared check), with the remedy: the group as the sentence's subject or object ("Bond investors lost the 182-day auction"). The Sol plan prompt and the edition rules say the same. Test: `engine/test_for_group.py`.

## E-237 · 2026-12-24 · Correct pre-market facts were dropped by the figure check
- Symptom: of 23 facts dropped in the saved posts, three more were right as printed in their article: both TCS dividend facts of premarket-2026-12-24 and the Swiss gold exports of premarket-2026-12-18-v2.
- Cause: "FY2026-27" was read as the figure 27; "FY27" counted as a company, so it could also back another company's figure; "advanced 1.2% and 1.5%, respectively" gave the first index's figure to the second; "Swiss" was not Switzerland.
- Rule: a period is neither a figure nor an owner, "respectively" pairs each name with its own figure (`fig_meaning.each_its_own`), a country and its adjective are one owner.
- Check: engine/test_fig_meaning.py (last four).

## E-261 · 2026-12-24 · Every post-market slide 2 would have failed on its own closes

- **Symptom:** the free rehearsal of postmarket-2026-12-21-v2 stopped at slides: "figure(s) 165.62, 923.50 are not in this slide's fact rows".
- **Cause:** `INDEX_NAME` takes the number out of "Nifty 50", and it also took the 83 out of "Sensex 83,165.62". The slide check began using it in E-260.
- **Rule:** an index number is never followed by more digits. Test: `engine/test_slides_last_round.py`.

## E-238 · 2026-12-24 · Readers stumbled over wording the words stage let through
- Symptom: four of Belrise's reader findings and several of the pre-market posts' were a table row that said nothing ("Final price: Can change under the agreement"), a quarter with no year, "wholly owned through other group companies", "the group" with two companies on the slide, "inflation rose 3.8%, after rising 3.9%" under "Inflation slows", and figures of speech ("into view", "news in hand").
- Cause: nothing looked for them before the paid review.
- Rule: code gives a quarter the year its fact states, writes an inflation rate as a rate and drops an empty row a table can spare (`settle_words.tidy`); the rest goes back with the writer's one correction (`clear_copy.one`), and the first request states the rule.
- Check: engine/test_settle_words.py (last four).

## E-250 · 2026-12-24 · A wording helper crashed a paid run, and took its own good changes back
- Symptom: test 41 (premarket-2026-12-24-v2) stopped at slide words with "'NoneType' object is not iterable", after 14,671 DeepSeek tokens.
- Cause: `settle_words.cells` read the body lines of a table, which has none; no saved session had a term to explain on a table. Replaying its answers showed more: a change on a slide over its limit was always taken back, because "51 words" is another line than "53 words"; and "3.8%, up from 3.9%" passed the figure check.
- Rule: helpers that only better the words run inside `settle_words.polish`: an error gives the writer's words back and is printed, the run goes on. A finding that shrank is no new finding (`opened`). A row's "up from" a higher figure becomes "vs". A year, a clock or a digit grouping the fact does not print follows the fact.
- Check: engine/test_settle_words.py; the run's answers are the replay session premarket-2026-12-24-v2.

## E-251 · 2026-12-24 · A paid correction came back and none of it was used
- Symptom: test 41's second slide-word request (3,246 DeepSeek tokens) gave no slide; the plan's own lines stood in for slides 5 and 6.
- Cause: the reader took only `{"slides": {…}}`. The short correction request never repeated that shape, and the answer's text was not kept, so what it said can't be known.
- Rule: an answer is read however it is wrapped (`slide_build.slides_in`), whole slides of a broken one are kept, the correction names the shape it wants, and an unreadable answer's text stays in the receipt.
- Check: engine/test_slide_answers.py.

## E-252 · 2026-12-24 · "% of what?" asked of a move given in points and percent
- Symptom: "gained 58.08 points, or 0.24% from its previous close" was sent back twice in test 41; with that false finding on the slide, code could not settle its length either.
- Cause: the rule knew a move only when the % stood right after the verb (E-196).
- Rule: "gained N points, or X%", "fell N points (X%)" and "X% above its previous close" say what moved.
- Check: engine/test_slide_answers.py.

## E-262 · 2026-12-24 · Four true facts lost, and Opus asked again for a gap inside its own headline
- Symptom: test 42 (postmarket-2026-12-21-v2) kept four article facts, so two slides told Brent and two told Patanjali; its cover call was corrected once (9,893 Opus tokens) for a headline that was fine.
- Cause: "Retail inflation accelerated to 6.17%" names no country in its sentence, so the figure had no owner; "acquire AE Group …, from CAPZA for ₹900 crore" gave the price to the seller; a board date counted as a fact for deep dives only. On the cover, the last line "15.6%." was measured as a big figure that needs 32 px above it.
- Rule: a clause with no name belongs to the article's subject; "from X for ₹…" keeps the buyer; post-market facts with a date and no figure count too; two lines of one type size and left edge are one text, number or not (`spacing.one_text`).
- Check: engine/test_fig_meaning.py, engine/test_cover_ladder.py.

## E-253 · 2026-12-24 · Two true sentences and one repeated line cost test 42 its corrections
- Symptom: postmarket-2026-12-21-v2 used all three slide-word requests; slide 6 then printed the plan's own thin labels.
- Cause: "paid-up equity capital" was read as a move up and "dropped as much as 5.34%" as a share of nothing; a list line told the heading's ₹965 crore again, twice.
- Rule: a word after a hyphen is no move; "as much as", "up to" and "X% lower" say what moved; code leaves out a list line whose only figures stand in the heading, when two lines remain.
- Check: audit case R40; the saved session of that post.

## E-254 · 2026-12-24 · Code cut a figure and left "November inflation reached of prices measured a year earlier"
- Symptom: test 43's slide 4 went on with a broken sentence no check caught; its slide 7 lost all three bullets for being one word over.
- Cause: `heading_echo` takes a figure told twice out of the body, and its list of broken endings had no verb such as "reached" or "hit". The writer's odd "6.17% of prices" came from our own instruction to name every % with "of". A list was never said tighter.
- Rule: a verb never loses its figure: "reached X%, above" becomes "was above", anything else stays for the writer. A move or a rate is written with its period, a share with "of". A list a word or two over is said in fewer words by code.
- Check: audit case R41; the saved answers of that run (replay session postmarket-2026-12-21-v2-b).

## E-263 · 2026-12-24 · Every saved plan went back to Sol, and a slide printed half a sentence
- Symptom: all twelve last plan runs took two Sol calls (7,000 to 10,000 tokens each). Test 43 also printed "November inflation reached of prices measured a year earlier".
- Cause: the closing line was held to the last 15 posts, which Sol never saw, and naming "Indian retail investors" counted as an echo although every slide must name its readers. A dek that names the company its headline names counted as a repeat. "Gold rises as the dollar rally cools" was sent back though its fact holds the level. On the slide, code cut the heading's figure out from between "reached" and "of".
- Rule: the first request lists the closing lines already used; readers' and story names are no echo; a price move without a figure takes the level its own fact prints; a cut that leaves a verb without its object is not made. Replay of the saved first plans: test 43's now needs no second call.
- Check: engine/test_plan_first_answer.py.

## E-264 · 2026-12-24 · A plan refused over one long sentence and a word every slide had used
- Symptom: test 45 (midday-2026-12-17-v2) stopped at the plan after two Sol calls, 20,149 tokens. Left open: a 19-word dek sentence, and "gold loan" unexplained on the follow slide. What Sol had written was not kept.
- Cause: nothing in code could shorten a dek; "gold-loan lenders" on the earlier slides did not count, so the last slide counted as the first use, where nothing can be explained.
- Rule: code drops the side clause of a too long dek sentence or makes two of it, when no other check opens; the last slide need not explain a term the post already used, hyphen or not; a refused Sol answer is kept like a refused DeepSeek one.
- Check: engine/test_plan_first_answer.py.

## E-265 · 2026-12-24 · "Declined 7%" was read as a day in December
- Symptom: test 45 lost its main fact, gold-loan shares down 7% to 17%, although its article prints it.
- Cause: the pattern that takes dates out before figures are compared allowed any letters after "Dec", so "declined 7" went out as a date. Every source sentence with "declined" and a one or two digit figure lost that figure.
- Rule: a month is a whole month name or its short form (`fact_pack.MONTH`, `DATE`, `second_source.DAY`).
- Check: engine/test_plan_first_answer.py.

## E-255 · 2026-12-24 · A redo of the slide words left the broken sentence standing
- Symptom: test 44 was started to write slide 4 of test 43 again; the stage was done in 3 seconds, no request, and the broken sentence stayed.
- Cause: a redo writes only slides a check refuses (E-135), and no check read a sentence that had lost its figure.
- Rule: "reached of", "rose to of", "exceeded above" are refused wherever they stand, so a redo opens that slide.
- Check: audit case R42.

## E-256 · 2026-12-24 · "Inflation rose 6.17% from a year earlier" lost its figure and became another claim
- Symptom: test 46's new slide 4 says "November inflation rose from a year earlier": the source gives a rate, not a rise in the rate.
- Cause: `heading_echo` took the figure the heading prints out of a sentence that states a yearly rate.
- Rule: the figure goes with its "from a year earlier": "inflation was above the band".
- Check: engine/test_slide_answers.py (audit case R41).

## E-257 · 2026-12-24 · A hung set-up left a request "running" for three hours
- Symptom: test 47's machine lost both tries at installing its tools (19:41 to 19:51 IST); the request stayed "running", which blocks its retry for 3 hours. A 7:00 post would have waited as long.
- Cause: `build_now.finish` stopped on a report: `carousel_usage` needs PIL, and PIL is one of the tools that never came.
- Rule: no report stops `finish`; a studio step that was skipped means nothing ran, so the request is due again at once, then at the next half-hourly check, three times at most.
- Check: engine/test_build_setup.py, audit case R45.

## E-258 · 2026-12-24 · A table row that said "large estimated"
- Symptom: test 48's slide 2 went on with "Index trackers · large estimated · buying by rule".
- Cause: the heading printed $320 million; the row told it again, was refused twice, and the third time the writer put words where the figure had been.
- Rule: the first request lists the figures the heading and dek print, the commonest correction of the saved runs. A row with a size and no figure is refused, and the plan's own rows stand in.
- Check: audit case R46; the saved session of test 48.

## E-266 · 2026-12-24 · Eight good facts stopped a run because they had no numbers
- Symptom: test 47 (midday-2026-12-17-v2) stopped at the facts with `KeyError: 'id'`, 2,754 DeepSeek tokens.
- Cause: the answer left out the "id" of every fact, and the code took it for granted.
- Rule: code numbers the facts itself where an id is missing, odd or used twice (`fact_pack.numbered`).
- Check: engine/test_fact_index_drop.py.

## E-267 · 2026-12-24 · Code put a false parent company on a slide, and a table without a figure
- Symptom: test 48 (midday-2026-12-19-v2) reached the pictures on its first attempt, but slide 3 said the stock "was carved out of Vedanta Aluminium", which is the stock itself, and slide 2's table read "Index trackers · large estimated". Three deks were one or two words over their limit.
- Cause: the whole-name rule took the parent "Vedanta" for a short form. The plan asked for a table although the fact's only figure stood in the heading, and the writer was refused for printing it again.
- Rule: a name after "carved out of", "demerged from" and the like, or before "demerger" and "split", is the parent and stays. A table with fewer than two figures left becomes a line of text before the writer is asked. A dek over its limit may lose its opening phrase or its closing reason.
- Check: engine/test_plan_first_answer.py.

## E-268 · 2026-12-24 · A plan stopped on taste, and stood on price targets the desk refuses
- Symptom: test 49 (midday-2026-12-17-v2) stopped at the plan after two Sol calls, 21,168 tokens: 41 words of 38 on slide 7, a dek near its headline, and the rule that a sector post names 2 to 4 companies. Its cover and slide 3 stood on a broker's ₹300 target.
- Cause: after the last call taste lines let a plan through, and word counts were left to the words call, but only when every finding was of the same kind. Nothing kept price targets out of the facts, though the desk refuses them on the finished post.
- Rule: the last answer passes when each finding is either taste or the words call's to settle. A price target or its upside is held at the fact check and the extractor is asked for the broker's business forecast instead. A table the plan wrote itself stays as the stand-in.
- Check: engine/test_plan_first_answer.py.

## E-269 · 2026-12-24 · A second planning call for things code knows
- Symptom: test 50 (midday-2026-12-17-v2) paid Sol 9,642 tokens for a second answer. Among the seven findings: "lens must be sector" and two deks one word over.
- Cause: the planner wrote "Gold-loan lenders" as the lens although the subject was filed as a sector. The dek rules did not know "Since …" at the start, "while the …" without a comma, or "second half … than in the first half".
- Rule: code sets the lens the subject was filed with, and shortens those three forms. The one finding left on that plan, a dek that repeats its headline and names nobody, still goes back.
- Check: engine/test_edition_plan.py, engine/test_plan_first_answer.py.

## E-259 · 2026-12-24 · Our own findings led the writer to two false lines
- Symptom: test 50 (midday-2026-12-17-v2) passed the slide words with "High gold prices drive the loan growth slump" (the facts say weak ones do) and "NIM (profit as a share of sales)". Slides 4, 6 and 7 were sent back although their first lines were right.
- Cause: the glossary explained every "margin" as a share of sales, a lender's too. The one cause was offered to two slides, and the second was then told it repeated the first. Small figures of a cause ("1-2 quarters", "Stage 2") were asked for and refused. A cause the fact already gave was asked for again. No check read a level given in words.
- Rule: a net interest margin has its own explanation. One cause goes to one slide, the first that tells it. The small figures of a verified cause join the slide's fact. The post's own subject words, and the plan's locked lines, make no repeat. A level the facts give only the other way round is refused.
- Check: engine/test_slide_answers.py, replay cases R49 and R50, session midday-2026-12-17-v2.

## E-242 · 2026-12-24 · A long company name stopped the cover call
- Symptom: test 50 (midday-2026-12-17-v2, gold loans) stopped at the cover call after two Opus calls (31,933 tokens): "a line sets 975 px wide in a 950 px block" on both options; Opus's repair chose 92 px, off the type ladder, and was refused.
- Cause: code re-broke the claim onto 4 lines at 96 px, but the fourth line ran into the dek placed 36 px under the claim, so the setting was refused; and when one option still failed, the option code had fitted was thrown away too. The refused Opus answer was not saved, so it could not be replayed free.
- Rule: `cover_build.restacked` moves the blocks stacked on a re-set claim with it (dek pushed down, or claim and label pulled up, inside the safe frame); `fit_type` keeps every option it fitted and returns only the problems left; a refused Opus cover answer is saved as `refused_reply`. Tests: test_cover_build (restacked, four-line claim, fitted option kept). Trial on four saved cover specs with test 50's headline: 8 of 8 options fit (4 failed before).

## E-300 · 2026-12-24 · Two false stops waiting behind the pictures
- Symptom: a free rehearsal of midday-2026-12-17-v2 from its cover options stopped at the render: "Say what happened" on slide 1 and "Follow accent" on slide 3.
- Cause: the plan gave the cover a body line. The cover never prints one, but the audit read it. The follow line stood on slide 3 in plain bold type; the whole-page text reader skipped it, and only the other follow gate looked again at the lower half.
- Rule: the cover keeps its headline and dek alone. "Follow accent" reads the lower half again at twice the size before it says the line is missing.
- Check: engine/test_test7_fixes.py, engine/test_edition_plan.py.

## E-290 · 2026-12-24 · A replay case could pass on a test that was gone
- Symptom: case R53 passed although one of its two tests was not in the repository yet.
- Cause: a listed test that could not be found was left out without a word, so a renamed or removed test only made its case weaker.
- Rule: a test listed for a case has to exist. One that is missing fails the case and is named.
- Check: engine/test_audit_cases.py.

## E-301 · 2026-12-24 · One bad cover line threw away the whole repair
- Symptom: a free rehearsal of midday-2026-12-19-v2 with a failing review ended needs-repair. The new cover line split "Vedanta Aluminium"; the render refused it, and slide 5's new words and the new clip were put back with it.
- Cause: a cover answer was checked for length, figures and meaning, but its company names only at the render, where a round that touched the cover goes back whole.
- Rule: a cover answer that cuts a company's name is refused by itself, before the cover is set again; the other repairs stand.
- Check: engine/test_repair_round.py.

## E-302 · 2026-12-25 · Finished work gave up while waiting for a top-up
- Symptom: three test posts with words and covers done went to "failed" in the night after five waits on Seedream's HTTP 403 (no credit). Nothing would have picked them up after a top-up.
- Cause: an empty balance was waited for like a busy server: about five hours, then the stage failed.
- Rule: an empty balance is tried again every three hours, for five days. A refused try costs nothing.
- Check: engine/test_provider_wait.py.

## E-303 · 2026-12-25 · The repair refused the clear cover line for one character
- Symptom: the first paid review of midday-2026-12-17-v2 asked for a plainer cover. "Against gold whose price moves" was refused, "against gold that moves" went on the cover, and the second review refused that.
- Cause: a new cover line could hold no more characters than the longest old one, 16, although its block had room for 17 at that size.
- Rule: a cover line may use the width its block has.
- Check: engine/test_repair_round.py.

## E-243 · 2026-12-25 · The Opus cover call stayed above 20K at medium effort
- Symptom: five cover calls on 24 Dec took 22,648–24,171 tokens each against the 20,000 target, with phase 22_lean_opus (smaller sheets, medium effort) on.
- Cause: about 12.2K input (prompt and sheets, written to cache) and 10.5–11.9K output, of which the answer itself is about 3,500 (13,300–14,500 characters): about 7,000 tokens of thinking that medium effort did not cut.
- Rule: phase 23_low_effort_opus runs the lean cover call at low effort, per post, on the validation posts first; it needs 22_lean_opus. Measure the first paid call; keep it only if the cover passes its own checks first time. Tests: test_lean_creative.

## E-304 · 2026-12-25 · The review refused a post over a date the repair moved, a percentage its own prices denied, and today's calendar
- Symptom: midday-2026-12-19-v2 failed its second review. "Down 33% in 2026, after listing on 15 June" had become "On 15 June 2026, shareholders were down 33%"; "around 30% below ₹538" stood beside a close of ₹349.80, which is 35% below; and a meeting on 22 December had "already passed" for a post of 19 December.
- Cause: the figure check read number, unit and direction but never the day; the fact check compared a figure with the article, never with the company's own prices; only the desk's half of the review was told the edition's day.
- Rule: a move counted from a day is never told as a move of that day. A distance from a high or low that is more than 3 points off the company's own close loses its percentage and keeps its prices. The blind reader reads on the post's day.
- Check: engine/test_fig_meaning.py, engine/test_trial_facts.py, engine/test_edition_clock.py.

## E-291 · 2026-12-25 · A post could be right in every digit and still tell it wrong
- Symptom: the finished Belrise Industries post (evening-2026-12-21-v3) never said its purchase needs approvals, which the article states with Spain's Ministry of Commerce and Ministry of Defence. Vedanta Aluminium's slide printed "around 30% below June's ₹538 high" beside a close of ₹349.80, which is 35%. Tried on purpose, "Belrise Industries keeps a margin above 30%" passed, although that is AE Group's figure, and so did "closed at ₹306.90" for a price of 10:36 AM.
- Cause: a fact without a figure was held back, so the plan never saw the condition. A figure whose owner did not match any name in its fact was let through. A second date with a close in the same fact switched off the check on prices of the day.
- Rule: engine/claims.py reads each slide against its facts for owner, kind of price, distance and condition. A deal's condition is kept in the source's own sentence, and code adds its short form when no slide says it. Code works a distance out from its two prices. The plan, the slide words, the repairs, the render and the sign-off read the same checks. Nothing is added that the source does not say.
- Check: engine/test_claims.py, replay cases R56 to R59; `python3 engine/claims.py <slug>` reads a saved post free.

## E-292 · 2026-12-25 · An estimate could be printed as a fact
- Symptom: tried on purpose, "AE Group's margin stands above 30%" passed, although the source says "estimated".
- Cause: the figure, its unit and its owner were checked; the word that made it an estimate was not.
- Rule: when the clause that carries a figure says estimate, target, could or the like, the slide that prints the figure says so somewhere in its own words.
- Check: engine/test_claims.py, replay case R60.

## E-293 · 2026-12-25 · The free dry run saw the stop, and the pictures were bought anyway
- Symptom: premarket-2026-12-24-v2 stopped at the cover options: "2 % appears in both ‘far above 2%’ and ‘The US central bank wants 2%’", after two pictures ($0.048).
- Cause: the figure check on the cover ran only on the drawn page. The dry run of 24 December had the same line, but any stop before the render counted as "not finished".
- Rule: the cover's words are read with the same check when the cover call answers and before any purchase. When the dek gives the target's figure, the claim says "target". The dry run stops on a cover refused for its words.
- Check: engine/test_cover_figure_once.py, replay case R61.

## E-294 · 2026-12-25 · GIFT Nifty's move was worked out from an old close
- Symptom: the 24 December pre-market post printed GIFT Nifty -0.06% vs a previous close of 25,488.00. Groww gave that same previous close from 22 December 19:49 to 24 December 10:02, over the close of 23 December.
- Cause: the reading's time and its arithmetic were checked, never whether the close under it was the last one.
- Rule: a previous close that an earlier reading already had before the last close is an old one. The slide then prints the level and its time, no move.
- Check: engine/test_gift_old_close.py, replay case R62.

## E-295 · 2026-12-25 · A true percentage was replaced with another company's
- Symptom: reported by Account 2 (B1) and reproduced: with only Vedanta Aluminium Metal's close of ₹349.80 in the facts, "Vedanta shares are 12% below their 52-week high of ₹526" became 33%, in the facts and in a locked heading. A true "more than 30% below" became 35%. No saved post had it.
- Cause: PR 617 took any shared word for the same company, and read "more than 30%" as 30%. A figure could also pass from Vedanta Aluminium Metal to Vedanta.
- Rule: a price belongs to one company by its whole name; only Limited, Industries and the like may be left out. The line speaks for itself before its heading. Two names, or an unclear one: nothing is changed. The fact check uses the same function as the slides.
- Check: engine/test_one_company.py, replay case R63.

## E-296 · 2026-12-25 · One slide was compared with itself
- Symptom: the free dry run of premarket-2026-12-24-v2 failed "Spacing": tag→body gaps differ across the annotated-object slides. Only slide 3 has that layout; its dek stands 56 px over the rows and its rows 77 px over the follow line.
- Cause: the check counted gaps, not slides. A paid build would have gone into a repair round for it.
- Rule: a gap is held against the same pair on another slide only.
- Check: engine/test_spacing_one_slide.py, replay case R64.

## E-297 · 2026-12-25 · The parent company's true name was refused
- Symptom: midday-2026-12-19-v2 (test 55) refused the review's line "The demerger split Vedanta into four companies": write 'Vedanta Aluminium'. Written that way it would be false.
- Cause: E-267 allowed the parent only right after or before a few set phrases ("carved out of Vedanta").
- Rule: the short name is the parent when its sentence speaks of the split and prints no price or percentage. With a figure it stays refused, so nothing crosses between the two companies (E-295). One rule for the check and for the code that fills names up; the set phrases are gone.
- Check: engine/test_parent_name.py, replay case R65.

## E-298 · 2026-12-25 · A figure could change its quarter
- Symptom: tried on purpose, a net profit of ₹120 crore of the second quarter of FY27 passed as the third quarter's, the December quarter's and FY26's, in the fact check and on a slide. "Q2FY27" written together lost a right fact instead.
- Cause: quarters and years are taken off before figures are compared, so that "27" is no amount; nothing compared them afterwards.
- Rule: claims.quarter reads the quarter beside the figure in any wording (Q2 FY27, second quarter, September 2026 quarter, July to September) and holds a fact or refuses a slide that gives the figure another one. A comparison with the year or quarter before is not judged.
- Check: engine/test_quarters.py, replay case R66.

## E-305 · 2026-12-25 · One wrong slide cost a second full review
- Symptom: Belrise needed five Sonnet looks (110,416 tokens), three of them full. The first review of midday-2026-12-19-v2 found one wrong slide, and the second look was again a full one (27,798 tokens), which then refused two slides the first had passed.
- Cause: the review also writes clearer lines for slides that are not wrong; printing them changed most slides, and "most slides changed" bought a full review. Where such a line used a figure of another confirmed fact ("closed at ₹349.80 on 18 December") code refused it, and the writer model asked instead wrote the lines that were refused.
- Rule: a slide that prints the last look's own words, untouched since, is read as words and its figures checked; only the other changed slides are sent as pictures. The review's own words may use any confirmed fact, which then goes on the slide's record.
- Check: engine/test_post_state.py, engine/test_repair_round.py.

## E-306 · 2026-12-25 · The desk refused verified lines it was never shown
- Symptom: the first review of postmarket-2026-12-21-v2 refused three slides for "unverified" lines: investors welcoming a move into defence, costly oil straining the import bill, and Regulation 15. All three stand in the articles. The repair took them out, and a second full review followed.
- Cause: each fact carries its why, background and comparison, checked against its article, and the slide writer is told to use them. The desk's pack printed the fact alone.
- Rule: whatever the writer may use, the desk and the repair writer read too, marked as verified and as printing no new figure.
- Check: engine/test_clear_copy.py.

## E-270 · 2026-12-25 · A ribbon over half the headline line passed every check of the clip, twice paid for at the review
- Symptom: postmarket-2026-12-21-v2's ribbon rose through the headline and midday-2026-12-17-v2's earring stood over a word of the dek. Both clips
  passed `poster.py loop`; Sonnet refused them, about 27,000 tokens a look.
- Cause: the check took the covered share of all the words on the cover (13 % and 1 %, against 18 %). One lost line hides in that.
- Rule: each printed line is judged by itself. A cut that covers more than 35 % of one line is refused by code; the "up to the words" cuts end
  before the subject covers one word, or 5 % of a line. On both saved clips the first cut now keeps the lines readable, for nothing.
- Limit: a small overlap still reaches the review (a silver ribbon behind 23 % of a last line passed it on midday-2026-12-19-v2).
- Check: `engine/test_loop_ghost.py`.

## E-244 · 2026-12-25 · A cover headline that tells no event
- Symptom: test 57 (gold loans): all three Sonnet reviews refused the cover "Manappuram Finance lends against a moving gold price" (about 27K tokens a review); the event, JPMorgan cutting the stock to Neutral, was in the facts.
- Cause: the cover call's own checks asked only that the claim names something a reader can check (E-228); a standing state names a company and passed.
- Rule: `creative_director.says_what_changed` holds every option's claim to a figure or a word for a move, call or deal, before any picture is bought, and the prompt asks for it. On 69 saved cover titles it flags 5, each a state or a mood ("Trump pulls the strings", "Pre-market news: all you need to know."). Tests: test_cover_headline.

## E-307 · 2026-12-25 · The fact check held a story's main news and every "per cent"
- Symptom: a free check of two new stories lost four right facts: Pernod Ricard India's confidential IPO filing, its possible $1 billion raise, Lupin's inhaler cutting emissions "by over 90 per cent", and how long Lupin has owned Medquimica.
- Cause: a fact without a figure was compared after taking off the headline's own words, which left the headline's news too short to look for; "90 per cent" was read as a bare 90; "it might raise $1 billion … by the French parent" was given to "French". A year in such a fact was never compared.
- Rule: "per cent" is %. "It" is the company before it. A fact without a figure may be found with the headline's words, and its years must stand in the same passage.
- Check: engine/test_fig_meaning.py, engine/test_trial_facts.py.

## E-245 · 2026-12-25 · Account 2's package, patches 01–05 (facts and audit receipts)
- Symptom (reproduced on main by the package's own tests, offline): the audit said "two named sources" of facts resting on one article (A1); an index close beside a second date went unchecked (A2, S&P 500 7,174.92 intraday for 7,196.60 on 18-v2); a figure passed under another company's name (A3: 343 of 1,209 altered facts accepted, 142 with the patch); a wrong day or financial year passed (A4: 27 of 37 and 9 of 10, then 6 and 1); a cut-off facts answer stopped every retry (A5).
- Cause: the source columns read by position with a `who` column first; every date in a sentence taken for the close; a name shared anywhere in the article carried a figure; dates stripped before figures were compared; the whole answer parsed or nothing.
- Rule: carousel.named_sources, second_source reads the close's own clause, fig_meaning.subject_near (title or 600 letters around the figure), fact_pack.dated_as (HOLD date_not_in_source), fact_pack.facts_in keeps whole facts. Tests: test_source_count, test_close_second_date, test_owner_holes, test_fact_dates, test_facts_in. Watch HOLD and DROPPED counts in the first three builds (03 and 04 are stricter).

## E-246 · 2026-12-25 · A failed enrolment let a daily post fall to the old planner path
- Symptom (from reading the code, Account 2's simplification audit S2; never seen live): studio_run.sh turned any enrol.py error into a warning; the post was then missing from controller.trial_slugs and the old planner path (over 100M tokens a finished post) ran.
- Rule: enrol.py exits 2 for a carousel edition it could not enrol; studio_run.sh retries once and then stops the build with the reason (Retry after the routing file is fixed). Other slugs keep the warning. Tests: test_early_checks (enrol exit codes, the shell stop before the market gate).

## E-308 · 2026-12-25 · The desk's own corrected line was refused for the figure it corrected
- Symptom: Vedanta Aluminium (test 55) stopped on slide 3 alone. The desk had rewritten "On 15 June 2026 … were down 33%" as "Shareholders who bought at listing on 15 June 2026 are down 33%", and its line was refused with "the figure is still there: 33".
- Cause: the desk also marks the figure in the old line as wrong, and every marked figure had to leave the slide, whatever the desk's new line said.
- Rule: a figure stays when the desk's new line keeps it and the fact it names is confirmed and holds it. Without either, it still goes.
- Check: engine/test_repair_round.py.

## E-247 · 2026-12-25 · One build request's spend counted on every continuation
- Symptom: the gold-loans test (build-20261224-221946, midday-2026-12-17-v2) showed $1.22 in studio/post-tokens.json; its receipts hold $0.2026 once. Account 2 found the $0.2028 six times. Across 45 posts the ledger said $25.62 where it should say $23.62 (7 posts).
- Cause: token_ledger.attempt() read dollars, minutes and commands per request (run_report.measure), and a request that went on after a limit has one receipt per attempt, so each attempt carried the request's whole spend. run_report.whole_post added the request's clock once per attempt too.
- Rule: a request's dollars, minutes and commands stand once, on the attempt holding its pictures or clips (else its last); the others say `counted_in`. Receipts are never changed. Every attempt is labelled fresh, rework or continuation, and `waited` when it ended on a limit or provider wait. First-pass acceptance (steps passed on their first answer, of steps run) is read off each build and summed per post.
- Check: engine/test_token_ledger.py (pays once, first pass).

## E-311 · 2026-12-25 · Look A three days running on the flow reel
**Symptom.** flow-2026-12-23, -24 and -25 were all look A, against "never one look three days running" (FLOWVIZ §2).
**Cause.** The code picked the company first and the look after. Adani Enterprises' staff band is under 3 % of sales, too thin for look B, so
look A was all that was left.
**Rule.** After two look A days the pick passes over companies look B does not fit; if none fits, look A runs again.
**Check.** `test_a_third_day_of_look_a_goes_to_a_company_look_b_fits` (engine/test_flow_build.py).

## E-309 · 2026-12-25 · Two right corrections refused, and a passed post stopped for a lost sentence
- Symptom: post-market (test 56) kept "Belrise" on its cover because "Belrise Industries had its best day since listing." had 50 characters where the old line had 39; its picture and clip then waited, since a finding was open. Gold loans (test 54) kept "Q3 FY27" because "October to December" lost the figure 27.
  Gold loans (test 57) then passed the desk with nothing blocking and still ended as failed: the short second look had dropped the sentence on slide 3's picture that the final record needs.
- Cause: a cover line was judged by counting letters, not by its width; the figure check read a period code as an amount.
- Rule: a cover line is measured in the cover's font over the frame's width, a dek may shrink by a tenth. A full name the desk spells out is written by code when the facts hold it and no other company there starts with that word. A quarter or half year told in its own months is not a lost figure; other months are.
- A slide that only prints the review's words keeps the sentence on its picture; a look that has lost it is asked for it with the next one.
- Check: engine/test_repair_round.py, engine/test_post_state.py.

## E-310 · 2026-12-25 · Every plan bought a second Sol call, often for one line
- Symptom: 18 of 19 saved builds paid the planner twice, 7,400 to 9,700 tokens for each second call on 24 December.
- Cause: any fault in the first plan went back to Sol, also a dek of 18 words, a dek that repeats its headline or a definition glued to it. The slide words call writes those slides next anyway, but found the headline and dek locked.
- Rule: when every fault is the wording of a headline or dek on slides 2 to the last but one, the line is left open with its fault named, and the slide words call writes it under the same checks. A wrong fact, story, picture plan, closing line or cover line still goes to the planner.
- Check: engine/test_plan_wording.py. Replay of six saved first answers from 24 December: three need no second call, one of them already by earlier fixes.

## E-320 · 2026-12-25 · A fall "since listing" that its fact counts over the year
- Symptom: Vedanta Aluminium's cover (midday-2026-12-19-v2) said "Shares are down 33% since listing in June"; the article says 33% in 2026, and from the first close (₹495.90) to ₹349.80 it is 29.5%. The reviewer's own correction repeated the mistake. Slide 3 also dated the fall to the listing day, and the saved post still passed the figure check.
- Cause: no check read the period a change is counted over. The checks on direction, unit and day ran while slide words were written, and not on the cover, at the render or at the sign-off.
- Rule: a % keeps the period its fact gives (year to date, since listing, year on year, week, month). "Since listing" for a year-to-date fact is put right by code on slides and cover; anything else goes back to the writer. One function (claims.slide) now judges figures at the plan, the slide words, the cover, the render and the sign-off, and --force does not pass over it.
- Check: engine/test_change_period.py, case R67. All 13 saved posts with a fact table and all 24 saved cover options: only this post is refused.

## E-311 · 2026-12-25 · A free cover movement promised that code could not make
- Symptom: post-market (test 56) had its bought clip refused. A free rehearsal of the next run spent the repair round on a free movement, failed, took every repair back and stopped.
- Cause: the free movement counted as available whenever the action named something soft. This ribbon can only move 4.1 % of the picture, 6.25 % is needed.
- Rule: a free movement is available only when code can really make it from the saved cover picture. Otherwise the still cover stands at once and the post finishes as needs-repair.
- The rehearsal also filmed a stand-in clip where the real call hands the saved one back; it now reuses it like the real call.
- Check: engine/test_still_cover.py, engine/test_model_budget.py.

## E-312 · 2026-12-25 · Three true facts of five held because of the article's own date
- Symptom: the first story of validation window V1 (Lupin sells Medquimica) stopped at the fact check: "only 2 are printed in a fetched article". The regulator's approval, "part of Lupin since 2015" and the local affiliate that stays were all held.
- Cause: the fact call ends each sentence with ", as of 20 December 2026". A fact without a figure must be found in the article's own sentence, and no sentence prints that date.
- Rule: the day the article came out is taken off the end before the sentence is looked for. Any other date, and any date that says when something happens, still has to be in the article.
- Check: engine/test_fact_own_day.py. Of 20 held facts saved from earlier posts, only these three change.

## E-313 · 2026-12-25 · The same story held again: the article's date in the middle of a sentence
- Symptom: V1 story 1, attempt 2, had 4 usable facts of the 5 it needs. "The Medquimica sale, announced on 20 December 2026, involves ..." and "After the divestment announced on 20 December 2026, ..." were held.
- Cause: E-312 took the article's own day off only at the end of a sentence, and the fact prompt itself asks for a date on every fact. "Sells its Brazilian arm" was not read as a deal, so the approval it still needs was not kept either.
- Rule: the article's own day is taken off wherever it stands as a reporting date. The prompt says not to add it. The sale of a subsidiary, arm, unit, division or stake is a deal, and keeps the approval it still needs.
- Check: engine/test_fact_own_day.py; both saved answers of story 1 now give 5 and 6 usable facts.

## E-321 · 2026-12-25 · The plan check refused the figure code had just put right
- Symptom: on the plan of midday-2026-12-19-v2 code printed "35% below June's ₹538 high" for the plan's 30%, and the plan check then answered "numbers not in fact F03: 35%". Two Sol calls would be paid and the plan would still fail. Found by Account 2 (patch 10) and reproduced on the saved plan.
- Cause: a slide of a plan has no fact line yet, so the worked-out figure was noted nowhere.
- Rule: code notes the figure on the slide ("worked"); the plan check and the slide's fact accept it. A reply cannot bring its own. When "since listing" becomes "this year", the slide's label and its named group change with it.
- Check: engine/test_claims.py, engine/test_change_period.py, case R69. R68 covers the Lupin stops (E-312, E-313).

## E-322 · 2026-12-25 · A true plan refused because a group was read as a company
- Symptom: two saved plans that used to pass stopped at the plan after PR 617: "Gold-loan lenders face an 83% chance of a rate rise" and "Belrise Industries is buying a business that sold €25.74 million". Each would cost two Sol calls. A plan with "15-20%" was refused against a fact code had written as "15% to 20%". Found by Account 2 (patch 13).
- Cause: a capital letter at the start of a sentence made "Gold-loan" a company. A business a line leaves unnamed was taken for the company that opens the line. Only the fact's range was rewritten, never the plan's.
- Rule: a hyphenated word with no capital after its hyphen names a kind of thing, never a company; no list of endings is kept. "A business that ..." may carry a figure when the slide's heading names the figure's owner. Ranges are written out on both sides. "From its listing price" counts as since the listing.
- Check: engine/test_claims.py, engine/test_change_period.py, case R70. `python3 engine/edition_case.py run midday-2026-12-17-v2 --until plan` and the same for evening-2026-12-21-v2 pass.

## E-248 · 2026-12-25 · The planner never heard the rules its fixed lines are judged by
- Symptom: of the 35 lines the fresh reader quoted as unclear in the four first reviews of 24-25 Dec (Belrise, post-market, gold loans, Vedanta), 24 were the plan's own headings and deks ("a thinner cushion", "a reprieve", no forecaster, 3% growth with no earlier rate, "Friday" with no date). Account 2, FIRST-PASS.md.
- Cause: no later step may change a planned heading or dek, but "no figure of speech", "who made the forecast" and "of what, from what" were told only to the slide-words call; the session rule asked for "Friday's close" with no date.
- Rule: the plan call hears those rules (clear_copy.PLAN_RULES); a slide naming the last session's weekday gives its date once, only when a fact gives that date (else the figure check refuses the date; Account 2's review); four glossary terms added. Account 2 patch 11, unchanged. Unproven until a fresh paid post's first review.
- Check: engine/test_clear_copy.py (planner hears the rules).
## E-249 · 2026-12-25 · E-247 hid a second purchase in one request; a retry was read as a fresh start
- Symptom: with E-247, a request whose two attempts both bought pictures showed one purchase ($0.20 for $0.40); a request's first attempt read "resume", so "since its last fresh start" lost tokens; a stage row with no time raised KeyError and dropped a post's dollars (premarket-2026-12-21, postmarket-2026-12-18 showed $0).
- Cause: E-247 moved the request's whole spend to one attempt and zeroed the rest, instead of measuring each attempt by itself; run_report read rows by request name only.
- Rule: every attempt is measured from its own receipt and the step rows between the previous attempt's receipt and its own (run_report.window/rows_of). Nothing is zeroed. Media dollars equal the receipts' on every retried request (conservation test). Account 2 patch 09.
- Check: engine/test_token_ledger.py (each attempt its own spend, retry not fresh, one clock, timeless row, receipts conservation).
## E-330 · 2026-12-25 · Stopped chats were never restarted: the scan gave up and said "none"
- Symptom: after today's usage limit, the hourly restart of stopped chats printed "QUEUED 0" while chat jobs sat open (Account 2, scheduling/DEFECT-stopped-chats).
- Cause: jobs.py fetched every claude/* branch's whole tree at depth 1 (over 4 min for 217 branches), was cut off at 25 s, then read the refs it had and reported nothing to restart; reading them was one `git show` per job per branch (~30,000 processes).
- Rule: the scan fetches the branch tips' commits (tree:0), then in one request the root trees of branches touched in the last 7 days (no blobs), then in one request their job files, and reads them through one `cat-file --batch`: about 8 s in all. autoqueue never prints "QUEUED 0" on a list it could not read: a fetch that fails or passes 150 s exits 3 with an ::error:: line.
- Check: engine/test_early_checks.py (batch read, loud failure).
- The RM kick (engine/kick.sh, set -euo pipefail) goes on with the due runs when the scan fails, and its last line, the kick's reply, ends "✗ stopped chats NOT checked" (Account 2's DEFECT-stopped-chats: the kick hid the message). Check: test_kick_goes_on_and_says_so_when_the_branch_scan_fails.

## E-314 · 2026-12-25 · True facts held over the article's own year, weekday or the sentence next door
- Symptom: a free check of the next validation story and of every fact held so far found more true sentences held: "in November 2026" where the article prints "in November", "on Tuesday, 22 Dec 2026" where it prints "On Tuesday", and Pernod Ricard's main news, because the next sentence says "without mentioning any further details".
- Cause: each year had to be printed in the same sentence, and a "without" anywhere in a two-sentence passage counted as a denial of the whole passage.
- Rule: the article's own year and a weekday within a week of it count as printed. Yes or no is read in the sentence that holds most of the fact. A day the article never prints is taken out of the fact, so it does not reach the slide either ("filed on 21 December" when the article does not say when).
- Check: engine/test_fact_own_day.py. Over all saved posts eight held facts pass now, each read against its article, and none that passed is held.

## E-315 · 2026-12-25 · The fact check judged wording, not support
- Symptom: E-312, E-313 and E-314 each freed one form of words, and the next one would have stopped a paid build again (Archit, 25 December: fix it structurally).
- Cause: a fact without a figure had to resemble a sentence of the article. One that did not was held, whether the article supported it or not. The same test let a wrong company through when enough other words matched.
- Rule: such a fact passes as written only when one passage holds four in five of its words, every name in the same order, every day and year, the same yes or no, and is as certain as the fact. Otherwise the article's own nearest sentence takes its place, if it holds at least half of the fact and one of its names, stands on its own, names no outlet and is not told by another fact. Without such a sentence the fact stays held.
- So a wording costs no fact, and a false claim is replaced by what the article says.
- Check: engine/test_fact_own_day.py, with six false claims (who did what, another company, year, day, the opposite, surer than the article).
- Pre-market drafts follow the same rule where an article's own figure is accepted. On seven saved pre-market posts eleven more facts pass, none is lost.
- Account 2's review (25 December): a weekday is the one in the week up to the article, never the next; a rumour, a denial or a refusal does not confirm an approval; buyer and seller may not change places, in facts with a figure too (`fact_pack.swapped`). No saved fact changes its status.

## E-323 · 2026-12-25 · Code's own wording cut a company out of its sentence
- Symptom: "Indian Oil shareholders must hold the share by 30 December" was printed as "Indian Oil the record date is 30 December". Where the slide named its affected group only there, the plan was sent back as well. Found by Account 2 (patch 14); Monday's top story is next week's record dates.
- Cause: the correction in event_words.fix replaced from the word "shareholders" on, without reading who stood before it. Two others had the same fault: "Indian Oil raises prices" became "Indian Oil could raise prices", and "Vedanta shareholders who bought at listing" lost its company in claims.right_span.
- Rule: code replaces a clause only when it has read its whole subject, and the new wording keeps the company and the slide's affected group. A clause it can't read whole goes to the writer with the reason.
- Check: engine/test_event_words.py, engine/test_change_period.py, case R71.

## E-324 · 2026-12-25 · A close dated on a holiday passed as a fact
- Symptom: an article of Thursday 24 December, 18:13, says the rupee "closed at 92.93 per dollar on Friday". Friday was a holiday, and the fact check answered OK because the article says so. Found by Account 2.
- Cause: a fact's day was only compared with its article, never with the trading calendar.
- Rule: a price closes, opens or moves only on a day the market traded, and never after its article came out. Where the article's own time shows which session had just ended, code puts that day in. Otherwise the fact is held ("market_shut").
- Check: engine/test_session_day.py, case R72. On every article saved in the studio the rule changes no true sentence.

## E-331 · 2026-12-25 · A validation story could start without its switches
- Symptom: Account 2 found premarket-2026-12-28-v2 (V1 story 4) in none of the switch lists. engine/enrol.py copies settings only to a live date, never a -v2 copy, so the paid build would have run the old planner path.
- Cause: being a validation story was a promise in the status file, not something the build checked. test_validation_set only checks the slugs already declared.
- Rule: a test build of a carousel edition (controller_test, or a reason starting TEST BUILD, REHEARSAL or VALIDATION) starts only if its slug is declared in validation.slugs and is in every list validation.lists names for its kind. Otherwise studio_run.sh stops before any model call and names the missing lists. `validation_gate.py --add <slug>` declares a story with a declared sibling's switches. Live builds are untouched.
- Check: engine/test_validation_gate.py. Every test build of an edition since the validation set began (24 Dec, 34 requests) passes; the 22–23 Dec ones, run before it, would have been stopped.
## E-316 · 2026-12-25 · A line beside the fact was called its cause
- Symptom: November's inflation was put down to December's oil prices; Lupin's sale got "Lupin agreed to divest its Brazilian arm" as its own reason, and a slide then wrote "The buyer is a subsidiary, so Lupin agreed to divest". A deal also carried the article's own day as the day it was agreed.
- Cause: a why was kept once the article held its words anywhere. Nobody asked whether the article gives it as the reason for this fact.
- Rule: a why stays only when its passage speaks of the fact and joins the two (`clear_copy.gives_reason`). Otherwise it is background, and a why that says the fact again goes. Saved packs pass the same check when the words are written. A deal keeps no date its article does not print.
- The final review was told every why is verified (E-306). It now hears that a why was found near the fact and has to be able to be its cause.
- Check: engine/test_assurance.py. On the saved posts 21 whys changed place or went.

## E-317 · 2026-12-25 · Lupin's third run paid for the cover call before its words were checked
- Symptom: midday-2026-12-20-v2 stopped at the free dry run because slide 2 never named its affected group, after 21,973 Opus tokens. Slide 5 also promised "Brazilian customers keep their supply", which the article does not say.
- Cause: the words step did not ask the dry run's group rule, and no check compared a promise with the article.
- Rule: `slide_build.check_all` asks for the group (Account 2's patch 12; lists count too) and `claims.stronger` refuses a promise or a "so" the article does not back, before the cover call.
- Check: engine/test_assurance.py. On every saved post with its articles only the three faulty Lupin slides are refused.

## E-318 · 2026-12-25 · The new promise check refused a true line, and a false one passed beside it
- Symptom: Lupin's fourth run stopped at the slide words. "Brazilian customers will still be served through a separate local company" was refused three times although the article backs it. Asked to name its affected group, slide 2 wrote "Shareholders in Lupin Ltd back a sale", which no article says, and passed.
- Cause: "still" was read as a promise. The free rehearsal used words written by hand, so it never met the writer's own. Nothing asked whether the named group really decided or reacted.
- Rule: "will still" and "will keep serving" are no promises. A group decides or reacts only when a sentence of the article says that group did (`claims.decided`). Code settles all three cases itself (`claims.settle`): the group "sees" the sale, a false "so" becomes two sentences, an unbacked promise goes. A redo does this before it asks anybody. A rehearsal of slide words replays the last paid answers, never hand-written ones.
- Check: engine/test_assurance.py; the three saved answers of that run now pass after two rounds.

## E-325 · 2026-12-25 · The failure replay reported repairs nobody had made
- Symptom: two false results before any was published. The first full run printed PASS with all 84 replays broken by their own set-up. The second counted 22 of 96 old failures as cleared; 9 of those were days a picture provider was out, which the stand-in picture passed. 15 answers nobody had saved, or articles the replay could not read, were listed as another finding.
- Cause: anything that no longer stopped counted as a repair, and anything that stopped counted as a finding, without asking whether the engine or the stand-in decided it.
- Also: a third count, sent out before it was caught, gave builds without a saved answer another run's words: Lupin's fourth attempt read as cleared, and its post as finished.
- Rule: a replay is `cleared` only when the engine passes the stage on that build's own files and its own model answers, taken or refused; a build whose answer was not saved is counted as `unsaved`. A provider's outage, an answer that was not saved and a finding about the real clip are counted apart, and a replay that breaks fails the run.
- Check: engine/test_replay_history.py, case R73.
## E-319 · 2026-12-25 · A finished post stopped at its last check, on three things a free look could have shown
- Symptom: Lupin's fifth run (midday-2026-12-20-v2) had desk PASS and reader 4, and failed at certify. "Sameness review" heard no shared element although the reviewer had written "photo in an upper band" four times. The bought cover clip was refused in every cut: the flowers reach up behind the dek's box, 23 % of the motion was under it. One reader question stood through three looks, because the review's own line for the last slide opened with "For Indian pharma investors:" and was refused for that opening alone.
- Cause: `sameness.PLACES` knew "top" and "upper half" only. Free movement knew no flowers and moved what stands behind the words too. The who rule had no way to take a right line with a wrong opening. A redo of the loop judged the refused clip again, read the older review as a refusal, and asked for a new look before printing the lines the last one had written.
- Rule: a band, strip or third counts as a place. A soft subject never moves behind the words, nor where it leaves the picture (`soft_motion.under_words`, `from_edge`). The group goes inside the sentence by code (`repair_round.group_inside`). A take refused in every cut is not judged again (`still_cover.free_first`), an older PASS is pending until the next look, and saved lines go on before that look.
- Check: engine/test_soft_motion.py, test_sameness_names.py, test_for_group.py, test_end_stage_pending.py, test_loop_then_words.py. Before a redo is queued: `python3 engine/rehearse.py <slug> --redo <stages>` runs the exact next request on the saved verdicts, for nothing.

## E-332 · 2026-12-25 · The review was asked to name a likeness it was never shown
- Symptom: "measured close to <post> … but the review names nothing they share" failed the paid review in 21 saved audits of 7 real posts (Account 2, 25 Dec), Lupin's among them: its slide 3 measured 0.81 against evening-2026-12-11 slide 3.
- Cause: the free measurement (`sameness.echo`) runs after the review, and the reviewer was never told which slides code compared. Since 16 Dec the five "recent" posts are the last published ones (evening-2026-12-11, -16, midday-2026-12-11, premarket-2026-12-09, postmarket-2026-12-10), and slide 3's house recipe (picture above, follow footer below) measures close to theirs. Against those five, the 41 rendered posts before 14 Dec average 0.675 at their closest, the 27 since 16 Dec 0.723, and 16 of the 27 reach the 0.72 line where the review must name a shared element.
- Rule: the review's freshness part names each measured pair (`sameness.asked`, from the same ECHO_ASK line the gate uses) and shows them side by side, this post on the left (`cold-read/measured-pairs.jpg`, attached in the inline review). The reviewer names what they share in its one call; a shared element that is resting still fails. The gate and the thresholds are unchanged.
- Check: engine/test_measured_pairs.py.
## E-333 · 2026-12-25 · A post-market read stories that came out after its cutoff, and missed in-time ones lower down
- Symptom: post-market 18 Dec (V1 story 3) would read 5 usable stories: only 5 of the first 8 ranked candidates came out before the 19:30 cutoff, and four stories filled five slides (Account 2, 25 Dec). Eight in-time stories sat at ranks 2 to 17.
- Cause: `fact_pack.candidate_urls` took the first n candidates and only then refused late articles one by one; `reserve_stories.clusters` offered late ones as reserves too; reserve reading was on for pre-market only.
- Rule: a candidate whose only article is newer than the post's cutoff (`edition_clock.too_new` on its `newest`) is skipped before counting; a story with more outlets is still read but not counted. Late single-article stories are no reserves. Post-market validation posts read reserve stories (12_reserve_stories), so a short day gets one extra call or a clean stop at facts instead of repeated slides.
- Check: engine/test_late_stories.py. On 18 Dec the first eight counted stories are all in time (was 5 of 8).
- V1 story 3 moves to postmarket-2026-12-16-v2 (Archit 13:54 IST: "Use 16 December if 18 December lacks sufficient evidence"); 16 Dec has 25 of 25 candidates in time.
## E-326 · 2026-12-25 · Faults the merged fixes still let through (Account 2's fix set 21 to 27)
- Symptom: five faults on main after PRs 645, 650 and 652. A dek opening "For shareholders," passed the words step and stopped the post at the dry run, after the cover call. "The repo rate is unchanged at 6%" and "bonds as a guarantee" were refused as promises. A plan's "15-20%" was refused against its own fact. A speaker with "&" in the name was not found. A dated fact was replaced by the article's definition of a repo auction.
- Cause: the words step asked two of the dry run's word rules, not all of them; PROMISE read a pledge and a rate left alone as promises; only facts had their ranges put one way; SPEAKER stopped at "&"; and a replacement needed half the fact's words but none of its figures.
- Rule: the words step gives every word refusal of the dry run (`slide_build.edition_faults`), except on a locked dek. A pledge is no promise. A range is read one way in facts, plan and slides. A replacement without the fact's own figure or date must hold three fifths of it: asking for the figure every time, as the patch did, lost three true facts on saved posts.
- Check: engine/test_words_match_dry_run.py, test_range_as_written.py, test_speaker_with_ampersand.py, test_assurance.py, test_fact_own_day.py, cases R74 and R75. On every saved post no fact changes, and the only new refusals are three "For investors," openings the dry run refuses too.

## E-327 · 2026-12-25 · The replay's first scorecard came from a machine without a build's tools

- **Symptom:** GitHub's first scorecard said no post finishes offline and called many builds "stopped earlier" at the render: "OCR unavailable" on Follow visible, Date label and Follow accent. The same posts passed that step on a machine with the text reader.
- **Cause:** `failure-replay.yml` installed ffmpeg only; a build also has tesseract and poppler. A gate that can't read a slide refuses it, and the replay took that for a finding on the post.
- **Rule:** a replay runs with every tool a build has, or it gives no result; a scorecard made without them is not compared with.
- **Check:** `replay_history.tools`; `engine/test_replay_history.py` compares the two workflows' packages.

## E-328 · 2026-12-25 · A build counted as repaired at a stage it had already passed

- **Symptom:** the failure scorecard called Lupin's fifth attempt cleared at the cover clip, and a stand-in clip had cleared it. The build had ended at the sign-off.
- **Cause:** the build card keeps the first stop of a run; a repair round got past it, and `stage_of` took the card's word before the record's last one.
- **Rule:** a build's stop is the last stage its record says failed.
- **Check:** `engine/test_replay_history.py`, test_the_stop_is_where_the_build_ended.

## E-329 · 2026-12-25 · "Keep in mind" read as a promise

- **Symptom:** the replay refused "which is the figure owners keep in mind" as a line that promises more than its article.
- **Cause:** the promise check takes any "keep" for a company's assurance; there it is the reader's attention.
- **Rule:** keeping something in mind, in view, in focus, an eye on it or track of it promises nothing.
- **Check:** `claims.HEED`; `engine/test_assurance.py`, replay case R76.

## E-340 · 2026-12-25 · Finished lines that no later build would print, and code that broke its own rule
- Symptom: gold loans (midday-2026-12-17-v2) ended with one reader question whose new line the review had written. It was refused by a rule fixed since, and every new request bought a whole new look instead. Vedanta (midday-2026-12-19-v2) had "33% since listing" put right by code as "For shareholders, the stock was down 33% this year.", which the render then refused.
- Cause: `repair_round.take_up` only knew posts with a second round behind them. `claims.right_span` opened with the group, against `edition.FOR_GROUP`.
- Rule: a post with any finished round is taken up from its saved look when the review's own lines settle what blocks; what has no line gets the request's one words call. A line code writes passes the same rules as a writer's.
- Check: engine/test_repair_round.py (one round behind it), engine/test_change_period.py (who rule).

## E-341 · 2026-12-25 · One word too many on the last slide took back three good repairs
- Symptom: the free rehearsal of Lupin's seventh attempt: the review's new last line made 25 words on a slide of 24, and "Follow slide" took the lines for slides 5 and 8 back. Its headline for the cover waited for a model call.
- Rule: on the follow slide whole sentences are kept while they fit. The review's own cover headline or dek is set by code in the seat of the old one, accent on the same word.
- Check: engine/test_repair_round.py. `rehearse.py <slug> --redo` showed it before a cent was spent.

## E-342 · 2026-12-25 · A post with reader 5 and desk PASS stopped on a headline nobody sees
- Symptom: Lupin's seventh attempt. The look at slide 1 got the other slides as words, the follow slide's `heading` among them, which prints nowhere. It was read as a third telling of the Brazil affiliate. Gold loans stopped the same evening on "For gold borrowers, …" in the review's own line, and its cover kept "Overweight" after a words call that was only told the reader did not know it.
- Rule: a look gets the follow slide as printed (`line`, `cta`); what stands in its hidden heading alone is no repeat, and the review's headline for it is not set. Any group the review opens with goes inside the sentence. A term the reader did not know goes to the writer with the glossary's plain words.
- Check: engine/test_never_shown.py, engine/test_for_group.py.

## E-343 · 2026-12-25 · Clearer cover words were written, then taken back because the picture had moved 12 px
- Symptom: gold loans (midday-2026-12-17-v2) finished needs-repair on "rating to Neutral". The writer had answered "no longer expecting it to beat its peers", and the cover was rebuilt with it. The builder found the new words needed 96 px of room, not 108, and moved the picture. The bought clip no longer matched its frame, so the cover went back to the old words.
- Rule: a cover rebuilt with new words keeps its picture where the finished page has it, as long as every line still stands on calm ground there. Only then is another place tried.
- Check: engine/test_cover_build.py (`test_new_words_leave_the_picture_where_its_clip_was_filmed`).

## E-344 · 2026-12-25 · A finished post was failed for showing its leader, and open lines nobody could reopen
- Symptom: Vedanta (midday-2026-12-19-v2) passed certify and done, then the build failed on "Use a verified Seedream source": slide 2 holds a real photo of its leader, as the house rule asks. The free rehearsal ended at `done` and never ran that check. Gold loans, finished as needs-repair, could not go on either: the review had written no line for its open finding, so a new request asked nobody and stopped at certify.
- Rule: a photo saved by engine/leaders.py and recorded in `leaderFace` is a verified source. A new request on a finished post asks for its open lines in one words call, once for the same lines and the same engine. A rehearsal of a request runs the picture source check too. "Face value" is in the glossary.
- Check: engine/test_seedream.py, engine/test_repair_round.py, engine/rehearse.py (`picture sources`).
## E-334 · 2026-12-25 · A true fact lost its figure to the last brand of a list, and the company's own advertisement read as a page advert
- Symptom: V1 story 2 (evening-2026-12-21-v4, Pernod Ricard India) stopped at facts with 4 of 6 usable. "sells 32 brands, including Royal Stag, …, Jameson and Absolut, and has a production network comprising 20 sites" was dropped (no match), though the article prints it word for word; the main fact ("filed its draft IPO papers confidentially … according to a newspaper advertisement") was held with no sentence of the article to stand on.
- Cause: in the fact, the clause after the list took the list's last name (Absolut) as the owner of "20 sites", while the article gave them to Pernod, so the strict owner check refused it. And the "can't stand alone" filter refused any sentence with "advert…", meant for the page's "Advertisement" label, so both article sentences that say the filing were out.
- Rule: an example list ("including", "such as", "like", "among them" followed by bare names) owns no figure after it; the owner before the list comes back at the first clause that is not a bare name. "advert…" marks page furniture only when no lower-case word stands right before it ("a newspaper advertisement" is article text).
- Check: engine/test_example_list_owner.py (owner after a list, a changed count still refused, the advertisement sentence taken by own_words).

## E-336 · 2026-12-25 · The likeness list stopped on 16 Dec, and ten named elements became about seventy
- Symptom (Account 2 finding A2-20261225-the-likeness-check-compares-posts-with-a-list-that-stopped-g, reproduced): studio/carousels/palettes.json ended at evening-2026-12-16, so no newer post was compared with another. Adding the posts that had passed made 7–10 of 14 other posts rest on 55–67 elements each.
- Cause: (1) the rotation memory was written only by a full render that passed; a controller post passes later, at certify (`--audit`). (2) `record` linked every element anywhere in the ledger with the same defining shape, so Lupin's 10 phrases became 73 elements. (3) "band" in "a top picture band" counted as a streak, and through that alias a tanker, ingots and a fuel nozzle had merged into "speed streaks across the frame". (4) Elements that name only the slide grammar's fixed structure (headline over body, text card over a picture band, the video cover) rested, though the grammar (E-101) puts them on every slide.
- Rule: every pass writes the rotation memory (`carousel.remember`). A shared shape links only to an element a recent post used itself, and a link saved before this fix counts only where one of the post's own phrases names that shape (`window_ids`; Account 2, revision 2). A picture band or strip is a zone (`ZONE`), and a phrase merges only into an element whose defining shape it names; old merges that break this are taken out once (`unzone`, run on load). An element that names only the house structure does not rest (`pictured`); layout repeats stay with "Layout rotation" and "Composition echo", and the reviewer's own resting hits and the editor's flags still stop a post. Account 2's proposal to make the measured overlap a note only was not taken.
- Check: engine/test_likeness_list.py (7 tests). On the saved ledger with the four passed posts added: 3 of 14 posts rest, each on one element that is a real repeated look (a duotone portrait); was 8 of 14 on 55–67 elements. With the backfilled list (nine passed posts since 17 Dec): 0 of 18.
## E-335 · 2026-12-25 · Every finished flow reel read as needs-repair, and reels had no benchmark of their own
- Symptom: `token_ledger.py flow-2026-12-25` said needs-repair for a reel whose build said PASS (look A, colour, layout, loop). The ledger's overview left reels out altogether, so reel cost could only be told from each build request by hand.
- Cause: `post_cost.outcome` looked for every post's PASS in studio/carousels/<slug>/audit.txt; a flow reel writes it in studio/flowviz/<slug>/audit.txt.
- Rule: each pipeline's verdict is read from its own folder (post_cost.AUDITS). Reels have their own benchmark in the ledger (`reels`: attempts, tokens by model, dollars, price of a finished reel) and never join the carousel price, streak or 110,000 target.
- Check: engine/test_token_ledger.py (a flow reel judged by its own audit; reels never in the carousel figures).

## E-337 · 2026-12-25 · A bought cover clip invented lettering and a meadow, and no check named it
- Symptom: Pernod's cover take (evening-2026-12-21-v4) showed a meadow, a sky and lettering ("worrLiro!") the picture never had. Both loop cuts were refused on motion grounds, so the right take was refused for the wrong reason; a take whose motion passed would have been accepted.
- Cause: the motion checks measure how much moves and where; nothing compared what is in the take with what is in the picture it was bought for.
- Rule: `engine/clip_invention.py` compares the take as bought (assets/seedance/loop.mp4) with loop-plate.png, both without our words: colours the picture has nowhere, drawing where it was empty, and five-letter words read alike in the same place in two frames. The loop prints it and saves it in loop.json `invents`; it reports and stops nothing until measured on new takes. From Account 2's finding A2-20261225-a-bought-cover-clip-can-invent-lettering-and-scenery-that-no, written anew (frames picked by ffmpeg: OpenCV's seek and upscale lost the lettering).
- Check: engine/test_clip_invention.py. On the 35 saved takes: Pernod named for both, 34 clean (nearest: 5.4 % new colour against 8 %).

## E-425 · 2026-12-26 · A build parked at a usage limit waited hours past its retry time
- Symptom: GitHub fired 29 of 247 timers on 26 December; a parked build could wait 2 h 44 min or more (Account 2 finding A2-20261226-github-fired-29-of-247-timers…).
- Cause: cover-timer slept only for cover picks, and build_now.waiting() put every pending request before a parked one that was due.
- Rule: cover-timer also sleeps to the next retry_at; due parked and pending builds queue by age, scheduled posts before a chat's. Test: engine/test_parked_timer.py.

## E-424 · 2026-12-26 · The thin-page check never read a Mint page, so two thin stories spent an attempt
- Symptom: evening-2026-12-24-v5 (27 words) and midday-2026-12-26-v4 (65 words) stopped at facts although E-421 should have set them aside.
- Cause: build_now.prepare runs before the workflow installs the browser; article.read failed and the check passed the story.
- Rule: build_now.browser_ready installs the browser before judging an unread test story. Test: engine/test_thin_story.py.

## E-423 · 2026-12-26 · Two false refusals bought a second Opus cover request
- Symptom: Bosch "rebounds to ₹3,000, still down over 6%" refused as an unconfirmed "₹3,000,"; Scripbox "privately files to go public" refused as telling no event. About 9,000 tokens each (Account 2 finding A2-20261226-two-false-refusals…).
- Cause: cover_build.FIG and poster.NUM let a figure end in a comma; creative_director.CHANGE had no filing, agreeing, appointing or reversing.
- Rule: a figure ends in a digit in both files (kept equal by test); EVENT_VERB holds verb forms only. Test: engine/test_cover_false_refusals.py.
- Follow-up (26 Dec, Account 2 finding A2-20261226-main-s-test-for-a-file…): PR 757 of the same hour had put the bare noun "file" into CHANGE, so "keeps a file on every loan" told an event and the test failed on main. Taken out; the verb forms stay in EVENT_VERB. A story verb goes in EVENT_VERB when its noun is ordinary.

## E-421 · 2026-12-26 · A test story whose page was too thin spent an attempt to stop at facts
- Symptom: midday-2026-12-25-v6 (queue Q3, consumer goods in 2027) ran and stopped at facts: its Mint page gave 65 words and no figure. One attempt and five minutes of the build slot spent on a story nobody could build.
- Cause: a queued story's page was first read inside the build, so a thin page was found only after the attempt had begun.
- Rule: build_now.prepare reads the page of a fresh controller test that was never read (free, no model) and sets it aside as "thin" when it gives fewer words than article.MIN_WORDS or no money or percentage figure; the next waiting request runs. A thin record is neither failed nor dead, so it is no attempt and no replay case; the same story sent again is not held behind it. Live posts, resumes and pages that can't be fetched run as before.
- Check: engine/test_thin_story.py.

## E-422 · 2026-12-26 · A new story of the same day took a finished carousel out of RM Inbox
- Symptom: Lupin (midday-2026-12-20-v2) and Scripbox (midday-2026-12-24-v3) left the Studio list when another story of their date rendered (Account 2 finding A2-20261226-a-new-story-of-the-same-day…).
- Cause: previews.prune_index kept one carousel per slug without its -vN, but -v2, -v3 of one day are different stories.
- Rule: each carousel slug keeps its own card; only a re-render of the same slug, or a redo naming it under "replaces", takes it out. Test: engine/test_prune_stories.py.

## E-420 · 2026-12-26 · Picture orders with people named no country, and the review refused a queue that didn't look Indian
- Symptom (Account 2 finding A2-20261225-orders-for-pictures-of-people-do-not-say-that-the-scene-is-i, reproduced): midday-2026-12-20-v3 slide 6 was refused because its queue didn't look Indian. In December's saved posts, 21 of 39 picture orders with people named no place and no other country.
- Cause: the words call writes the order from the slide's fact; nothing set the place when the fact itself was Indian.
- Rule: `slide_build.in_india` adds "Set in India, with Indian people and everyday Indian surroundings." to an order with people that names no place, unless the order or the slide's words name another country (US/UK in capitals only). Added when the words are written, beside clean_art, never at the purchase, so no bought picture is paid for twice. Whether the image model follows it is not yet measured.
- Check: engine/test_slide_build.py.

## E-339 · 2026-12-25 · On a centred slide the list words stood far from their dots and numbers
- Symptom (Account 2 finding A2-20261225-on-a-centred-slide-the-bullet-dots-stand-far-from-their-word, reproduced on the saved slide): evening-2026-12-21-v5 slide 4 ("poster" composition) showed the dots at the left edge and each line centred, 228-276 px from its dot; a numbered list stood 418-425 px from its numbers. The paid review passed it.
- Cause: `.cz-text.center` centres everything inside; dots and numbers are placed from the left, and only the dek and paragraph had their own rule.
- Rule: on a centred slide a bullet or numbered list is set from the left; heading and dek stay centred (compose.py CSS).
- Check: engine/test_centred_lists.py measures the gap in Chromium (bullets < 60 px, numbers < 120 px; before the fix 228-425 px).

## E-338 · 2026-12-25 · Bought slide pictures held invented words and share prices
- Symptom (Account 2 finding A2-20261225-bought-slide-pictures-can-hold-invented-words-and-prices, reproduced): premarket-2026-12-18-v2 slide 4's picture showed "NIFTY 50" and share prices in a post that said 25,660.25; premarket-2026-12-24 slides 2 and 7 "BUILD A STRONGER TOMORROW" and "FEDERAL BANAL BANK"; premarket-2026-12-22 slide 3 a headline. The paid review caught some, not all.
- Cause: the picture order asks for no text; nothing read the picture that came back.
- Rule: `slide_build.lettering` reads each bought slide picture (not one whose order asks for text) with `clip_invention.picture_text`: two readings, a word of six letters or more, or a price-like figure. Printed and kept in the post's picture-text.json; report only until measured on new pictures, then the planned step is one replacement before render.
- Check: engine/test_clip_invention.py. On 419 saved pictures: 10 flagged, 9 hold real lettering (all 8 Account 2 named, plus midday-2026-12-18 slide 3), 1 false alarm on texture.

## E-345 · 2026-12-25 · The earring rose over a word of the finished cover
- Symptom: gold loans (midday-2026-12-17-v2) passed every check, reader 5, and its video showed the earring behind "to" for a moment. The poster kept `motion.cut` 1, chosen after the review refused cut 0 under the old words. Under the new words cut 0 clears every word and passes all motion checks; it was never tried.
- Rule: a cover rebuilt with new words measures the cuts of its clip from the first again.
- Check: engine/test_repair_round.py (`test_new_cover_words_get_the_first_cut_of_the_clip_again`).

## E-346 · 2026-12-25 · Two lines "rewritten" that never changed, and two looks paid on them
- Symptom: Vedanta (midday-2026-12-19-v2) finished needs-repair although the review had written both open lines. The table entry "Stock joining FTSE indices" was dropped, because a repair could change a row's name only. The explanation of face value made slide 5 one word too long, and code cut exactly that sentence off again. Both counted as fixed; two looks (about 20,700 tokens) judged the same words.
- Rule: a repair that leaves the printed words as they were is refused and goes to the writer with the reason. A table entry without a figure may be reworded; one with a figure stays the fact's.
- Check: engine/test_repair_round.py (`test_words_cut_back_to_the_old_ones_are_no_repair`, `test_a_table_entry_in_words_can_be_said_more_clearly_and_a_figure_stays_the_facts`).

## E-347 · 2026-12-25 · Seven definitions of one word, eleven looks
- Symptom: Vedanta's slide 5 (midday-2026-12-19-v2) defined "small investor" by authorised share capital, then share capital, then face value. Every definition used a term the reader did not know, and every look asked for the next one.
- Rule: when three versions of a body line have failed the reader, the writer is asked for another point of the slide's facts in everyday words, without the term, its definition or its figure. The review's next explanation of it is not printed.
- Check: engine/test_repair_round.py (`test_a_line_that_failed_three_times_is_replaced_and_not_explained_again`).
## E-360 · 2026-12-25 · A stand-in clip's fault counted as an earlier stop

- **Symptom:** the scorecard filed a build that had ended at the review as "now stopped earlier, free", because the replay's stand-in cover clip moved under the words.
- **Cause:** a replay has no paid clip; only a build that had itself stopped at the clip was treated so.
- **Rule:** a replay that stops at the clip says nothing about the post: no fair replay.
- **Check:** `engine/test_replay_history.py`.

## E-348 · 2026-12-25 · "Yields" called unexplained right after the slide explained a bond yield
- Symptom: postmarket-2026-12-16-v2 stopped at the slide words. Its locked dek said "A bond yield is the return on a government bond … Yields rise when prices fall." The check treats "bond yield" and "yields" as two terms, so the second one failed, and no rewrite may touch a locked dek.
- Rule: a sentence of the same slide that says what the longer term is also explains its short form. A figure or a record ("is the highest since May") explains nothing.
- Check: engine/test_edition_plan.py (`test_yields_are_explained_by_the_sentence_that_explains_a_bond_yield`).

## E-349 · 2026-12-25 · A sentence with a hole where its figure was
- Symptom: midday-2026-12-19-v2, slide 5. Asked for another point and told to print no figure again, the writer answered "Nearly small investors together held of Vedanta Aluminium Metal." Every check passed it and a paid look failed it. The slide has only one fact, so there was no other point to give. The review then proposed the eighth definition.
- Rule: a rewrite with a hole where the fact has a figure is refused by code (`repair.figure_cut_out`). A slide with one fact is asked what its headline means for the reader. A definition the review proposes counts among the versions that failed.
- Check: engine/test_repair_round.py (`test_a_sentence_with_a_hole_where_its_figure_was_is_refused`, `test_the_eighth_definition_proposed_by_the_review_is_not_asked_for_either`). Over 3,170 printed lines of saved posts it names only the broken one.

## E-370 · 2026-12-25 · The main fact dropped over a bracketed abbreviation
- Symptom: evening-2026-12-21-v5 stopped at the facts. "The RBI has injected nearly 5 trillion rupees through … 28-day variable-rate repo operations" stands in the article almost word for word, but the article adds "(VRR)". The check read VRR as a company that owns the figure. It also never read "5 trillion" as a figure at all.
- Rule: an abbreviation of the common words before it is nobody's name. A whole number of trillions is a figure.
- Check: engine/test_fig_meaning.py (last two tests).

## E-371 · 2026-12-25 · A post built now judged by old rules
- Symptom: postmarket-2026-12-16-v2, planned on 25 December, was read by the rules of 16 December. The final check skipped its headlines and deks, so it called "bond yield" unexplained after all pictures were bought. No fresh reader would have been asked for either.
- Rule: a post the coordinator plans is judged by today's writing rules, whatever session it is about (`grammar.rules_date`).
- Check: engine/test_edition_plan.py (`test_a_post_planned_now_is_judged_by_the_rules_of_now`).

## E-372 · 2026-12-25 · The follow line printed twice on slide 3, its story missing
- Symptom: postmarket-2026-12-16-v2, slide 3. The writer gave the follow line as the slide's body, and code printed it again below.
- Rule: a follow line in the body is taken out by code, the empty body goes back to the writer, and the request says who prints the line.
- Check: engine/test_slide_build.py (`test_the_follow_line_is_never_the_body_of_slide_3`).

## E-373 · 2026-12-25 · The review's clear wording refused by our own word checks
- Symptom: postmarket-2026-12-16-v2, slide 4. "A bond is a loan; its yield is the return. Yields rise when prices fall." was refused because the label says "Bond yields rise" and the check wanted the whole term in the explaining sentence. On slide 3 "The new target for overnight US lending rates is 4% to 4.25%" was refused with "% of what?".
- Rule: "its yield is the return" explains a bond yield. The level of a lending, policy or deposit rate needs no "of what".
- Check: engine/test_edition_plan.py (last two tests).

## E-374 · 2026-12-25 · A deep dive stopped one fact short of five, twice
- Symptom: evening-2026-12-21-v5. The first draft had five good facts and lost one to E-370. The second draft had only four, although the article prints more.
- Rule: a deep dive short of its facts takes back the good facts of its earlier draft, then the article's own sentences, each through every check. No call is paid for.
- Check: engine/test_trial_facts.py (`test_a_deep_dive_one_fact_short_is_topped_up_without_a_call`).

## E-377 · 2026-12-25 · A flow band's label left out what code had added to it
**Symptom.** A free rehearsal of Vodafone Idea printed "Depreciation & interest ₹10,956 crore"; the filing says ₹10,856 crore. The bottom line set
a loss in crore against a loss per ₹100.
**Cause.** A line under ₹1 of ₹100 (tax ₹14 crore, one-offs ₹86 crore) is too thin to draw and joins its neighbour. Only notes.md said so.
**Rule.** A band that took in another line says so in its own name, everywhere it is printed; a comparison keeps one unit.
**Check.** `test_a_band_that_took_in_a_thin_line_says_so_wherever_it_is_named`, `test_a_loss_is_compared_in_one_unit` (engine/test_flow_build.py).

## E-375 · 2026-12-25 · "Told twice" took the only figure off the headline
- Symptom: midday-2026-12-19-v2, slide 5. The body repeated the headline without its 11.3%. The writer was told to remove 11.3% and took it off the headline, and the next look asked how large the stake is.
- Rule: a figure only the headline prints stays there, and the body says something else.
- Check: engine/test_repair_round.py (`test_a_figure_only_the_headline_prints_stays_there`).

## E-376 · 2026-12-25 · The free rehearsal bought a whole review the real build does not
- Symptom: `rehearse.py postmarket-2026-12-16-v2 --redo` asked for a full review and stopped there. The last look had seen the slides before the repair round, and only today's slides were signed again for this machine, so the saved look matched nothing.
- Rule: every set of slides a record names is signed again.
- Check: engine/test_rehearse_redo.py. The same rehearsal now repairs slides 3 and 4 with the saved wording, asks for one short look and ends at done.

## E-377 · 2026-12-25 · Every slide had to print "Indian retail investors" in full
- Symptom: free case midday-2026-12-20-v3. Slides about investors were refused because the group's every word had to stand on each slide.
- Rule: words that describe all our readers (Indian, retail, small) may be left out; the noun names the group. "Foreign investors" does not.
- Check: engine/test_assurance.py.

## E-378 · 2026-12-25 · A repeated figure was cut out of a sentence that needed it
- Symptom: "The accounts registered with NSE crossed as of December 17."
- Rule: crossed, reached, hit, topped, exceeded or surpassed followed by a date or place has lost its figure; the line goes back to be reworded.
- Check: engine/test_assurance.py.

## E-379 · 2026-12-25 · A cause without its direction cost a second look
- Symptom: postmarket-2026-12-16-v2, attempt 4: the repair wrote "Oil prices and US yields made bonds less attractive" and the reader could not tell which way they moved.
- Rule: a price, yield or rate named as a cause says whether it rose or fell, before a slide or a repair is accepted.
- Check: engine/test_assurance.py; no other line in the saved posts is caught.

## E-380 · 2026-12-25 · A date label two pixels too wide would have stopped a paid cover call
- Symptom: free case midday-2026-12-20-v3: "20 December" sets 184 px wide, our estimate gave the label 182. Smaller type made the estimate smaller too, so no size could fit.
- Rule: a cover line with no width of its own gets the width the browser measures, when the cover has room for it.
- Check: engine/test_cover_build.py.

## E-381 · 2026-12-25 · A cover was refused for writing "3 trillion rupees" as ₹3 trillion
- Symptom: evening-2026-12-21-v5 stopped at the free check after the cover call.
- Rule: a sum with the sign and the same sum in words are one figure; another currency is not.
- Check: engine/test_assurance.py.

## E-382 · 2026-12-25 · "Certificates worth rupees mature"
- Symptom: the same post: a sum the heading had printed was cut from the body and its currency stayed.
- Rule: a sum leaves with its currency; else the line goes back to be reworded.
- Check: engine/test_assurance.py.

## E-383 · 2026-12-25 · A coming date got a year that is already gone
- Symptom: the article says "between December 21 and March 31"; the facts call wrote "March 31, 2026".
- Rule: a coming day keeps no year the article does not print when that year puts it more than 60 days before the article.
- Check: engine/test_assurance.py.

## E-384 · 2026-12-25 · Five facts for six slides told one fact twice
- Symptom: the same post: slides 2 and 6 both told the cash shortfall and its three causes.
- Rule: a deep dive with only the least number of facts gets one more from its article by code, without a call. The least stays five.
- Check: engine/test_trial_facts.py.

## E-385 · 2026-12-25 · A sentence that failed three times was worded a fourth time
- Symptom: postmarket-2026-12-16-v2 slide 4: the reason for the bond move failed in three wordings, each after a paid look, beside a sentence that told the fact.
- Rule: at the third failure code removes that sentence when at least eight words and a figure remain; else the writer replaces it as before (E-347).
- Check: engine/test_repair_round.py.

## E-366 · 2026-12-25 · A true announcement day moved to a trading day
- Symptom: `fact_pack.session_day` (E-324) turned "said on Saturday that its quarterly profit rose 9% to ₹310 crore" into "said on Friday", and "gained approval on Sunday" into "on Friday", without a word. A close "last Friday" became Thursday's. No printed post had it. Found by Account 2.
- Cause: any "rose" or "gained" beside a ₹ sign counted as a price, and any day in that clause as its session. The scan that had cleared the change skipped 342 of 481 saved files, because their date stands in another form.
- Rule: a day is put on the trading calendar only when a listed share, an index or the rupee is what moved and the day belongs to that verb. The day of an announcement, an approval, a foreign weekend market or a special session stays. When the article says "last Friday", it is that Friday.
- Check: engine/test_session_day.py (`test_the_day_of_the_news_is_never_moved`, `test_a_price_of_a_closed_day_is_still_put_right`, `test_last_friday_is_that_friday`). Over 22,021 sentences of 553 saved files the old rule touched 7, this one none.
## E-386 · 2026-12-25 · A true fact was dropped because its verb stood one clause earlier
- Symptom: free case evening-2026-12-19-v2: "declined around 6% over the past week and 22% over the past month" did not back "declined 22% over the past month".
- Rule: a second figure joined to the first without a verb of its own takes the first one's direction.
- Check: engine/test_assurance.py.

## E-511 · 2026-12-26 · A development build started just before a scheduled post still delays it
**Symptom.** Live posts go first in the queue (E-510), but a build that is already running keeps the only runner: up to 21 minutes on 24-26 December.
**Cause.** Nothing looked at the clock before starting a development build.
**Rule.** A chat's build is not started in the 20 minutes before a scheduled post, nor until it is queued, at most 10 minutes after its time.
**Check.** `test_no_development_build_starts_just_before_a_scheduled_post` (engine/test_failure_paths.py).

## E-510 · 2026-12-26 · The live 11:00 reel waited behind six test posts
**Symptom.** At 11:15 the day's flow reel was still pending: one test carousel was running and six were ahead of it, about two hours of builds.
**Cause.** The queue ran strictly oldest first and did not tell a live post from a development build.
**Rule.** Requests from the scheduler and the app run before those a chat queued; oldest first within each.
**Check.** `test_the_days_post_goes_before_development_builds` (engine/test_failure_paths.py).

## E-430 · 2026-12-26 · Two of the largest costs shared one band called "etc."
**Symptom.** Vodafone Idea's reel drew one ₹92 band, "Depreciation, interest, etc.", and hid that interest alone takes ₹45 of every ₹100. Found by Account 2.
**Cause.** The two lines were added before the size of each was looked at. Also, last year's loss was per ₹100 of sales and other income while this year's was per ₹100 of sales.
**Rule.** Depreciation and interest are two bands unless one is under ₹1 of ₹100; a year-ago figure is per ₹100 of the same thing as this quarter's.
**Check.** `test_a_band_that_took_in_a_thin_line_says_so_wherever_it_is_named`, `test_last_years_loss_is_per_100_of_the_same_thing` (engine/test_flow_build.py).

## E-431 · 2026-12-26 · A stray space in a filing's text layer refused a true company
**Symptom.** Nykaa's own September 2026 filing was refused: "revenue matches but not total_expenses".
**Cause.** Its text layer prints "TOT AL EXPENSES", and "61 .63" for 61.63, which also shifts every later column.
**Rule.** The reader mends a split "total" and a figure split before its decimals; the figure must still equal Screener's, so nothing is loosened.
**Also.** Eternal's scanned page reads "1.146" for 1,146 and hid the staff cost: three digits after a point are thousands, since results print two decimals.
**Check.** `test_a_poor_text_layer_still_reads`, `test_a_misread_thousands_comma_is_read_as_one` (engine/test_flow_build.py). Captions: `test_every_caption_sentence_states_a_figure`.

## E-387 · 2026-12-25 · Removing a repeated figure deleted one the sentence needed
- Symptom: evening-2026-12-21-v5: "Certificates of deposit worth rupees mature". Account 2's finding 1; Archit held the story until it was fixed.
- Cause: code cut any figure the heading prints and a list of known broken endings tried to catch the damage.
- Rule: turned round. A repeated figure leaves a sentence only from a place where the sentence is whole without it ("fell 4% on Tuesday", "the ₹341 crore order", one of two ways to say a move). Anywhere else the line stays and the writer words it again.
- "Lakh crore" is one unit, taken from Account 2's patch; their verb list was not taken, the rule above does not need one.
- Check: engine/test_assurance.py, with their saved lines; seven saved answers replayed, one now goes to the writer ("would ease to 17%"), six as before.

## E-388 · 2026-12-25 · A true approval could be reworded into "saw"
- Symptom: Account 2's finding 3 on PR 650: "Regulators approved the purchase" became "Regulators saw the purchase" where the article says the Competition Commission cleared it. The other way round, "subject to approval by the regulator" backed a finished approval.
- Rule: an approval in the article's other words, or by the body it names, stands. One that is only awaited is none. Code never rewords an approval, a vote or a refusal: unbacked, the whole sentence goes.
- Check: engine/test_assurance.py.
## E-361 · 2026-12-25 · The top of a price band was no figure of its fact
- Symptom: Pernod's first plan was sent back for a second paid Sol call over "₹425"; its fact prints "₹404-425 per share".
- Cause: a range was read only with a unit after it, so the second price had no ₹.
- Check: engine/test_plan_second_call.py (`test_the_upper_end_of_a_price_band_is_a_figure_of_its_fact`, `test_only_a_range_of_prices_is_read_as_one`).

## E-362 · 2026-12-25 · The post's own week refused as a figure
- Symptom: "in the week starting 21 December" on a closing slide bought a second plan call on Lupin and Pernod. The slide has to say when, and its fact says "this week".
- Rule: code vouches for the Monday of the post's week, the post's day and the next Monday, only in "the week of/starting …". Any other date stays its fact's.
- Check: engine/test_plan_second_call.py (`test_the_posts_own_week_may_be_named`).

## E-363 · 2026-12-25 · Sol asked again for a word code knows
- Symptom: "no NSE symbol is known for this subject, so lens is sector or macro" was a planner's fault to put right.
- Rule: a subject with no share is filed as its sector by code, and the request no longer offers "stock".
- Check: engine/test_plan_second_call.py (`test_a_company_with_no_share_is_told_as_its_sector`).

## E-364 · 2026-12-25 · A forgotten block name bought a plan call
- Symptom: Lupin's plan left out `block` on two slides whose body the slide words call writes anyway.
- Rule: code names it from what the slide holds, else a paragraph. A wrong name is still refused.
- Check: engine/test_plan_second_call.py (`test_a_slide_without_its_block_gets_one`).

## E-365 · 2026-12-25 · The failure replay slept through the evening's fixes
- Symptom: the last scorecard was from 21:09 IST, though the engine changed several times after it.
- Cause: GitHub starts no workflow for a merge made by a bot.
- Rule: every three hours the workflow looks whether the engine or the list moved since the scorecard, and replays only then. The case list reads this log by itself from E-330 on, and an entry that names no test fails the suite.
- Check: engine/test_replay_history.py (`test_the_timer_replays_only_when_the_scorecard_is_behind`), engine/test_audit_cases.py (`test_every_logged_failure_names_a_test_that_is_there`).

## E-367 · 2026-12-26 · A second plan call for words another call writes anyway
- Symptom: with its other faults settled, a first plan still went back to Sol for a wrong figure or too many words in one slide's body, or for a trade word nobody explained (7,251 tokens on the post-market story of 16 December).
- Cause: the slide words call writes that body and may write that line, but the plan was refused before it ran; the trade word was looked for only after the plan was merged. Found by Account 2.
- Rule: a body whose faults are its own is left to the slide words call, and so is the line with the unexplained word. A wrong story, headline, picture plan or cover still goes back.
- Again (Account 2): the merged plan was read with that allowance only after a first answer, so wording left after a second or reused one would have bought another plan. It now holds after every answer.
- Check: engine/test_plan_second_call.py (`test_a_fault_in_the_body_alone_goes_to_the_slide_words_call`, `test_a_trade_word_to_explain_opens_that_dek_and_only_that_dek`, `test_wording_left_after_a_second_or_a_reused_answer_passes_the_merged_plan_too`).

## E-389 · 2026-12-25 · A figure that is its sentence's subject was still cut
- Symptom: Account 2 on 493 saved slides after E-387: under "Tax take is 27%", "The 27% counts all of the tax" became "The counts all of the tax".
- Rule: behind "the", "this" or "its" a repeated figure goes only when a thing it sizes follows ("the 8% rise", "the ₹341 crore order"). Before a verb it is the subject and stays.
- Check: engine/test_assurance.py, test_a_figure_that_is_the_subject_stays.

## E-390 · 2026-12-25 · "Government bonds (loans to a government or company)"
- Symptom: the bracket code adds contradicted the words before it, on postmarket-2026-12-16-v2 slide 4.
- Rule: a bond named by its borrower is explained by that borrower only.
- Check: engine/test_assurance.py, test_a_bond_is_explained_by_its_own_borrower.

## E-391 · 2026-12-25 · "A crore people in eight months" and "1 crore people in 8 months" were both refused
- Symptom: midday-2026-12-20-v3 stopped at the plan: the first answer spelled a size, its correction wrote a length of time in digits that the fact spells.
- Rule: code sets the count as the fact has it: sizes in digits, lengths of time in the fact's own word. No planner call is bought for a spelling.
- Check: engine/test_assurance.py, test_a_count_in_words_and_in_digits_is_one_count.

## E-392 · 2026-12-25 · A price beside its own move stopped the slide words
- Symptom: since E-387 two saved answers of postmarket-2026-12-21-v2 failed the free replay: "ended up 15.6% at ₹279" kept the ₹279 its heading prints, and the repeat check refused it.
- Rule: a price that follows its own move ("up 15.6% at ₹279") may go when the heading prints it. A price a sale or payment is made at stays.
- Check: engine/test_assurance.py, test_a_price_beside_its_move_may_go; engine/carousel_replay.py --only sessions.

## E-393 · 2026-12-25 · The review's finished words were thrown away for being two lines
- Symptom: Account 2's finding on midday-2026-12-19-v2: two sentences for a slide of one paragraph were refused, a paid rewrite broke the slide and another look was bought.
- Rule: the review's two sentences are joined into the one paragraph and pass every check. The writer's own answers keep the strict count.
- Check: engine/test_repair_round.py, test_the_reviews_two_sentences_are_one_paragraph.

## E-394 · 2026-12-26 · The desk asked for a cause, and the rule against an eighth definition threw its words away
- Symptom: postmarket-2026-12-16-v2, slide 4: the desk refused the slide without the reason bonds fell and wrote the finished body. Three earlier lines on bonds had failed, so code dropped that body and the post could never pass.
- Rule: a refusal's finished body that tells the slide's own move with its figure, without the words the reader stopped at, is printed. A definition is still not.
- Check: engine/test_repair_round.py, test_the_desks_own_telling_of_the_move_is_no_next_definition.

## E-395 · 2026-12-26 · "₹6.7 trillion" and "6.7 trillion rupees" were two figures to the plan check
- Symptom: evening-2026-12-21-v5 bought a second plan answer over three such sums, then stopped on one dek of 18 words the slide words call may shorten.
- Rule: the plan check reads both sides through one spelling of rupees. Wording left after the last planner call goes to the slide words call, as it does after the first.
- Check: engine/test_plan_first_answer.py, test_one_sum_in_rupees_two_ways_of_writing_it.

## E-396 · 2026-12-26 · A refused plan was bought again after its check was corrected
- Symptom: after each fix to a check the next attempt paid for the same plan again, 10,000 to 20,000 tokens.
- Rule: the last run's refused plan answers are judged by today's checks before any call; when they pass they are used. New facts, or a request for a new plan, still buy one.
- Check: engine/test_plan_first_answer.py, test_a_refused_plan_that_passes_todays_checks_is_not_bought_again.

## E-397 · 2026-12-26 · A strip of ground held a wing still
- Symptom: Account 2's finding: the wing cover of evening-2026-12-21-v3 had free movement before PR 652 and none after it, so the next such cover would buy a clip.
- Rule: a strip that reaches both sides of the picture is ground and holds nothing; a subject that runs out on one side is held there.
- Check: test_soft_motion.py, test_a_strip_of_ground_at_the_side_holds_nothing and test_the_saved_wing_cover_moves_without_a_bought_clip.

## E-398 · 2026-12-26 · Saved slides never got the free word repairs
- Symptom: Account 2's finding on 69 saved failed builds: slides a newer rule refuses stopped the copy or picture stage, or were paid for again, for words code mends in a new answer.
- Rule: one function, slide_build.put_right, runs the same repairs on refused saved slides at the copy check, the retry and the picture stage. A slide that passes is never touched, and a repair that opens a new finding is taken back.
- Check: engine/test_saved_words.py.

## E-399 · 2026-12-26 · Two finished posts stopped on their own bookkeeping
- Symptom: banks' cash (evening-2026-12-21-v5) had five slides printed in the review's own words, free, and lost them all: the notes still named the rehook one of them had carried ("Script rulebook"). 14 crore investors (midday-2026-12-20-v3) stopped on a "Swipe →" no ink could make readable over a crowd, and the free rehearsal then refused it because the stand-in reviewer named nothing a measured pair shares.
- Rule: every render of a repair round first points the notes' HOOK and REHOOK lines at the words now printed. A cover whose foot reads below 3:1 in every approved ink goes without the cue; a box there stays refused (E-092). The stand-in reviewer names a shared, not resting element for each measured pair, as the real one is asked to. The export's rulebook check reads every line a grammar slide prints, rows and bullets too, as the preflight does. A review's line that answers the reader but takes a word's meaning off the slide (postmarket-2026-12-16-v2, "its yield is the return") gets that clause back by code.
A figure told twice inside one slide but printed once stays there once (evening-2026-12-19-v2).
- Check: engine/test_structure_after_repair.py.

## E-368 · 2026-12-26 · A right figure with one wrong word beside it passed
- Symptom: of 911 true facts and 603 true slide lines changed in one detail ("net profit" for "revenue", October for November, "lakh" for "crore"), 219 and 262 passed. No published post is known to carry one. Found by Account 2.
- Cause: figures were matched by number, unit, sign and owner. The words that say what a figure measures, when, and how sure it is were compared with nothing.
- Rule: a word is refused when the source says its opposite and never the word itself; with both words or neither the check says nothing. A plan told as settled, a wrong month, count, weekday or unit is refused the same way. After: 132 and 144 pass. The first version also refused five true lines from saved drafts ("whether the board approves", "up 552% from its IPO price", "before Thursday's open", "bets on higher US rates", "the top lender" of a share that is down); those forms are free now.
- Also: "will still get every medicine" is a promise again, "will still need approval" is not.
- Check: engine/test_meaning_words.py, engine/test_still_promises.py.

## E-369 · 2026-12-26 · The weekday was corrected and its date was not
- Symptom: "on Friday, December 25" became "on Thursday, December 25" when a price stood on a closed day. No post printed it. Found by Account 2.
- Cause: only the day-first form was read as one day. Our articles write the month first 51 times.
- Rule: weekday and date move together, in the order the fact uses.
- Also: the failure replay gave its stand-in review made-up picture names and read the same saved review twice, so finished builds counted as unfinished. It now uses the names the real review saved, and a stand-in's pass is never a cleared review.
- Check: engine/test_month_first_day.py, engine/test_replay_history.py (`test_the_second_look_is_not_the_first_one_handed_back`).

## E-410 · 2026-12-26 · A figure's owner was whichever capitalised word stood near
- Symptom: of 911 true facts given a wrong owner, 189 passed; true facts were dropped because "Profit after tax" or "Further, the board" read as a name.
- Cause: the search for the owner looked for the currency sign instead of the number, a capital letter was a name, and one shared word was enough. Found by Account 2.
- Rule: the names of one article are read once, from where its sentences are already running. "The company" and "the exchange" go back to the one just named or the one the article is about, also when that is NSE itself. After: 87 of 911 pass, no fact of 234 saved ones is newly refused, five true ones come back.
- Also: letters an article gives to common words ("non-banking financial companies (NBFCs)") name nobody in the fact either.
- Check: engine/test_figure_owner.py, engine/test_fig_meaning.py (`test_letters_the_article_gives_to_common_words_own_no_figure_in_the_fact_either`).

## E-411 · 2026-12-26 · The draft was read with fewer rules than the finished post
- Symptom: a line passed the slide words call and was refused at the render, after its picture was bought. The free run of the banks' cash story reached the render with 26 words on slide 4 (≤ 25).
- Cause: two readers, two lists of rules. Found by Account 2.
- Rule: the slide words call reads the saved-post check. A fault wholly in the plan's locked heading or dek stays the plan's. Of 17 replay faults the draft check now catches 15 instead of 9.
- Check: engine/test_one_word_check.py.

## E-412 · 2026-12-26 · A post without pictures could not be rehearsed
- Symptom: `rehearse.py <slug> --redo <stage>` ended with "no exports in out/" on every post stopped before its first render.
- Cause: the rehearsal carried over the look of pictures that were not there, and nobody answered the writers. Found by Account 2.
- Rule: no pictures, nothing to carry over; the writers answer with the post's own last saved replies, and a kind that was never saved is named as the rehearsal's limit.
- Check: engine/test_rehearse_redo.py.

## E-413 · 2026-12-26 · The new wrong-word check refused two true lines
- Symptom: "a ₹965 crore ceiling" was refused because the fact prints "₹965-crore", and "lower" because the fact speaks of growth. The failure replay marked one old build worse for the second; no paid build had stopped on either.
- Cause: a hyphen hid the unit, and "growth" counted as a rise.
- Rule: a unit may follow a hyphen; growth has no direction of its own.
- Check: engine/test_meaning_words.py (`test_a_sum_with_a_hyphen_keeps_its_unit`, `test_growth_may_itself_be_lower`).
## E-400 · 2026-12-26 · A length correction cut the explanations, and code emptied a table
- Symptom: the writer's first answer for evening-2026-12-21-v5 was clear and 20 words too long; told the limit alone, it came back with 18 words of 46, without "variable-rate repo (VRR)", "two weeks" and "certificates of deposit". Code then took the table's only amount. The first paid review (27,211 tokens) asked for all of it. Both found by Account 2.
- Rule: a correction for length names what must stay (spelled-out abbreviations, lengths of time, the line that says what a trade word is) and a lower bound; it never asks for what the heading prints or another slide tells, nor to "leave out explanations in brackets" beside it. A table never loses its last amount to code, a plan's table of words alone becomes a sentence, and a length of time is told on one slide.
- Check: engine/test_must_stay.py, engine/test_tables_and_spans.py.

## E-401 · 2026-12-26 · Unpublished test posts pushed the artwork share below 60%
- Symptom: once palettes.json held the test posts (E-336), "Artwork 60/40" read 20% where the feed stood at 80%, and a free rehearsal of evening-2026-12-19-v2 was refused for a cover bought hours earlier.
- Rule: the 60/40 share counts posts of the feed; posts whose build requests are marked as tests are left out. A live post without the editor's artwork counts as before.
- Check: engine/test_artwork_share.py.

## E-414 · 2026-12-26 · The reader was told to have moved where the share or the index did
- Symptom: "Shareholders' shares fell 0.51%", "Indian retail investors finish below the open across three indices" (evening-2026-12-19-v2, postmarket-2026-12-16-v2; the paid reader stopped on both; found by Account 2).
- Cause: every slide must name whom it concerns, and the easy way is to make them the subject of the company's or the index's own move.
- Rule: name the company or index that moved; the group stands with what changes for it. A headline goes to the slide words call, never to a second plan call.
- Check: engine/test_whose_move.py (`test_the_company_s_or_index_s_move_is_not_the_reader_s`).

## E-415 · 2026-12-26 · The next live post would have been compared only with unpublished tests
- Symptom: since the likeness list holds the unpublished test posts (E-336), the last five posts for premarket-2026-12-28 were all tests. Every post made for the feed had dropped out, so repeating their looks would have passed, while a likeness to an unpublished test would have been refused.
- Cause: every rotation window (likeness, palette, headline font, cover layout) read the whole list. E-401 had put this right for the artwork share alone.
- Rule: `carousel.before` is the one place that says which posts come before a post. A live post is held against the feed, meaning every post not marked as a test (`unpublished_tests`, the definition of E-401), also one held back after it was built for its live date, such as premarket-2026-12-24; a test is held against every post, as before.
- Check: engine/test_live_window.py.

## E-416 · 2026-12-26 · A post its reader gave 5 of 5 was stopped for a line that had not changed
- Symptom: evening-2026-12-19-v2, slide 6. The reader asked how the day's fall related to the paused buyback; the repair answered it in the body. The next look read the slide without a question, and the desk still asked to replace the dek because it "still reads exactly as the last review flagged it".
- Cause: the desk was given the reader's old question with the quoted line, and not told that the answer stood beside it. The reply of the look before was thrown away, so nobody could tell what it had asked for.
- Rule: the desk is told when a quoted line stands on purpose. A fix whose only ground is that a line the reader once asked about is unchanged does not count when the reader of the same look follows the slide. What the desk itself asked for, a figure without its fact and any other ground still count. A replaced look keeps its reply (`earlier_reply`).
- Check: engine/test_answered_beside.py.

## E-417 · 2026-12-26 · A plan told by one person was printed as something that will happen
- Symptom: slide 7 of evening-2026-12-21-v5 said "The RBI will favour these VRR loans"; its fact says the RBI "plans to prioritise" them, by one unnamed person. No check and no paid look named it (Account 2).
- Cause: "will" for "plans to" was refused only where the slide kept its source's own verb.
- Rule: the actor is compared too: a named actor whose source says plans, may, could or expects to, and never says will, is not told as certain, whatever the verb.
- Check: engine/test_plan_told_as_sure.py.

## E-418 · 2026-12-26 · "IPO" was read as a company's name cut short
- Symptom: the plan of evening-2026-12-24-v2 (PhonePe before its IPO) was refused twice for "'IPO' alone, write 'IPO investors'" on five lines. Two Sol calls, 19,704 tokens, and nothing the planner could write would have passed.
- Cause: the rule asked a post without listed companies for "the group it hits", so the planner put "IPO investors and retail investors …" under `companies`, where code takes every entry for a company name. The same rule asked a post about one unlisted company for two companies.
- Rule: a group of people is moved to `deep.group` by code and is never a company name. A post about one company names that one; a sector post still names those its facts give.
- Check: engine/test_group_is_no_company.py.

## E-419 · 2026-12-26 · True facts about a SEBI rule were dropped by the new owner check
- Symptom: since E-410, "the minimum number of allottees in an SME IPO rises from 200 to 500" and three more true facts of premarket-2026-12-22 and premarket-2026-12-23-v9 were refused (Account 2). They stood in facts saved in earlier versions of those posts, which the check had not been tried on.
- Cause: a sentence that states a rule rarely repeats the regulator. It names "IPO", "SME", "QIP" or the news agency, and those counted as the owner of the figure.
- Rule: letters that one of the post's articles gives to common words name nobody, and neither does the agency in "as per the ANI report".
- Check: engine/test_owner_holes.py (`test_letters_for_common_words_do_not_take_a_rule_from_the_regulator`).

## E-440 · 2026-12-26 · A fact lost who did it, and a draft slide named the wrong payer
- Symptom: midday-2026-12-25-v3 (unpublished) had the fact "Paid Kishan's salary until March 2026 …", and its draft slide said Sundaram-Clayton paid him. The article says TVS Motor Corp. did.
- Cause: the article was cut into sentences after "Corp.". The true fact then matched no sentence, and the tail of the cut one took its place with a capital letter in front.
- Rule: no sentence ends before a small letter, nor at Corp., Pvt., Bros., Mrs. or an initial, where facts, slide words and repairs are cut. A piece that opens on a small letter never becomes a fact.
- Check: engine/test_whole_sentence.py (`test_the_fact_keeps_who_paid`, `test_the_tail_of_a_cut_sentence_never_becomes_a_fact`).

## E-441 · 2026-12-26 · A true negative was refused three times
- Symptom: the same post: the fact "the board did not seek the committee's recommendation" could not be told on its slide, and the writer turned it into "skipped a committee's approval".
- Rule: "Say what happened" (T59) is about headlines. A body line may say what did not happen when the slide's own fact says so; headlines and second lines stay refused.
- Check: engine/test_whole_sentence.py (`test_a_body_may_tell_a_fact_that_is_a_negative`).

## E-442 · 2026-12-26 · The plan left three bullets no room
- Symptom: slide 7 of the same post came back with 47 words of 38 three times. Its planned headline and second line took 23, so three bullets had 15.
- Rule: a planned second line that leaves a list under 18 words is opened, and the first words request writes it shorter. No extra call.
- Check: engine/test_whole_sentence.py (`test_a_long_second_line_leaves_room_for_the_list`).

## E-443 · 2026-12-26 · A busy git counted as a broken replay
- Symptom: the recovery card of 04:50 IST listed one build as broken: "Another git process seems to be running".
- Rule: that build is tried again after a short wait, twice at most.
- Check: engine/test_whole_sentence.py (`test_a_busy_git_is_no_broken_replay`).

## E-444 · 2026-12-26 · A correction could not change what it was refused for
- Symptom: premarket-2026-12-18-v2 stopped at slide words on "layout split-horizontal repeats the next slide's". Code gives a free layout only to an answer that names a layout, and a correction asks for words. Past that, the same build stopped on slide 4's saved picture order, which asked for a readable index level, for the same reason.
- Rule: a slide being written that has a neighbour's layout gets a free one by code, and a saved picture order that asks for text is cleaned when nothing was bought on it, whatever the answer holds.
- Check: engine/test_rate_range.py (`test_a_repeated_layout_is_changed_by_code`, `test_a_saved_picture_order_is_cleaned`).

## E-445 · 2026-12-26 · "% of what?" asked of an interest rate
- Symptom: postmarket-2026-12-16-v2 lost three calls on "the Fed … lifted its target range to 4% to 4.25%".
- Rule: a target range, or a rate "to", "at" or "from" a percentage, is its own base, as an interest rate already was.
- Check: engine/test_rate_range.py (`test_a_target_range_needs_no_base`).

## E-446 · 2026-12-26 · The recovery card said nine builds had got worse, and none had
- Symptom: the card of 05:32 IST counted 5 posts finishing offline after 7. Nine replays stopped on "seen in the last posts" or "measured close to postmarket-2026-12-16-v2".
- Cause: a replay compared an old build with today's list of posts, and three test posts had finished in between.
- Rule: a replay sees the posts there were when the build ran (`replay_history.of_its_day`). A rise in finished posts right after this change is the benchmark put right, not a recovery.
- Check: engine/test_replay_of_its_day.py.

## E-447 · 2026-12-26 · A page of 27 words still paid for a facts call
- Symptom: evening-2026-12-24-v3 spent 804 tokens to learn that its page holds one fact. The free look before a run (E-421) passes a page its machine can't open.
- Rule: the facts stage counts the story's words itself, once the page is saved, and asks nothing under 120.
- Check: engine/test_replay_of_its_day.py (`test_a_thin_saved_page_asks_nothing`).

## E-448 · 2026-12-26 · Three thin stories stood on the recovery card as open faults
- Symptom: midday-2026-12-25-v5, midday-2026-12-25-v6 and evening-2026-12-24-v3 counted as "open", though each now stops free on its page's word count (E-447).
- Rule: a stop before any model on a story that is too thin counts as "stopped earlier and free", never as cleared.
- Check: engine/test_replay_of_its_day.py (`test_a_thin_story_stopped_free_is_no_open_fault`).

## E-449 · 2026-12-26 · The rupee's level was given to "paise"
- Symptom: postmarket-2026-12-17-v2 stopped at the plan after two Sol calls. Its headline "Rupee falls to 92.41 per US dollar" and a line "rupee 92.41" were true; the check said the fact gives 92.41 to "paise".
- Cause: "the rupee fell 28 paise to 92.41" was read as a label "paise" with its own figure. A measure is no owner.
- Rule: a unit (paise, points, crore, per cent…) never owns a figure (`editorial_coordinator.UNIT`). A figure moved from one real label to another is still refused.
- Check: engine/test_unit_no_owner.py.

## E-461 · 2026-12-26 · Old builds got worse because another post was edited
- Symptom: the recovery card of 08:39 IST named three builds worse than at 08:03. Two had finished offline and now stopped at the cover's clip, on this morning's engine as on the older one.
- Cause: a build that never bought a cover plan was lent the newest post's. That was Baanganga Gold, still in work, whose cover was edited at 07:47 IST.
- Rule: a replay borrows one finished post's plan, kept as a copy that never changes (`studio/benchmarks/lent-cover`). Nothing a replay leans on may be a post still in work.
- Known limit: evening-2026-12-21-v5's "Swipe →" measures 3.0:1 against a limit of 3:1, so the same files pass on one machine and fail on another.
- Check: engine/test_replay_of_its_day.py (`test_the_lent_cover_plan_never_moves`).

## E-462 · 2026-12-26 · A page heading and a piece of advice filled the gold story's fact count
- Symptom: midday-2026-12-26-v3 paid for two plans (19,836 tokens) and stopped. Two of its six facts could not carry a slide: "MCX gold price down nearly 30%Notably, Gold has …" and "Gold should be part of a diversified portfolio with an allocation of approximately 5% to 10% …".
- Cause: a heading run into the next sentence was seen only after a letter or a full stop, not after a percentage (found by Account 2). Facts were checked for price targets, not for what a reader should own.
- Rule: a percentage followed at once by a capitalised word is glued. A sentence that tells readers what to buy, how much to own or for how long is held (`fact_pack.ADVICE`), whoever says it.
- Check: engine/test_glued_heading.py.

## E-463 · 2026-12-26 · A borrowed cover plan kept the lender's date and closing line
- Symptom: eight replays on the recovery card stopped at the cover plan or the free check with "date label '25 December · Midday'" on a pre-market post, or "slide 3's follow carrier echoes midday-2026-12-25-v4". No real build had said that.
- Cause: `rehearse.relabel` set the date only for slugs without "-v2" and never the word after it; the lender's closing object went along. A finding let through once and met again a stage later counted as cleared.
- Rule: a borrowed plan carries the borrower's date and edition word and a closing object of its own. The same finding met later is still open (`replay_history.judge`).
- Note: posts "finishing offline" rise on the next card for this reason. That is a corrected replay, not engine recovery.
- Check: engine/test_borrowed_cover.py.

## E-464 · 2026-12-26 · Two plans stopped on a date read as a figure and on two follow lines alike
- Symptom: evening-2026-12-18-v2 and midday-2026-12-17-v3 each stopped after two Sol calls. "On 18 December" was refused because the fact says "gains of over 18%". Slide 3 said "… for Siemens Limited order updates" and the last slide "… for Siemens Limited earnings updates".
- Cause: the approximation check read the day of a date as a figure and let 18 match 18%. The first plan of the second post had been refused for "can see what the", four words every such line is built from; the correction then came too close to slide 3.
- Rule: a day of a month is no figure, and a number matches only its own unit. "can" and "see" make no shared phrase. Two follow lines alike lose the last one's closing "updates" by code before a second call is bought, and only when nothing else breaks.
- Check: engine/test_plan_small_faults.py.

## E-465 · 2026-12-26 · An old build changed its result from card to card
- Symptom: two builds (midday-2026-12-20-v2, premarket-2026-12-17-v2) stopped at the free check on most recovery cards and passed it on one, with the same words.
- Cause: most likely git's one lock on its list of copies. Four replays run side by side, the free check could not make its scratch copy, and a check that breaks lets the post go on.
- Rule: making a scratch copy is tried four times over 13 seconds before it counts as broken.
- Check: engine/test_plan_small_faults.py (`test_a_busy_git_is_asked_again`).

## E-466 · 2026-12-26 · The replay stopped at a fault a real build mends free
- Symptom: midday-2026-12-20-v3 and evening-2026-12-21-v5 stopped at the render on "Swipe →", hard to read on the picture. The second flipped between machines, because it sits at the limit of 3:1.
- Cause: after a failed render a build's repair round first runs `engine/autofix.py`, which leaves the cue off when no ink reads there (E-399). The replay ran only the stage itself.
- Rule: a replay does the free, code-only half of the repair round once, then renders again. The half that asks a model stays out, so nothing is cleared on words nobody wrote.
- Check: engine/test_borrowed_cover.py (`test_a_failed_render_first_gets_what_code_settles_free`).

## E-467 · 2026-12-26 · The free repair kept a "Swipe →" the next check refused
- Symptom: premarket-2026-12-18-v2: after the repair the cue still read 2.5:1 on the cover and the render stopped again.
- Cause: `engine/autofix.py` measured the whole foot of the picture (3.3:1), the gate only the ring round the words. It also counted the printed words themselves as background.
- Rule: on a cover the repair measures where the words stand, without the words (`around`, the same boxes as `slide_fields.REGIONS`), and leaves the cue off below 3.2:1. A wordmark no ink makes readable still stops the post.
- Check: engine/test_structure_after_repair.py (`test_the_cue_is_judged_where_it_stands`).

## E-468 · 2026-12-26 · Trade words only the paid reader missed
- Symptom: first looks scored 3 or less because of "price band", "offer for sale", "cash conversion cycle", "repo loans", "real rates", "profit-booking" and ten more words nobody explained. The slide words had passed the free check.
- Cause: the check and the writer's word list both read `studio/glossary.json` `first_draft`, and the words were not in it.
- Rule: a trade word a reader did not know goes into `first_draft` with its plain meaning the same day. The writer then hears it with the facts, and code adds the bracket when it is left out. An explanation in the post's own words counts (`clear_copy.explained`).
- Check: engine/test_clear_copy.py (`test_trade_words_readers_stumbled_on_are_asked_for_before_pictures`).

## E-469 · 2026-12-26 · The reader reported the house's own design
- Symptom: 12 of 23 first looks listed the follow line on slide 3 as a repeat or a break in the story, and gave their score with that in mind.
- Cause: only pre-market and post-market posts told the reader about it, and no second look did (`early_checks.reader`). In several posts the follow line also promised something no slide had mentioned yet.
- Rule: every first and second look of an enrolled post hears the house design. A follow line whose own words make no sense still counts, and the plan is asked to name only what slides 1 to 3 have told.
- Check: engine/test_early_checks.py (`test_every_look_at_every_edition_is_told_the_house_design`).

## E-520 · 2026-12-26 · Opus asked twice for what code can settle
- Symptom: the cover call of Bosch, PSU dividends and Scripbox (midday-2026-12-24-v2, -26-v2, -24-v3) went out twice. The second one cost about 9,500 tokens in the two measured runs.
- Cause: our own checks. "₹3,000," was read with its comma and matched no fact. A dek 22 px wider than the box Opus gave it could only shrink, below the size the ladder allows. "privately files to go public" was no event, because "file" was missing from the list of moves.
- Rule: a figure ends before its comma, a label or dek box grows into free room before anyone is asked, and a filing is an event. The usage ledger now keeps what each cover answer was refused for, so the next repeat names its reason.
- Check: engine/test_cover_build.py (`test_a_box_too_narrow_for_its_dek_grows_when_smaller_type_is_refused`, `test_a_comma_after_a_figure_is_no_part_of_it`).

## E-521 · 2026-12-26 · A second plan call for one unexplained word
- Symptom: postmarket-2026-12-17-v2's plan was bought twice for three long deks and an unexplained "bond yield".
- Cause: long deks already go to the slide words call (E-310), an unexplained word did not, though that call is held to the same check and code can add the bracket.
- Rule: an unexplained trade word on a story slide goes to the slide words call, like a long dek.
- Check: engine/test_plan_wording.py (`test_an_unexplained_word_buys_no_second_plan`).

## E-522 · 2026-12-26 · "Rose" passed where the fact said "fell", because its reason said "rally"
- Symptom: "Bosch Limited shares open higher at ₹3,075" passed the free checks on a fact that opens lower. With one direction word changed, 33 of 84 saved slide lines that print a figure passed. Problem and a first answer from Account 2 (A2-20261226, "a changed direction").
- Cause: `meaning_words.swapped` asks whether the fact holds a word anywhere, not what the clause with that figure says.
- Rule: a line is held to the clause of its fact that prints the same figure (`clause_check.opposite`), and "will" beside a figure the fact hedges is refused. A "will" without such a figure is advice: it is asked once and stops nothing. Now 12 of 84 pass; none of 4,275 saved true lines and 856 draft lines is refused. The replay found one false refusal while this was written, the 50 of "Nifty 50" taken for a figure; it is a test now.
- Check: engine/test_clause_check.py.

## E-523 · 2026-12-26 · "Open lower at ₹3,075", and never from where
- Symptom: paid readers of midday-2026-12-24-v2 (slide 6) and evening-2026-12-24-v4 (cover and slide 2) had to guess what a move was measured against. The fact gave it.
- Rule: a move whose fact gives a base that the slide leaves out is asked for once, in the fact's own words; the cover's move is answered on a later slide. Advice only, nothing is computed.
- Check: engine/test_clause_check.py.

## E-524 · 2026-12-26 · "H1FY27" stopped newcomers
- Symptom: three saved reviews ask which months "Q3 FY27", "FY20" or "FY15" are.
- Rule: when facts are checked, code writes the months behind the code, and a slide that prints the code takes them. Only where an article the fact cites dates that period or the figure is the Indian state's own: Siemens closes its year in September.
- Check: engine/test_period_months.py.

## E-525 · 2026-12-26 · "Bond prices fall" was refused because the yield rose
- Symptom: the plan of postmarket-2026-12-16-v2 was refused for a true headline, and "bond prices rise" beside a higher yield passed. Found by Account 2.
- Rule: a line on bond prices or bondholders that names no yield is judged the other way round.
- Check: engine/test_clause_check.py.

## E-526 · 2026-12-26 · The free check gave up on a picture that was only lent
- Symptom: postmarket-2026-12-17-v2: the cover's words did not read on the stand-in picture, the dry run ended "not finished", and eight pictures ($0.158) were bought before the render named a fault the same audit reads for free. Found by Account 2.
- Rule: a cover refused only for contrast on a lent picture is drawn again on others, at most three times.
- Check: engine/test_dry_run_picture.py.

## E-527 · 2026-12-26 · The recovery figure rose because the list grew
- Symptom: "21 of 104" became "43 of 156" in a day; on the first 104 builds alone it went from 21 to 22. Found by Account 2.
- Rule: the card also gives the figures of those first 104 builds, the same ones every time.
- Check: engine/test_replay_history.py.

## E-528 · 2026-12-26 · "Rupee rises to 92.41" passed beside a rupee that fell to it
- Symptom: `clause_check.opposite` (E-522) skipped every direction word before "to", so a price told by its new level was never held. No saved post had it wrong. Found by Account 2.
- Rule: only "up to", "down to", "higher to" and "lower to" are no direction.
- Check: engine/test_clause_check.py.

## E-529 · 2026-12-26 · One unnamed person's word was told as a settled plan
- Symptom: evening-2026-12-21-v5 slide 7: "The RBI plans to favour these VRR loans", which "a person familiar with the central bank's thinking said". The desk asked for the attribution on the latest look only. Found by Account 2.
- Rule: a slide whose fact rests on unnamed people says so, or "reportedly". Advice while the words are written, asked once.
- Check: engine/test_clause_check.py.

## E-402 · 2026-12-26 · The reader and the desk asked for opposite things
- Symptom: on slide 4 of postmarket-2026-12-16-v2 the reader stopped at "Oil and US bond yields rebounded", code dropped the line, the desk asked for it back, and the next look began again: seven attempts. The review's "Its price falls when yields rise" was refused as no explanation of a yield, though the reader had asked for exactly that.
- Rule: a point the desk once refused the slide for lacking is never dropped for failing the reader; the review's new wording of it is printed. A yield is explained by what it does to the price in the order "price falls when yields rise"; the bare "Yields rise when prices fall" is not enough.
- Check: engine/test_yield_told_by_price.py.

## E-403 · 2026-12-26 · Two words too many stopped the words stage
- Symptom: evening-2026-12-25-v2 stopped after three calls on one dek of 18 words where 16 are allowed: "For FY26, the company's profit as a share of sales …", on a slide whose table prints FY26.
- Rule: a dek that is only too long loses an opening date by code when the slide prints that date elsewhere.
- Check: engine/test_dek_opening.py.
## E-404 · 2026-12-26 · Code bent the review's own sentence and the reader stopped at the result
- Symptom: Patanjali's second attempt (evening-2026-12-19-v2) ended at reader 5 with the desk still asking for one dek: "What matters to shareholders: Friday, 18 December brought a 0.51% fall …". The review had written "For shareholders, Friday, 18 December brought …"; the rest was code's, made to satisfy the rule that every slide names its affected group. Three slides of the post opened with it.
- Rule: when the group is named on the slide or on another slide of the post, an opening "For <group>," simply goes. A slide repaired in the review's words need not name the group again (`whoTold`). First drafts still must.
- Check: engine/test_for_group.py.

## E-405 · 2026-12-26 · Four points of one first look that the engine had made or could not take
- Symptom: midday-2026-12-20-v3 stopped after its first look with four points open. "Client codes rose from 27 crore in September 2026" gave no end (code had cut "to 28 crore" because the headline prints it, and refused the review's full line for the same reason). The review's new headline for a slide that repeated the cover was refused for losing the cover's figure. "Text-only closing slide with logo lockup" failed the freshness half. The queue in an Indian story did not look Indian, since nothing in its order said so.
- Rule: a "from X to Y" keeps both ends under a headline that gives Y. A headline the review calls repeated may drop its figure. The closing slide's house design is no likeness. (People in an Indian story: E-420.)
- Check: engine/test_first_look_points.py.

## E-406 · 2026-12-26 · The review's answer was cut, and a plan stood as a promise in a finished post
- Symptom: slide 4 of postmarket-2026-12-16-v2 lost "Higher yields mean lower prices", the review's own answer to its reader, because putting a yield's meaning back made the line two words too long (Account 2). Slide 7 of evening-2026-12-21-v5 said "The RBI will favour these VRR loans" where the article says the RBI plans to.
- Rule: a version of the review's line never leaves out one of its sentences. What a higher yield does to the price explains the yield. "Will" becomes the source's own "plans to" by code, also in a finished post as soon as a look is bought anyway.
- Check: engine/test_structure_after_repair.py, test_yield_told_by_price.py, test_plan_told_as_sure.py.

## E-407 · 2026-12-26 · A retry paid for new answers while an old one would have passed
- Symptom: Straive's second attempt (evening-2026-12-25-v2) bought three more answers for one slide and stopped again. The first attempt's last answer passes once E-403 cuts its opening, but refused answers were never looked at again. The report also named two faults and hid the third: the slide had to print "investors weighing EQT-backed Straive shares", every word of it, on a table with one free line.
- Rule: a retry judges the refused answers of earlier attempts by today's code before it asks (`slide_build.earlier_answers`). The affected group is its people ("investors"), and a table need not name them when another slide does. A stop names up to four faults.
- Check: engine/test_earlier_answers.py.

## E-408 · 2026-12-26 · A table's name column was squeezed to four lines, and one description stood in every headline
- Symptom: the free rehearsal of Straive's third attempt stopped at the render: "Revenue from operations, FY26" wrapped to four lines, because a long value and a long note took the whole row. Seven of its eight headlines also said "EQT-backed Straive".
- Cause: the name column of `.g-rows` had no width of its own. The planner copies a company's description into every line that names it.
- Rule: the name column keeps at least 240 px and the note wraps instead. "X-backed / -owned / -led <Name>" is printed on the cover and at its first mention inside; later lines print the name alone (`claims.described_once`).
- Check: engine/test_described_once.py; gate "Paragraphs" on the render.

## E-409 · 2026-12-26 · A refused figure stopped the build although the desk's own new lines removed it
- Symptom: the free rehearsal of 14 crore investors (midday-2026-12-20-v3) stopped at "six to eight months has no confirmed fact: remove it", while the same answer gave slide 6 new lines without it.
- Cause: a figure in words has no digits, so the copy repair could not find it and the finding went to the facts, where nothing can be done about it.
- Rule: a refused figure that stands on the slide and is gone once the desk's own lines are printed is settled by them (`repair_round.gone_with_its_fix`). Without such a fix it blocks as before.
- Check: engine/test_figure_gone_with_its_fix.py.

## E-432 · 2026-12-26 · A line code can correct for free kept a post from its next look
- Symptom: banks' cash (evening-2026-12-21-v5), attempt 7: the build ended "done" after two checks and changed nothing, although one reader question was open. The free rehearsal had passed.
- Cause: slide 7's "The RBI will favour" (its article: plans to) was a finding for the facts, and a round with such a finding is not taken up. The rehearsal draws the slides again first, so it took another path.
- Rule: a "says more than its fact" finding that `claims.planned` settles is code's (`repair_round.told_as_sure`). Whenever a look is bought, code also puts such lines right on the other slides (`repair_round.tidied`).
- Check: engine/test_review_own_words.py.

## E-433 · 2026-12-26 · The review's explanation of a term was refused as a textbook line, and its row labels were dropped
- Symptom: Straive's third attempt (evening-2026-12-25-v2). The reader did not know EBITDA; the desk wrote "EBITDA is profit before interest, tax and asset wear costs." and the check refused it as a standalone definition. The new words under each figure were dropped without a word.
- Rule: a definition the review itself writes, because its reader asked, is kept on the slide's `explains` and passes; a writer's own is refused as before. Words under a figure may change as long as no figure in them is lost; the figure stays the fact's. Before the first render "X-backed Name" is shortened on every slide, not only the refused ones.
- Check: engine/test_review_own_words.py.

## E-434 · 2026-12-26 · A company's ending lost its capitals
- Symptom: Straive's slide 4 printed "Starnmeer bv", and the reader took it for a typo.
- Rule: two capitals after a capitalised name in the post's own facts ("Starnmeer BV") stay as they are (`preflight.notes_acronyms`).
- Check: engine/test_described_once.py.

## E-435 · 2026-12-26 · A year on the cover had no fact, and a company was called its own business
- Symptom: PhonePe's second attempt (evening-2026-12-24-v2) stopped before its pictures: "numbers outside fact ['2027']", although a confirmed fact dates the listing to early 2027. Six headlines said "PhonePe's fintech business" for PhonePe.
- Rule: a year in the cover's words brings the confirmed fact that holds it (`cover_build.hold_facts`); a year no fact holds stays an error. "X's … business" in three or more lines, used by no fact, is X (`claims.not_roundabout`); a real part of a company stays.
- Check: engine/test_described_once.py.

## E-436 · 2026-12-26 · A line gave the company's revenue to its shareholders
- Symptom: PhonePe's draft slide 3 said "Its shareholders got ₹4,889 crore in reported revenue". Nobody was paid it; the line had to name its readers. Found in a free rehearsal, before any review.
- Rule: "<owners> got ₹X in revenue / sales / profit" becomes "The company reported ₹X in …" by code (`claims.companys_own`). Dividends, buyback and sale money stay with the people who get them.
- Check: engine/test_companys_own.py.

## E-437 · 2026-12-26 · A one-story post named its affected group on every slide
- Symptom: 79 of 416 questions in the saved fresh-reader reviews stood on lines carrying "its shareholders" or the like. The playbook asks for one affected group per story; the code asked for it on every slide, and a deep dive is one story.
- Rule: in a midday or evening post one slide names the group, with what changes for it (`edition.group_told_once`); the others tell what happened. None naming it still fails. Pre- and post-market posts, one story a slide, are unchanged.
- Check: engine/test_group_told_once.py.

## E-438 · 2026-12-26 · A whole sentence in a table cell
- Symptom: PhonePe's slide 2 had "The company made a net profit of ₹201 crore." as a table value; its label was squeezed onto four lines and the "Paragraphs" gate stopped the render. Found in a free rehearsal.
- Rule: code writes such a cell as figure and name, "₹201 crore net profit", and the post's own notes quoting the line follow (`claims.short_cells`). A sentence that says more than the figure stays.
- Check: engine/test_short_cells.py.

## E-439 · 2026-12-26 · The studio picked the cover whose words needed a box over the picture
- Symptom: midday-2026-12-19-v3 passed everything on its first attempt, but both cover clips were refused: the painter set the chair higher than asked, the headline's box covered its back, and the towel moved under it. The other cover had room for its words.
- Rule: the studio's own pick (test builds, or no editor pick in time) takes a cover whose claim and dek need no box, when the director's choice needs one (`produce_end.clear_choice`). In 18 saved posts 3 of 4 boxed covers had their clips refused, 1 of 14 clear ones. The editor's tap is never changed.
- Check: engine/test_clear_choice.py.

## E-450 · 2026-12-26 · Two false alarms stopped a post's slide words
- Symptom: midday-2026-12-25-v4 stopped after three words calls. "A measure of profit before interest, tax and depreciation, called EBITDA" counted as unexplained, and "day-to-day operations" as lifted from a newspaper page.
- Rule: an explanation followed by "called <term>" or "known as <term>" counts (`editorial.jargon_issues`); fixed everyday terms such as "day-to-day" and "year on year" count as one word when runs are compared (`voice.NAMES`).
- Check: engine/test_plain_enough.py.

## E-451 · 2026-12-26 · Slides that told a change without its size
- Symptom: in midday-2026-12-25-v4 the writer said the cash cycle "is shorter than peers'" and profit "rose sharply"; the cited facts held 33 against 60 days and ₹62.72 to ₹165.76 crore. Found in a free rehearsal.
- Rule: a paragraph or bullets slide with no figure (dates are none) gets its confirmed fact's own sentence, by code, when none of those figures stands elsewhere in the post and no check gets worse (`slide_build.size_from_fact`).
- Check: engine/test_size_from_fact.py.

## E-452 · 2026-12-26 · The repair took a story slide's main fact away because the closing repeated it
- Symptom: PhonePe's closing said "Follow … to see where IPO money goes" and slide 5 had told it. The reader noted the repeat, and slide 5, whose whole point it is, was asked to drop it.
- Rule: when an idea is told on a story slide and on the closing, the closing is written again and looks ahead (`repair_round.review_findings`).
- Check: engine/test_closing_repeats.py.

## E-453 · 2026-12-26 · A cover headline one word too long stopped the plan
- Symptom: evening-2026-12-24-v4 stopped after two plan calls (20,667 Sol tokens) on "name the subject in a short headline"; the headline had 10 words of 9, and the message never said so.
- Rule: the message gives the count; code says a too long cover line shorter ("0.1% below its previous close" → "0.1% lower") or takes the plan's own hook, when no other check gets worse (`editorial_coordinator.local_repairs`).
- Check: engine/test_cover_line_length.py.

## E-454 · 2026-12-26 · "FY2028-29" was printed "fy2028-29"
- Symptom: midday-2026-12-19-v3 slide 4. The capitals check knew "FY28" only (found by Account 2).
- Rule: FY and CY keep their capitals alone, with two digits or with a full year, and a saved small one is put right (`carousel.CAPS_OK`, `preflight._decap`).
- Check: engine/test_year_caps.py.

## E-455 · 2026-12-26 · Another cover bought a full second review, and slide 3 a picture of a sack
- Symptom: midday-2026-12-19-v3 had reader 5 and desk PASS and got its other cover. Slide 3 still showed the first cover's chair, the whole story was read again (30,378 tokens, reader 3 on unchanged slides), and "replace the empty chair picture" was read as an empty page, so the new picture showed a sack.
- Rule: slide 3's picture is drawn again when the cover's object changes (`slide_fields.cover_echo`); a story read and passed is looked at only where it changed (`post_state.decide`); an empty chair or room is no empty page, and slide 3 always keeps the cover's character (`repair_round.other_subject`).
- Check: engine/test_new_cover_costs_less.py.

## E-456 · 2026-12-26 · A good repair was taken back for the follow line's colour
- Symptom: after midday-2026-12-19-v3 got a new slide 3 picture, "Follow accent" measured the follow line at ΔE 23 from the body text. The blue wordmark and the follow line's own second row had been counted as body text, and all repaired slides went back.
- Rule: neither counts as body text (`carousel.follow_accent`); and with a new picture in the round, too, one slide's fault costs that slide's repair only (`repair_round`).
- Check: engine/test_test7_fixes.py, engine/test_repair_round.py.

## E-457 · 2026-12-26 · A repair kept the peers' 60 days and dropped the company's own 33
- Symptom: midday-2026-12-25-v4 slide 5 compares 33 days with its peers' 60. The reader asked twice which year the 33 days belong to, so the line was told to give way for good; the desk's finished sentence with both figures was refused because 33 stood in it. Cut to length, that sentence also became "puts it at 33 days" with nothing for "it" to mean.
- Rule: a figure the slide's own fact compares with another printed one never gives way (`repair_round.half_of_comparison`, `without_worn`), and code never cuts the sentence that the next one's "it" or "them" leans on (`slide_build.leans_back`).
- Check: engine/test_figure_stays.py.

## E-458 · 2026-12-26 · Cover words in a white box over the picture, and their clips refused
- Symptom: 14 cover options of 17-25 December had their words in a box over the subject; 3 of 4 clips filmed under such a box were refused, 1 of 14 without. The picture could move down 108 px at most, and most needed 120 to 300.
- Rule: a picture moves down up to 300 px, past 108 only where its own top, mirrored above it, goes on unbroken (`cover_build.goes_on`). Eight of the 14 lose their box; a cloth's peak and a spring, which would show twice, stay as they were. A picture whose clip passed stays where it was filmed (`filmed_as_is`).
- Check: engine/test_figure_stays.py.

## E-459 · 2026-12-26 · "Share of PhonePe's business": the article never said a share of what
- Symptom: "The share of lending services nearly doubled, from 9.49% to 18.45%" became "PhonePe's share of lending services" in the fact and "of PhonePe's business" on slide 3. The reader asked what it is a share of in three looks and the score fell to 3. An earlier copy of the article had the answer: "Lending services' share of it", of revenue.
- Rule: a moved share with no whole named is held at the free fact check (`meaning_words.share_of_nothing`, reason `share_of_what`; 1 of 11,610 saved source sentences besides one whose whole stands in the sentence before), and a repair replaces such a line at the first question instead of explaining it.
- Check: engine/test_figure_stays.py.

## E-480 · 2026-12-26 · Slide 3's object cut to a strip
- Symptom: evening-2026-12-24-v2 bought a clear picture of the cover's filled phone for slide 3; its layout ("statement") shows a picture 300 px high, so readers saw a red pane with fingers behind it (reader 3, desk FIX), and an earlier picture had been refused there too.
- Rule: slide 3, where the cover's object comes back whole, never gets "statement" (`slide_fields.fill_layouts`).
- Check: engine/test_figure_stays.py.

## E-482 · 2026-12-26 · Two false alarms stopped a slide six times
- Symptom: evening-2026-12-24-v4 slide 7. "The one-year implied yield, the extra cost of fixing a future dollar rate, fell" was refused as an unexplained yield, and "crossed below that level" as a sentence with a lost figure; the rounds ended two words over the limit and the post stopped.
- Rule: a term told in its own words right beside it is explained (`edition.TOLD_BESIDE`, never "the highest since June"), and "that level" is a figure's stand-in (`slide_build.LOST_FIGURE`).
- Check: engine/test_figure_stays.py.

## E-483 · 2026-12-26 · A cover line 36 px too low bought a second creative call
- Symptom: rehearsal of evening-2026-12-24-v4: a three-line dek ended below the safe frame, and the whole creative answer (about 20,000 Opus tokens) was asked for again.
- Rule: code moves the words up together by what sticks out, gaps kept, when the top has the room (`cover_build.lifted`).
- Check: engine/test_figure_stays.py.

## E-484 · 2026-12-26 · A clip grew lemons over the headline
- Symptom: midday-2026-12-24-v3 was otherwise finished at the first attempt (reader 5, desk PASS). Its motion brief said "The lemon field … stay still" of a plain yellow ground, and the video model drew lemons with lettering on them; the clip was refused.
- Rule: in a new cover's motion brief, a flat ground named after a colour that is also a thing becomes "plain background" (`creative_director.plain_ground`). Saved briefs stay, because a bought clip is matched by its prompt.
- Check: engine/test_figure_stays.py.

## E-485 · 2026-12-26 · "Skyline of bars" stopped a post that shows no bars
- Symptom: midday-2026-12-24-v3 had reader 5, desk PASS and a freshness PASS, and the engine's own ledger refused it: "skyline of bars along the foot" had taken in office towers, a tree-lined street and "empty boardroom with city window".
- Rule: a phrase is a skyline only when that is what it is about, and a drawn skyline of bars is never a photo of buildings (`sameness.is_of`); old phrases are moved out once (`unzone`). Tower photos have their own element, so a true repeat still rests.
- Check: engine/test_figure_stays.py.

## E-486 · 2026-12-26 · The cut went through the clerk's forehead
- Symptom: midday-2026-12-19-v3 (reader 5) got the desk's "the top edge currently cuts off his forehead". The bought picture shows his whole head; the slide's strip began at his eyebrows. The repair would have bought another picture and cut it the same way.
- Rule: when a review only says that the picture's edge takes something off its subject, code moves the cut 30 % of the box towards it, once, and buys nothing (`repair_round.cut_moves`, `compose.nudged`).
- Check: engine/test_figure_stays.py.

## E-487 · 2026-12-26 · "₹180 crore is told twice" on a slide that never prints it
- Symptom: midday-2026-12-25-v4 slide 3 lists its two sellers, ₹120 crore and ₹60 crore; the reader added them up and called slide 4's ₹180 crore a repeat. Nothing on slide 3 could be removed, so the post stopped after its new clip had passed.
- Rule: a slide does not repeat an amount that another slide prints and it does not (`cold_read.told_twice`, `prints`). A repeated idea told in words still counts.
- Check: engine/test_figure_stays.py.

## E-488 · 2026-12-26 · Slide pictures were bought upright and shown in a wide band
- Symptom: the review of evening-2026-12-24-v2 asked three times for "the whole phone, both ends"; each picture bought had the whole phone, and the slide cut it. Measured on 170 built slides: 148 pictures stand in a band at least 1.6 times as wide as high (middle value 1.85), all bought at 1280×1600, so more than half of each was cut away.
- Rule: a slide's picture is ordered in the shape it is shown, 2048×1152 (`slide_build.order`). A 4:5 picture already bought for the same words is still used, so nothing is bought twice. Covers stay 4:5.
- Check: engine/test_figure_stays.py.

## E-489 · 2026-12-26 · One undrawn screen tile stopped a good cover
- Symptom: evening-2026-12-24-v4 stopped at its cover options with both pictures bought: "local contrast below 4.5:1 on ‘Cheaper crude did not’". That line reads 8:1. On the saved files the check passes every time (110 looks by Account 2, two here); leaving one 256 px tile of the first screenshot without its words gives the exact message.
- Corrected the same day: the first fix measured small type line by line. It put a plate on this cover for another line, through an estimated box wider than its words, and is taken out again.
- Rule: a cover the reader check refuses is photographed once more after 0.4 s and judged again (`poster.shoot`). A real fault is there both times.
- Check: engine/test_cover_second_look.py. Found by Account 2.

## E-490 · 2026-12-26 · A cover line about what did not happen was refused only at the render
- Symptom: the rehearsal of evening-2026-12-24-v4 bought both covers and six slide pictures (stand-ins), then failed gate "Say what happened" on the dek's "Cheaper crude did not stop the slip." The repair had no words for it.
- Rule: a dek's last sentence that tells what did not happen is left out by code when the rest stands alone (`cover_build.only_what_happened`); any other such headline or dek goes back in the creative call's own correction, before a picture is bought (`told_negatives`).
- Check: engine/test_figure_stays.py.

## E-491 · 2026-12-26 · A ₹3 dividend was no figure, and Indian Oil was read as Indian Railway
- Symptom: midday-2026-12-26-v2 (PSU dividends) stopped at its plan. Its main fact, a ₹3 dividend, was held as "no checkable figure", because one-digit numbers without a unit were skipped, money included; ₹5 in its place would not have been noticed either. The plan was then refused twice for "'Indian' alone, write 'Indian Railway'" on "Indian Oil Corporation".
- Rule: a one-digit amount with a currency sign is a figure (`fact_pack.norm_figs`, `fig_meaning.read`), and "PSU" names no company. A first word that is plain English, or that another company of the post shares, is not a short name (`carousel.alone`, `short_names`). On 301 saved facts only the ₹3 one changes.
- Check: engine/test_figure_stays.py.

## E-492 · 2026-12-26 · "Friday, January 1" refused as a Thursday
- Symptom: the rehearsal of midday-2026-12-26-v2 refused its plan: "January 1 was a Thursday, not a Friday". A date without a year was read in the year that was ending; the article meant next week, 1 January 2027.
- Rule: a weekday and date that the post's own facts print together is right (`meaning_words.swapped`). Every late-December story about early January would have stopped here.
- Check: engine/test_figure_stays.py.

## E-493 · 2026-12-26 · "Opens lower" refused although the fact says "a downside gap, 9% below the previous close"
- Symptom: midday-2026-12-24-v2 (Bosch) stopped at its plan after two calls: "“lower” where its source says “rally”". The fact's own words for the fall were not among the words read as a fall; the only move word found was the rally of the day before.
- Rule: a downside or upside gap, and below or above the previous close, are read as a fall or a rise (`meaning_words.swapped`).
- Check: engine/test_figure_stays.py.

## E-494 · 2026-12-26 · A sister company was "corrected" into the post's own company
- Symptom: found on review by Account 2 and the learnings thread: "Tata Steel rose" in a post on Tata Motors was sent back with "write 'Tata Motors'", which would put the wrong company beside the move.
- Rule: a first word followed by another name is another company (`carousel.alone`). "Tata rose", "Tata Shares" and "Tata Q3" are still sent back.
- Check: engine/test_figure_stays.py.

## E-495 · 2026-12-26 · A yield explained in brackets was "unexplained"
- Symptom: postmarket-2026-12-17-v2 stopped at its slide words after three answers: "The yield (the return at the current price) on government bonds rose" under a kicker "Bond yield up". The check looked for "is" or "means", and then asked for "bonds" as well.
- Rule: an explanation in brackets, or "yield, or return," beside the word counts on the same slide; brackets with a figure do not. "The yield (the return …) on government bonds" leaves no bond to explain (`editorial.jargon_issues`, `edition.unexplained`).
- Check: engine/test_figure_stays.py.

## E-496 · 2026-12-26 · "Shareholders can see …" in front of a plain fact
- Symptom: evening-2026-12-24-v2 ended needs-repair on one line. The desk had asked for shareholders to be named, the line became "Shareholders can see lending services brought in 18.45% …", and the reader asked why shareholders are looking on.
- Rule: the sentence stands without its onlookers when another slide names the group (`claims.onlookers`), when slide words are written and before a look that is bought anyway.
- Check: engine/test_figure_stays.py.

## E-497 · 2026-12-26 · The video model wrote garbled letters behind a cover headline
- Symptom: evening-2026-12-24-v4's bought cover clip drew red and grey nonsense lettering on the empty sky, right behind the headline. The free reading named it (E-337) but only as a report; the clip was refused by luck, because the letters counted as "the subject passes behind the words".
- Rule: marks a take draws on empty ground under the words, joined to nothing the picture shows, are covered with the picture's own ground in the take's own shade (`poster.stray_marks`), so a paid clip is saved. Lettering that stays in a clip stops it. A moving subject, or a ground that only drifts in shade, is never touched.
- Measured: of the 42 saved takes of 26 December the reading named two, both real.
- Check: engine/test_clip_invention.py.

## E-498 · 2026-12-26 · "Dollar booking rate": a made-up name for the forward premium
- Symptom: evening-2026-12-24-v4 scored 3 of 5. The plan called the forward premium "the one-year dollar booking rate"; the repair moved the coinage about, and the second look asked again.
- Rule: the writers' glossary holds the forward premium and its usual coinages with one plain meaning (`studio/glossary.json`, first_draft). The plan and the words call get it when a fact uses the term, a repair gets it when the reader quotes the coinage, and a slide that leaves it unexplained is refused before the render.
- Check: `clear_copy.unexplained`, engine/test_figure_stays.py.

## E-499 · 2026-12-26 · The review's table rows were refused because they came as text
- Symptom: midday-2026-12-26-v2 stopped after its first look with three small faults open, though the review had written the answer to every one. Two answers were table rows written as text, `{"name": …, "value": …}`, and refused with "a row lost its name"; the third named the 28 December meeting, which stands in the verified background of the slide's own fact, and was refused as a new figure.
- Rule: a row written as text is read as a row (`repair_round.as_row`), and the figures of a fact's verified background are open to the review's own words, as they are to the first draft.
- The follow slide prints no figure, so a day the review names there becomes its month (`repair_round.on_follow_slide`); the free rehearsal found this one.
- Measured: the saved review of that post now settles all seven slides with no writer call.
- Check: engine/test_figure_stays.py.

## E-500 · 2026-12-26 · Colour that moves over a colour as light as itself read as "too small"
- Symptom: midday-2026-12-26-v2's clip shows gold pouring from a tilting nozzle on a pink ground, plain to see on a phone, and was refused at 5.4 % where 6 % is wanted. The floor was measured in grey, where gold and that pink are nearly the same.
- Rule: the size of the motion is measured in colour, at the same floor (`poster.loop_motion`). A change in lightness alone reads exactly as before.
- Measured on every saved loop near the floor: this one goes to 8.4 %; the ones known to be invisible, and the two other refused ones, stay under 6 %.
- Check: engine/test_clip_invention.py.

## E-501 · 2026-12-26 · A bought clip threw the figure up through the headline, and the spring could have been pressed for free
- Symptom: midday-2026-12-24-v2's action was "the spring slowly presses down a little and rises back". The bought take did the opposite: it shot up behind the headline within six frames, 42 % of one line, and no cut of it passes.
- Rule: a spring, coil or cushion that is pressed is moved by code like cloth and flowers are (`soft_motion`, kind "press"): down on its foot and back, with what sits on it, never up. What stands beside or hangs over it is held still.
- Check: engine/test_soft_motion.py.

## E-502 · 2026-12-26 · "over 9% below Wednesday's ₹3,270 close" was asked "% of what?"
- Symptom: the desk's own line for slide 6 of midday-2026-12-24-v2 was refused, though it names the close it compares with; the rule knew only "its", "the", "their" and "previous". The round ended on that one line.
- Rule: a named day's close is a base (`carousel.MOVED`).
- Check: engine/test_soft_motion.py.

## E-503 · 2026-12-26 · A post its reader followed stopped on one small question
- Symptom: banks' cash, Patanjali and PhonePe (evening-2026-12-21-v5, evening-2026-12-19-v2, evening-2026-12-24-v2) each ended needs-repair at reader 4 of 5, desk PASS, with one question left. Archit, 2026-12-26: "Allow one minor reader question only when comprehension is confirmed and the reader score is at least 4/5. Financial inaccuracies, misleading claims, missing material context and genuine ambiguity remain blocking."
- Rule: the desk, which holds the facts, says in the same review whether the reader had the line right, whether the facts hold something the line needs, and whether the question is minor (`reviewer_words.QUESTION`). Only then one question may stay (`cold_read.minor_question`), and it is shown on the job as `reader_question`. Code can only refuse: a figure, a company, a cause, two readings, the cover, a second question or a repeat blocks as before. A review from before this rule stays blocked.
- None of the three passes by it. Two really missed something the facts hold (the buyback's 66 working days; which deposits were due), so their lines now say it.
- Check: engine/test_minor_question.py.

## E-504 · 2026-12-26 · One word too many on the cover's line bought a second plan
- Symptom: midday-2026-12-24-v2 and premarket-2026-12-24-v2 each paid a second Sol call (7,400 to 9,700 tokens) with one fault open: slide 1's line had 18 words where 16 are allowed. The printed cover line is written by the cover call, not taken from the plan. midday-2026-12-26-v2 went back for a legal name told four times.
- Rule: code splits that line at its own turn or points the cover call with slide 2's first sentence (`editorial_coordinator.cover_dek`), and leaves "Limited" on the first mention only (`legal_once`). Each is kept only when it closes a fault and opens none.
- Measured on every saved plan answer: of the nine recent stories that stopped at the plan on their first attempt, all but the thin gold one (midday-2026-12-26-v3) pass today's checks.
- Check: engine/test_cover_pointer.py.

## E-520 · 2026-12-26 · Five stories of one day were shown as one failed post
- Symptom: RM Inbox → Usage by post showed Baanganga Gold with 8 attempts, 127.9K tokens and "failed". It was certified in 4 attempts and 102,614 tokens; the rest belonged to midday-2026-12-25-v3, -v5, -v6 and -v7.
- Cause: a usage receipt keeps the slug without its -v number and took its title from any post of that day. "5/3 attempts measured" came from counting readings, not attempts.
- Rule: a story is its whole slug, read from the build id. The page groups by that, and `carousel_usage.story_title` never borrows a neighbour's title. The result, the latest attempt and the cost against target are shown apart.
- Check: engine/test_studio_routing.py; rm-inbox tests/studio.py.
## E-505 · 2026-12-26 · A list of two was refused only after the pictures were paid for
- Symptom: postmarket-2026-12-17-v2 stopped at the render: slide 6 "numbered with 2 items (3–5)". The plan had three lines, the words call wrote two, and nothing counted them until both covers and six pictures were bought.
- Rule: the words stage counts a list as the audit does, on every slide before the closing pair (`slide_build.list_count`). A list one or two short takes the plan's own line whose figures the slide does not tell yet (`fill_list`, free); only when none fits is the writer asked again.
- Check: engine/test_list_count.py.

- E-503, second half (Account 2, A2-20261226-what-the-minor-reader-question-rule-saves): on 159 labelled reader questions the code's own veto let 19 of 80 serious ones through, had the desk called them minor. It now refuses all 80; 16 of 73 minor ones may still pass. The desk is asked for anything the line needs, whether or not the facts hold it.

## E-506 · 2026-12-26 · A black rim stayed round the date label when the sleeve behind it moved away
- Symptom: evening-2026-12-24-v2 was certified ready at reader 5 of 5, and its cover clip still showed a dark line on three sides of the date label in most frames. Seen only by eye.
- Cause: the type was laid back with two or three pixels of the still picture round it. Where a dark sleeve stood behind the box at rest, those pixels stayed dark.
- Rule: round the type the moving frame's own ground shows (`poster.laid_back`). Frame 0 is still the poster to the pixel.
- Measured on 13 saved covers and looked at the four worst besides this one: only this one showed it.
- Check: engine/test_clip_rim.py.

## E-507 · 2026-12-26 · A page of advice passed the word count and paid for a plan
- Symptom: midday-2026-12-26-v3 (gold down 30 %) had 480 words, three of them things to check, and stopped after its facts and two planner calls (21,744 tokens).
- Rule: the free look before a test build counts the different checkable statements of the article (`article.checkable`): a new figure, something that happened, what somebody named said. Fewer than four, and the story is set aside with no model call. Written by Account 2 (A2-20261226-refuse-an-article-with-fewer-than-four-checkable-statements).
- Left out of its patch: the same stop in the facts stage. It would reach the live midday and evening posts, and the margin is one statement (three refused, four and five finished).
- Check: engine/test_thin_story.py.

## E-540 · 2026-12-26 · Four well-known companies' results tables could not be read for the daily flow reel
- Symptom: Reliance, Bharti Airtel, Varun Beverages and Pidilite never held, so the reel's company list ended in the first half of January.
- Cause: excise duty printed inside both sales and costs (Screener takes it out of both); a sum of costs with no label; a total misread by one digit in the text layer. Found by Account 2 (A2-20261226-five-more-reel-companies-hold-once-the-filing-reader-follows), written again here.
- Rule: every figure still has to equal Screener's. A total put together from the cost lines counts only when each line was read once and total income less that sum, with the share of associates, is the printed profit before tax. A reel on sales after excise duty says so in its source line. Goods read in one year only are never compared.
- Left out: Titan. Its quarter holds a ₹671 crore fair-value gain and a ₹490 crore customs benefit, which a viewer would read as normal profit.
- Check: engine/test_flow_tables.py.
## E-509 · 2026-12-26 · A usage limit was reported as "JSONDecodeError" and counted as a crash
- Symptom: midday-2026-12-26-v7 stopped at its cover call with "Expecting value: line 1 column 1". Nothing had been answered: both Claude accounts were at their limit, and the post should have parked until the reset.
- Cause: the role server runs `studio_role.py` as a script, and `creative_director` imports it a second time. The failure raised in that second copy is not the class the server catches, so its thread died and the build read an empty line.
- Rule: one copy (`sys.modules["studio_role"]` is the running script), and the server always answers, with the reset time when there is one.
- Check: engine/test_limit_not_crash.py.

## E-513 · 2026-12-26 · A slide two words over stopped a post, because it also told a figure twice
- Symptom: midday-2026-12-26-v5 stopped at slide 5 after three writer calls: 52 words of 50, and "80 %" in both the dek and the body. Code shortens a slide that is only too long; the second line kept it from trying.
- Rule: a figure told twice beside a length fault is the same fault (`slide_build.only_long`): the sentence that tells it again goes, and every check must pass on what is left.
- Measured: the saved answer now passes with no new call.
- Check: engine/test_limit_not_crash.py.

## E-514 · 2026-12-26 · Another company's promoters stood among the facts of a post
- Symptom: midday-2026-12-26-v6 (Jakson Powergen's IPO papers) held "promoter Navratanmal Jeetmal Ganna will sell shares worth up to ₹120 crore" as a confirmed fact. That is Baanganga Gold. The planner left it out, and was refused for leaving a fact without a slide.
- Cause: "files", "IPO" and "Sebi" made four articles about two other companies "related", and a pack one fact short was filled with a sentence from one of them. The article's own fact it lacked (5 to 3,750 kVA) had been dropped, its figure read as Cummins's because of ", powered by Cummins engines,".
- Rule: filing words make no related story (`edition_flow.EVERY`); another article fills a gap only when a fact already stands on it, with a sentence naming whom its headline names (`fact_pack.top_up`); an aside the article prints word for word takes no figure (`fig_meaning.ASIDE`).
- Measured on every saved subject: the only links lost are six about other companies.
- Check: engine/test_limit_not_crash.py.

## E-512 · 2026-12-26 · A closing date on the cover would have stopped the post after the cover call
- Symptom: the free rehearsal of midday-2026-12-26-v5 stopped before the pictures at "numbers outside fact ['30']": the cover said "close December 30", which a confirmed fact dates, but not the cover's own.
- Rule: a day on the cover brings the confirmed fact that dates it, as figures and years do (`cover_build.hold_facts`). A day no fact gives stays refused.
- Check: engine/test_limit_not_crash.py.
## E-508 · 2026-12-26 · The cover's headline and dek told two companies' stories
- Symptom: evening-2026-12-18-v2 printed "National Stock Exchange of India hits record ₹2,749" over "BSE Limited will cut share trading fees". The reader could not join them, the repair could not rewrite it, and the post stopped at 110,446 tokens.
- Rule: the dek's first sentence may not name only companies the headline does not (`cover_build.split_story`, read with the facts check before a picture is bought). On all saved covers it refuses this one alone.
- Check: engine/test_split_story.py.

## E-541 · 2026-12-26 · A reel said "profit fell" and hid the one-off charge that did it
- Symptom: the IRCTC test reel (flow-2026-12-26-v2) passed every gate and the desk with "₹19.8 of every ₹100, down from ₹29.8". A ₹116 crore provision took ₹8.7 of those ₹10. The chart netted it against other income as "₹2.7 one-offs & other items". The figures also came from the standalone table under the word "consolidated" (₹1 crore apart). Never published.
- Cause: one-offs were only a remainder, and the reader took the first table within its tolerance.
- Rule: a one-off, or an unusual share of associates, of 5 % of the profit before tax or more moves the reel to look B, whose operating profit comes before it; a company look B does not fit is skipped. Last year's profit with such a one-off is not compared. A page headed as the other statement is never read.
- Checked back: the published reels of 23 to 26 December compare operating profit or name a cost, so none is affected.
- Check: engine/test_flow_tables.py.
## E-515 · 2026-12-26 · A fact told on two slides bought a second plan
- Symptom: 8 of 33 saved first plans paid a second planner call (9,036 to 16,714 tokens) because one fact stood on two slides while another had none. Found and measured by Account 2 (A2-20261226-a-plan-that-uses-one-fact-twice-is-settled-by-code-and-the-s); this version is our own.
- Rule: the later slide takes the untold confirmed fact nearest to what it said, and the slide words call writes its headline and dek from it (`editorial_coordinator.own_facts`). Only when nothing else is left for the planner, and never with a fact on hold. The old lines are refused if they come back.
- Measured on every saved first plan: 15 need no second call, 11 before.
- The request now tells the planner that the closing takes a fact of its own, as the check always asked.
- Check: engine/test_own_facts.py.

## E-516 · 2026-12-26 · The planner heard two rules about the affected group and invented "valuation watchers"
- Symptom: Siemens (midday-2026-12-17-v3) named "order watchers", "chart watchers" and "valuation watchers", one a slide, and the reader stumbled on the lines built round them. In the first reviews since 25 December 16 of 136 questions came from a forced group (count by Account 2, A2-20261226-the-planner-still-hears-two-rules-about-the-affected-group-a).
- Cause: E-437 replaced one of two sentences. "WORD FOR WORD inside its heading or dek", on every slide, stayed in the request.
- Rule: a deep dive hears one rule: one slide fills `who`, the others leave it empty. Code fills it for the checks, and neither the writer, the repair nor the desk is shown it on a slide that does without. Roundups are unchanged.
- Whether it saves a reader question shows on the next new plans; not measured yet.
- Check: engine/test_own_facts.py.

## E-531 · 2026-12-26 · Right first plans went back to Sol, and closing lines were compared with November's posts
- Symptom: "₹92.93 per dollar" beside a fact's "92.93 per dollar", "a record ₹1.93 lakh crore" beside "the previous record of ₹1.76", and "0.2% of GDP plus 0.3%" each bought a second plan. midday-2026-12-26-v5 repeated the closing line of the day before, unseen.
- Cause: figures were tied to the nearest word; a post without `postDate` took its file's time, and a fresh checkout stamps every file with today.
- Rule: the three readings are put right; a post's day comes from postDate, its name, the follow ledger, then its job, and a dead post takes no line; a vague plan headline on the cover is a note, because the cover call is held to the same rule. (Account 2)
- Check: engine/test_plan_false_refusals.py.

## E-532 · 2026-12-26 · One word too many on the last slide bought a second plan
- Rule: code turns "to see how" into "for how" and "New IPO readers" into "IPO readers" when that closes the fault and opens none. "From Wednesday's close" passes when Wednesday was the session before the fact's own date. (Account 2)
- Check: engine/test_last_slide_word_over.py.

## E-533 · 2026-12-26 · A finished carousel never said why its story happened
- Symptom: evening-2026-12-19-v2 told a paused buyback on eight slides and left out the reason its own cover fact gives.
- Rule: when the cover's fact gives a reason and no slide holds any of its words, slide 2 is asked for it, in the fact's words (`clear_copy.reason_lost`). (Account 2)
- Check: engine/test_a2_reason_lost.py.

## E-534 · 2026-12-26 · "PAN" was printed "pan" because the facts say "PANs"
- Rule: a plural keeps its capitals (`preflight.notes_acronyms`). (Account 2) Check: engine/test_a2_plural_capitals.py.

## E-535 · 2026-12-26 · A cover clip set again had no look of its own, and the words that passed were opened again
- Symptom: PhonePe (evening-2026-12-24-v2), ready at 5 of 5, went back to needs-repair over an unchanged line; nobody was asked about the new clip.
- Rule: a pass counts only for the cut it was given to. When only the clip of a passed post changed, the clip alone is looked at. A cut that was refused is not paid for a second time on the same slides (`post_state.clip_unjudged`, found when Account 2's patch was reviewed).
- Check: engine/test_clip_look.py.

## E-536 · 2026-12-26 · Every correction of one Siemens slide was refused
- Rule: a line that names the very owner its fact names is right ("Its Mobility business"); a list line that repeats the headline's figure only to date it becomes "The order book figure is as of March 2026." (Account 2)
- Check: engine/test_first_look_points.py.

## E-537 · 2026-12-26 · Serious reader questions in new words could have stayed open as "minor"
- Rule: `cold_read.IN_DOUBT` also knows "can't tell", "differs", "leaves out", "to compare" and the like. (Account 2) Check: engine/test_reader_doubt.py.

## E-538 · 2026-12-26 · Two stories of one day shared their costs and were never compared for repeats
- Rule: engine/story.py alone decides whether two names are one story: a shared link or company, or "replaces"; without evidence they stay one. Pre- and post-market are one post a day. (Account 2)
- Left as it was: a publishing hold still covers every -vN of its day (`jobs.held`). A hold is never narrowed by a guess.
- Check: engine/test_story.py.

## E-539 · 2026-12-26 · Last year's low was told as this week's
- Symptom: midday-2026-12-26-v7 printed "On 24 December" for the low of 24 December 2025, two slides after the close of 24 December 2026.
- Rule: a day or month at least 350 days old keeps its year, written by code from the slide's own fact, unless another fact of the slide gives that day in another year (`event_words.with_year`). (Account 2)
- Check: engine/test_event_words.py.

## E-542 · 2026-12-26 · Right corrections were thrown away on form after the review was paid
- Rule: on a repair too, "will" becomes the source's own "plans to". A cover dek may gain a period that a slide on the same fact prints, and may then lose a figure another slide prints; what does not fit its seat goes from the old part, never the new. (Account 2)
- Check: engine/test_repair_round.py.

## E-543 · 2026-12-26 · "fell 1.61%" passed beside "jumped ₹1,997, or 1.61%,"
- Cause: the comma cut the share from its verb (rest of E-528). Rule: ", or 1.61%," stays in its clause. (Account 2) Check: engine/test_clause_check.py.
## E-517 · 2026-12-26 · A price move with no direction was a confirmed fact, and the review was paid four times for it
- Symptom: midday-2026-12-26-v7 (Karur Vysya Bank) finished at reader 3 of 5. Slide 2 said the close "differed by 0.61%"; four rechecks in a row asked whether it rose or fell (34,900 Sonnet tokens).
- Cause: the article itself prints "closed 0.61% at ₹308.40". The figure was in the source, so the fact passed, and no honest wording of it can.
- Rule: a move whose direction the source never gives leaves the fact before anything is planned; the price stays. Among all saved facts only this row changes.
- Check: engine/test_known_moves.py (`fact_pack.known_moves`).

## E-518 · 2026-12-26 · "Sebi’s" was read as no name at all
- Symptom: midday-2026-12-25-v2 stopped at the render with its pictures bought: "the headline names nothing a reader can check" about "Sebi’s proposal blocks trades in the affected security".
- Cause: `editorial.has_anchor` compared the word with its possessive 's.
- Rule: a possessive name is that name.
- Check: engine/test_possessive_name.py.

## E-519 · 2026-12-26 · A head stood under the wordmark and only the finished render said so
- Symptom: the same post failed "Header contrast (pixels)" on its cover: a drawn head behind "The Rupee Magazine", no ink reads there.
- Cause: the words' own ground is measured when a cover is set (E-091, E-343), the wordmark's was not.
- Rule: when no approved ink reads under the wordmark, the picture goes down until one does, only as far as its top goes on unbroken and every line keeps calm ground. A picture whose clip has passed stays. Of the saved covers only this one moves.
- Check: engine/test_free_wordmark.py (`cover_build.free_wordmark`).

## E-530 · 2026-12-26 · One cover line a few pixels too wide cost a second Opus call and stopped the post
- Symptom: midday-2026-12-26-v5 (three IPOs) stopped at the creative stage after 32,070 Opus tokens. A dek line did not fit its box, which was already as wide as the page. The repair shrank the type to 40 px and was refused, because the ladder says 44.
- Cause: code could shrink the type or widen the box, but not break the same words elsewhere. The finding itself offered "a smaller size", which another check forbids. The refused answer was never looked at again.
- Rule: a dek that does not fit keeps its words and size and is broken again, on one more line where there is room. A saved cover that was refused and passes today's checks is used, as long as the plan and slide words are not newer.
- Measured on the saved answer: it passes now, with no call.
- Check: engine/test_refused_cover.py.

## E-544 · 2026-12-26 · A headline that opens with "PhonePe’s" named nothing
- Symptom: evening-2026-12-24-v2 was refused for "PhonePe’s fintech business reverses its net loss".
- Cause: names are read from the second word of a sentence, since any first word has a capital; E-518 settled only the possessive.
- Rule: a word with a capital inside it is a name wherever it stands.
- Check: engine/test_possessive_name.py.

## E-545 · 2026-12-26 · A repair was thrown away for a phrase its own headline says
- Symptom: two paid rewrites of slide 7 of evening-2026-12-21-v5 were refused for length; both held "of different durations", which the headline says.
- Rule: when a body is too long, a phrase between two commas goes if the headline or dek already says all of it and it holds no figure, name or "not". Every check runs again.
- Measured: of 89 saved repair answers 28 are accepted instead of 26, both on this slide. Most refusals for length stay.
- Check: engine/test_words_that_fit.py (`slide_build.untold`).

## E-546 · 2026-12-26 · The sheet of measured pairs went to the full review at full size
- Cause: it was added after the other review pictures were made small.
- Rule: every picture the full review gets is made small first; this one is 660 px wide, and its slide text still reads.
- Estimated by code only, not confirmed on a paid review.
- Check: engine/test_small_review.py.
## E-550 · 2026-12-26 · A plan code could settle was bought twice, and refused, because the settling lost a pointer
- Symptom: midday-2026-12-26-v6 (Jakson Powergen) stopped at the plan after 18,840 Sol tokens. The first plan told one fact twice (E-515's case), yet a second call was bought; that one was refused for "2026", which its fact calls "this calendar year", and for a lost effect line.
- Cause: E-515 took the slide's `kind` away with the old fact, and the plan's `effect` still pointed at the line to be rewritten; a body left to the slide words call was counted as "0 items". And a refused plan was judged again without E-515.
- Rule: a slide that takes another fact keeps its kind; the effect then points to the slide that names whom the story hits; "this calendar year" is the post's own year. A saved refused plan is judged with every settling step of today.
- Measured on the saved answer: the first plan passes now, with no call.
- Check: engine/test_own_facts.py.

## E-551 · 2026-12-26 · The review wanted a source for the cover's date label
- Symptom: evening-2026-12-24-v2 (PhonePe) had a reader at 5 of 5 and a desk PASS, and stopped: "24 December · Evening has no confirmed fact: remove it".
- Cause: the desk listed the label code writes among the figures.
- Rule: the label (day · edition) is never a figure to source. A bare date still is.
- Check: engine/test_own_facts.py (`cold_read.without_label`).

## E-552 · 2026-12-26 · A finished post read failed, and its awning blew over the words
- Symptom: midday-2026-12-26-v5 passed every review (reader 5 of 5); its build said "the assigned poster-artist stage did not complete". Its bought clip swelled behind 61 % of the cover's words, so the cover stood still.
- Cause: the saved cover answer, refused once and accepted later (E-530), writes no new step, so the newest step on file was the refused one. "Awning" was not among the soft things code moves for free, so a clip was bought and nothing free was tried after it.
- Rule: the paid cover answer that stands says who made it. An awning sways from the cover's own pixels, away from the words.
- Check: engine/test_told_and_kept.py.

## E-553 · 2026-12-26 · An office tower counted as a fuel station, because both were seen at dusk
- Symptom: midday-2026-12-26-v7 (Karur Vysya Bank) passed its reader, desk and freshness reviewer and stopped on "resting: empty fuel station forecourt at dusk".
- Cause: the hour was read as the defining shape of the picture.
- Rule: "at dusk" or "before a night skyline" says when, not what. A picture of the sky or the hour itself is still named by it.
- Check: engine/test_told_and_kept.py (`sameness.HOUR`).

## E-554 · 2026-12-26 · A slide stopped over a figure the slide before it had told
- Symptom: midday-2026-12-26-v6 slide 7: "higher than the previous record of ₹1.76 lakh crore in 2025" was one word over and repeated slide 6; three paid answers, none accepted.
- Rule: a figure the check names as told on another slide leaves "the previous record of …", where the sentence is whole without it. It stays everywhere else, and every check runs again.
- Check: engine/test_told_and_kept.py (`slide_build.drop_told`).

## E-570 · 2026-12-26 · Three looks were bought at a line the review had already written anew
- Symptom: midday-2026-12-26-v6 (Jakson): each of three looks quoted "Cummins Power source". Each review wrote the table without that cell, and the engine printed the old one (29,057 Sonnet tokens).
- Cause: the repair kept a table cell the new words left out (its own fix, in `repair.check_patch`). Nothing checked, before the next look, that the words a look had written were on the slide.
- Rule: when two looks running could not follow a line, and it is still printed though the last one wrote that field without it, no further look is bought: the review stops free and names the line. Asked once is not enough, other words on the slide often answer it.
- Measured on 42 saved looks whose slides are kept: it holds one, Jakson's last, and none that passed. Holding after the first question would have held four, two of which passed.
- Check: engine/test_never_printed.py (`post_state.never_printed`).
## E-555 · 2026-12-26 · The review's corrected table was thrown away, and three more looks were paid for the same two cells
- Symptom: midday-2026-12-26-v6 slide 2 kept "Cummins · Power source" and "5 kVA to the top rating" through four looks (29,057 tokens for the last three), although the first one gave the right cells.
- Cause: `repair.check_patch` took a table value over only when neither side held a figure, and could not take a label away. It dropped both without a word and reported "rows rewritten"; the dek beside them was then refused for a lost figure.
- Rule: a table value may be said in full when it keeps every figure it had and each new one stands on the slide or in its fact. A label without a figure on one row alone goes when the new row has none.
- Also: a Roman numeral is no shouted word (`carousel.CAPS_OK`); `preflight._decap` printed "CPCB iv+" and the review asked for it three times.
- Check: engine/test_table_repair.py. On the saved answer, the first correction now passes whole.

## E-556 · 2026-12-26 · A tarpaulin pulled tight had no free motion
- Symptom: the same post bought a clip that slid as one piece, and would have ended with a still cover.
- Cause: a tight sheet shows too little ripple, and code tried nothing else.
- Rule: cloth that hangs over a thing and shows no ripple swells from the ground instead; flags and curtains do not.
- Check: engine/test_table_repair.py.
## E-547 · 2026-12-26 · The review's own sentence was refused for "capped", and a second look was bought on half a correction
- Symptom: evening-2026-12-18-v2, slide 3. The review wrote a new second line and a new body. The second line was printed; "That capped nine straight trading sessions of gains" was refused with "capped what: the quantity or the price?". The old body the reader had asked about stayed, and the next look (11,182 tokens) asked about it again.
- Cause: the plain-words check reads every "capped" as a limit.
- Rule: "capped" followed by sessions, a run, a rally, a streak or gains ends them and needs no "of what". A limit still does.
- Measured: on the saved reply both lines are printed now. Whether the next look would have passed is unknown; the cover had an open question too (E-508).
- Check: engine/test_capped_run.py.

## E-548 · 2026-12-26 · Five right sentences of the paid review were refused by checks that misread them
- Symptom: of 153 slides the review's desk reworded since 25 December, 13 were still refused in whole or in part. Eight refusals were right or a matter of length. Five were wrong: "gaining over 18%" read as "% of what", "₹26,300 crore of that" under one sum, "cash-free" said as "without its cash", six IPOs' joint sum taken for the heading's company, and a table's row of words moved into the line above.
- Rule: each check knows that one case and still refuses its neighbours: two sums above "that", any other "without" beside a figure, a sum the line does not count itself, a table row with a figure.
- Measured: 845 saved slides give the same 1,112 findings before and after. No saved look is counted: only one of the five was followed by a look on the same line.
- Check: engine/test_paid_words_kept.py.

## E-560 · 2026-12-26 · The order for a cover clip never named the words' space
- Symptom: 10 of the 29 first cover clips from 20 to 26 December moved behind the words and were refused.
- Cause: the clip model gets the picture without its words, and its order said only that "the text fields" stay still.
- Rule: a new cover's order says which area stays empty. A clip already bought keeps its order, so none is bought twice. How many refusals this prevents is unknown until new clips are bought.
- Check: engine/test_cover_build.py.

## E-561 · 2026-12-26 · A finished post was stopped for a line that a later post had copied
- Symptom: evening-2026-12-24-v2 had passed its review. Its tenth build stopped at "Follow slide": its last line echoes midday-2026-12-26-v5, which was planned nine hours after it.
- Cause: the check held every post against every other one, whoever wrote first.
- Rule: the later writer yields. A post keeps the lines it already holds against posts planned after its own plan. A line written now is held against everybody, and so is a post without a plan row.
- Check: engine/test_plan_false_refusals.py. Of 34 saved posts with a plan row, only this one changes from refused to free. Both posts have fresh lines by hand since PR 772, so nothing changes today.

## E-562 · 2026-12-26 · A cover that was already set kept its picture under the wordmark
- Symptom: midday-2026-12-25-v2 still stopped at the render on "Header contrast (pixels)" for slide 1 after E-519.
- Cause: E-519 moves the picture only where a cover is first set. For a cover already set, autofix.py only chose another ink, and none reads on a dark head.
- Rule: for that failure on slide 1, code sets the chosen cover again with E-519's own rule when it would move the picture, then chooses the ink. A cover filmed as it is, or already lower, stays.
- Check: engine/test_lower_set_cover.py.

## E-563 · 2026-12-26 · DeepSeek's facts and slide words had no step row
- Symptom: Account 2 counted 255,163 of 2,170,589 tokens of 26 December that receipts hold and step rows miss, all DeepSeek. Totals were right; the cost per stage was not.
- Cause: the fact, reserve fact and slide words calls wrote no row, and a repair's row left out the cached input.
- Rule: every answered DeepSeek request writes one row with all the provider counted (`step_result.deepseek_call`). A saved answer used again writes none, and a row that can't be written never stops a build. Receipts stay the source for totals.
- To confirm on the next paid build: its report says "deepseek n = n".
- Check: engine/test_step_gaps.py; free report: `python3 engine/step_gaps.py <build id or post>`.

## E-557 · 2026-12-26 · A story was queued for an edition that closed before it was published
- Symptom: midday-2026-12-26-v8 stopped at the facts, "the editor's link could not be read". The link was fine: published 17:55, and a midday post may use nothing after 15:29. One counted attempt, no tokens.
- Cause: the cutoff was first read when the facts were fetched, inside the build. Nothing compared the two times when the story was declared or started.
- Rule: a test build whose story came out after its post's cutoff stops at the switch check, with both times named. `validation_gate.py --add <slug> --link <url>` refuses it before it is queued. The story goes to a later edition; its first attempt still counts (`moved` in studio/benchmarks/milestone-v2.json).
- Check: engine/test_validation_gate.py.

## E-558 · 2026-12-26 · The cover's own date asked for a fact again
- Symptom: midday-2026-12-26-v6: the desk listed "26 December" on slide 1, called it right, and the post was refused for a figure without a fact.
- Cause: E-551 knew the whole label ("24 December · Evening"), not the day alone.
- Rule: the post's own day on slide 1, which the desk calls right, needs no fact. Another day, another slide or a wrong day still does.
- Check: engine/test_own_facts.py.
## E-564 · 2026-12-26 · The review's finished words were refused, because a date told twice on one slide had to vanish
- Symptom: midday-2026-12-25-v2, reader 2 of 5. The review wrote finished words for slides 2 to 6; code refused those for 2 and 6. The writer model's slide 2 then lost its start date and kept the jargon.
- Cause: a repeat inside one slide was handled like a repeat across two, so the date had to go altogether. A picture order that never says "picture" went to the writer. "Sebi proposed …" counted as a cause, and "the next 1,000 companies" as slide 2's 1,000.
- Rule: a figure told twice on one slide keeps one telling. An order to swap what only the picture shows goes to the picture. An announcement without a purpose is background. "The next 1,000" is another group. Five market terms get plain words in the glossary.
- Measured: all five rewrites print with no writer call. Whether the reader would pass the post is unknown.
- Check: engine/test_desk_words_kept.py.

## E-571 · 2026-12-26 · The editor's own link was refused, because it came out after the midday edition's hour

- Symptom: midday-2026-12-26-v8 (gold loan relief, 17:55 IST) and midday-2026-12-26-v9 (India-EU trade, 16:05 IST) stop at the facts stage. The build says "the editor's link could not be read".
- Cause: `edition_clock.too_new` refuses every article later than the edition's hour (15:29 IST, or 12:30 in a build on a later day). That is right for feeds, prices and closes. On a Saturday there is no session that the editor's own story could run ahead of.
- Rule: the editor's own link may be later than the edition's hour when the market is shut that day or the edition stands after the close, and the article came out on the post's own day. A pre-market post and a midday post on a trading day stay as strict as before. Feeds, prices and closes keep the edition's hour. A stop gives the real reason.
- Measured: both links are read, built on 26 or 27 December, with no model call. Whether the two posts pass the rest of the build is unknown.
- Check: engine/test_edition_clock.py, engine/test_edition_flow.py.

## E-572 · 2026-12-26 · The date label on a cover stopped a post that the desk had passed

- Symptom: midday-2026-12-26-v6 (Jakson Powergen) came back with reader 4 of 5, desk PASS and one small reader question, whose new line the review had written. The build still stopped: "26 December has no confirmed fact".
- Cause: code writes "26 December · Midday" on the cover. E-551 let that whole label pass. The review listed the date alone. A finding that nobody owns also kept the review's new line from being printed in the same build.
- Rule: the post's own day on slide 1 needs no fact when the cover's own words do not say it. A date in the cover's headline or dek, another date, and a date on another slide still need one.
- Measured: rehearsed on the saved build, the next request prints the new line and finishes with one short review. A stand-in gave that review's answer, so the real one is unknown.
- Check: engine/test_own_facts.py.

## E-573 · 2026-12-26 · The gold loan story's right facts, words and cover headlines were refused in a free trial

- Symptom: with the actual article of midday-2026-12-26-v8 and stand-in answers, two right facts were dropped ("The RBI has not committed to introducing any of these changes so far"), "No change is promised yet" counted as a promise, 11 of 17 natural headlines told "no event" ("RBI weighs relief for gold loan lenders"), and "a sharp fall in gold prices" failed "Voice not copied" after every picture was bought. The planner was told that "margin" means profit.
- Cause: the checks knew steps that were taken, not steps that are weighed, asked for or refused. "Slower" was read as a company, and the letters in "IIFL Finance" as an abbreviation. A fixed market phrase counted as a newspaper's own words.
- Rule: a sentence that denies a thing is matched whole against a sentence that denies it too. Weighing, asking, proposing and suspending are events. Letters inside a company's name need no words. Eight lender's terms get plain words in the glossary.
- Measured on saved posts: 381 facts, 114 cover headlines and 109 posts keep their results, apart from three findings on company names that go. Whether live answers use these wordings is unknown.
- Check: engine/test_gold_loan_facts.py, engine/test_gold_loan_words.py.

## E-574 · 2026-12-26 · A bought clip broke the cover's road barrier and dropped it over the headline

- Symptom: midday-2026-12-25-v2 was told to lift its striped boom a few degrees. The $0.045 clip broke the bar; its pieces passed behind 34 % of the words (18 % is allowed) in every cut, and the post fell back to a still cover.
- Cause: code moved soft things only, so a rigid bar that needs one small turn on its post always went to a bought clip.
- Rule: a road barrier named first in the action lifts from the cover's own pixels. Code finds the striped bar and the end its post holds, turns it straight, covers what is above and closes the strip below. Refused when only a part of the bar is found, the post's end is unclear, or the bar would rise behind the words; then a clip is bought as before.
- Measured on the saved cover, in rehearsal: poster.py passes it, peak 7.7 %, mean 4.6 %, 0 % of the words covered. Of three saved barrier covers it lifts this one and refuses two, which keep their bought clip.
- Check: engine/test_barrier_boom.py.

## E-575 · 2026-12-26 · Words corrected in a saved post were not drawn, and the review's old words replaced them

- Symptom: slides 2 and 6 of midday-2026-12-25-v2 were corrected by hand after its review. In rehearsal the next request took the slide pictures from before the correction, saw "nothing changed" there, let the old findings stand and printed the review's own old words over the corrected ones. evening-2026-12-24-v4 slide 7 the same.
- Cause: the render stage sets the pages again only when the page builder changed or code itself fixed a line. A correction by a person or another thread was invisible to it.
- Rule: a slide's picture carries a record of the page it was taken of (build/.set.json). When carousel.json would make another page now, the render stage runs, whatever the request names, and the slide is set again, free; slides nobody touched keep the picture their review passed. The review's findings on it then belong to words that are gone. Posts set before this record behave as before.
- Check: engine/test_reworded_slides.py.

## E-576 · 2026-12-26 · The review was told three close posts while the rule asked about up to five

- Symptom: evening-2026-12-21-v5 measured close to four posts. The fourth, its closest, was never named to the reviewer, and the rule then refused the answer for it. The Sebi rehearsal (midday-2026-12-25-v2, five close posts) stops the same way.
- Cause: the question was cut to the first three posts, in no order.
- Rule: every close post is named, the closest first. The sheet shows the closest three pairs; the others stand in the sheet of the last posts.
- Cost: about 25 words for each extra post, no larger picture.
- Check: engine/test_measured_pairs.py.

## E-577 · 2026-12-26 · The India-EU trade story's date, duty and comparison were refused in a free trial

- Symptom: with the actual article of midday-2026-12-26-v9 and synthetic answers, "provisional application around summer 2027" was read as an unsure figure, so the story's one date could not be printed. "Import duty is a tax on goods entering a country" did not count as an explanation. A slide that printed 144 beside India's 102 was told that the comparison was missing.
- Cause: the status check read "provisional" in rows that code had already marked OK. The glossary knew one phrase for import duty and gave the writer none. The comparison is also written into the fact, and its figure was then taken off the list.
- Rule: a row of our own fact pack is not lowered by its own words; a note outside those rows still lowers it. Import duty, customs duty, duty-free and free trade agreement get plain words. The comparison's own figure on the slide counts.
- Measured on saved posts: no other of 36 fact packs changes, and three slides are no longer sent back for a comparison they print. No paid build has shown it.
- Check: engine/test_trade_deal_words.py.

## E-559 · 2026-12-26 · Two words over the limit stopped a post after three calls
- Symptom: evening-2026-12-26-v2 slide 7 had 40 words of 38. Three calls did not bring it under, and code found nothing to cut: one body sentence with the figure, and a planned second line.
- Cause: `slide_build.shorten` could take a date off the front of the second line, not a side clause ("After December's gold price fall, …").
- Rule: when nothing else fits, the second line's opening side clause goes, if it holds no figure and no limiting word and at least seven words are left. Every other check must still pass.
- Check: engine/test_side_clause.py.
## E-578 · 2026-12-26 · Three bodies were too long under a planned second line that left no room

- Symptom: evening-2026-12-26-v2 stopped at its slide words with every slide but the last story slide finished. That slide had 40 words of 38.
- Cause: its planned heading and dek took 24 of the 38 words. The writer was told to keep both and to fit the body in 14 words. Three answers had 22, 28 and 16. Code opened such a dek only above a list (E-442), and every later attempt met the same locked dek.
- Rule: a slide refused twice for its length alone, under a locked dek that leaves the body under 18 words, has its dek asked for again in the last correction, at the length that leaves 18. The next attempt starts that way when the last answers saved for the slide were refused for length. The body is offered the room the shorter dek gives. The heading stays, and any other fault leaves the dek locked. No request is added.
- Measured: on the saved post, one request for one slide, and a dek written by hand for the test passes. No paid answer has shown it.
- Check: engine/test_closing_dek_room.py.

## E-580 · 2026-12-27 · A bought clip lifted a floating bangle out of the water, and the cover stayed still

- Symptom: evening-2026-12-26-v2 asked for a gold bangle that "rocks gently a few degrees where it floats". The bought clip raised it out of the water and bent it. The post finished with a still cover, as needs-repair.
- Cause: code moved cloth, plants, springs and a barrier's bar only. A rigid thing that floats went to a bought clip, although the water around it is soft and can give way.
- Rule: when the first thing in the action floats and rocks, bobs or tilts, code turns it a few degrees whole, with everything it holds, dips it a little, and lets the water within a seventh of the picture give way. Refused when it runs out of the picture, something else stands beside it, it lies behind the words, or the water between would crease; then a clip is bought as before. A refused bought clip gets this one free try before the still. "loop" asked for by name after such a refusal takes the free loop too: the refused clip fitted its plate and action, so it was used again.
- Measured on the saved cover: 7.3 % of the picture moves at the peak, in every frame. Of two saved covers with such an action it moves this one and refuses the other, where two boats run out of the picture.
- Check: engine/test_afloat.py.

## E-581 · 2026-12-27 · A stray piece in a bought picture could not be painted out

- Symptom: midday-2026-12-25-v2's cover picture has a second, short striped piece under the barrier. When code lifted the bar, the review read the piece as "left behind" and refused the loop; the desk asked for it to go from slide 3 too. The cleaned slide picture was then refused as no verified source.
- Cause: a bought slide picture is known by its hash alone, so the house rule for marks and stray objects (clean a copy, keep the original) had no way through.
- Rule: a cleaned picture is a verified source when its record says what was painted out and the picture as it was bought stands beside it as `<name>-bought.png`. Without either it is refused as before. A picture is cleaned before its loop is made, never after.
- Check: engine/test_retouched_picture.py.
## E-579 · 2026-12-27 · A rehearsal stopped on a finding that a hand edit had answered
- Symptom: evening-2026-12-26-v3, slides 1, 2 and 6 rewritten after the review. The free rehearsal saw only slide 1 as changed and stopped on slide 6's old finding.
- Cause: `rehearse.same_machine` renders the post once to give the saved look this container's file hashes. It rendered the edited slides, so they counted as the ones the look had seen.
- Rule: that render uses the files as they stood at the last saved look; the edits come back before the first stage.
- Check: engine/test_rehearse_redo.py.

## E-582 · The review's finished line was refused and the line its reader could not follow stayed · 2026-12-27
- Symptom: evening-2026-12-24-v4 slide 7. The review wrote a new headline, dek and body; the first two were printed, the body was not, and the build stopped at the review on "next year (one year ahead) has no confirmed fact".
- Cause: three. The body named the level its own headline prints ("fell below 4%" under "cost under 4% extra") and was refused for the figure. The old body was then left as settled, although it was the very line the reader had asked about. The refused figure was looked for with the review's own note in brackets and against the old headline, because the review calls that field "headline".
- Rule: a crossed level that the headline or dek of the same answer prints is told as "that level". A field whose new words are refused is settled by its old line only when no finding names that line. A refused figure is read without the review's bracketed note, and against all the lines the review wrote.
- Check: engine/test_that_level.py.

## E-583 · A word was used on slide 2 and explained on slide 6 · 2026-12-27
- Symptom: evening-2026-12-26-v3 finished with score 4 and one reader question: "service subsectors" stands on slide 2 and only slide 6 says what a subsector is. evening-2026-12-26-v2 met the same question about a lender's "capital".
- Cause: the check for unexplained words knows the glossary's terms and abbreviations only, and never asked whether the post explains a word later. Once slide 2 explained it too, the reader named the repeat on slide 6.
- Rule: a sentence that only says what a common word means belongs on the first body slide that uses the word. Code moves it there before anything is drawn; a sentence told elsewhere makes room, never a figure or a condition. A later slide with nothing else to say gets a new line in the writer's next round. Where it does not fit, the writer is asked. The cover may use the word.
- Check: engine/test_meaning_first.py; clear_copy.late_meanings, meaning_first.

## E-584 · A second striped piece under the barrier was left behind when the bar rose · 2026-12-27
- Symptom: midday-2026-12-25-v2's free loop lifted the bar, and the review read a short striped piece near the post as a broken part.
- Cause: the piece was painted in the bought picture. The code that finds the bar (E-574) measured the bar and never looked beside it.
- Rule: rows along the bar are read on both sides of it. The bar's own two stripe colours side by side, over one place in three rows, are a second piece: the lift is refused and says to paint the piece out first (E-581 keeps the cleaned picture verified). A post in one of the colours is none.
- Check: engine/test_barrier_boom.py, on the cover as bought and as cleaned.
## E-585 · 2026-12-27 · A free cover movement that had passed was thrown away with the next redo
- Symptom: evening-2026-12-26-v2, cover words changed after the review passed the bangle's free loop. The free rehearsal of "render,loop" put the refused bought clip back and ended with a still cover.
- Cause: `still_cover.forget` clears the old state when a new loop is asked for. It kept the free loop only when refusals were noted, and a passed loop has none.
- Rule: a cover on its free loop stays on it, as long as code can still move the subject.
- Check: engine/test_afloat.py.

## E-586 · 2026-12-27 · A cover with new words was compared with its old picture
- Symptom: evening-2026-12-26-v2: the cover's words were edited, and both loops failed "the loop must open on the finished poster" (difference 15). Two smaller edits (Jakson, India-EU) passed under the limit and left an old poster.png behind.
- Cause: the loop draws the page as it is now and compares it with poster.png, which only `poster.py render` draws.
- Rule: `poster.py loop` draws the poster again first when a line it was drawn with is no longer on its page.
- Check: engine/test_old_words.py.

## E-593 · 2026-12-27 · A headline told an estimate and a proposal as settled
- Symptom: two paid builds stopped in one night. evening-2026-12-26-v2, slide 7: "RBI weighs gold loan relief as retail credit growth slows", where Jefferies says it could. midday-2026-12-25-v2, slides 2 and 5: "Sebi sets start date…", "Sebi gives newly listed companies a later start", where Sebi proposed it.
- Cause: `claims.forecast` looked only for a printed figure, and one hedge word anywhere on the slide cleared all of it.
- Rule: a headline answers for itself, part by part: a "weighs" about something else or a "sees" in the body does not clear it. Its subject and move are matched with the clause of the fact that carries the doubt; a part the fact is sure of passes. Code words it where it can ("may slow", "proposes"), with no call.
- "predictable" is no prediction, and "its proposed IPO" in a fact does not forbid the IPO's size in a headline.
- Measured on 1,799 saved slide versions of 110 posts since 5 December: 5 headlines named, all five told as settled what the fact does not; no certified post is named.
- Check: engine/test_unsettled_headline.py.

## E-587 · 2026-12-27 · A cover's repair was told "# words (≤ #)"
- Symptom: evening-2026-12-26-v2: the review asked for a clearer second line on the cover. Both answers had one sentence over 16 words, both were refused, and the finished post ended needs-repair.
- Cause: `repair_round.cover_patch` compares faults with their figures blanked out, and handed that blanked text to the second try. The third, short try knew "too many words on the slide" but not "a long dek sentence".
- Rule: a refusal is told with its real figures, and a sentence that is too long gets the short try as well.
- Check: engine/test_repair_round.py.

## E-588 · 2026-12-27 · A repaired cover line was called "still the old words"
- Symptom: evening-2026-12-26-v2: the desk asked to replace the cover's second line. All three answers set the desk's own new line, all three were refused as "the dek still has the old words", and the finished post ended needs-repair with the new line already on its cover.
- Cause: `repair_round.untouched` compared slide 1 of carousel.json, which gets the cover's words only when the cover is drawn again.
- Rule: a cover answer is compared with the cover's own option (`words_now`).
- Check: engine/test_repair_round.py.

## E-591 · 2026-12-27 · One build bought four looks at the same slide, each with a new question
- Symptom: evening-2026-12-24-v4 stopped at slide 7 again after four paid looks in one build (38,086 tokens).
- Cause: after the second look, `second_due` allowed another one whenever the count of open points fell. Look two left three findings, look three one, so the fourth was bought. The count is no progress when each look asks something new about the same slide.
- Rule: a slide that two looks of one build have blocked gets a third only when the second scored 4 or 5 and left one point; no slide gets a fourth. The words the review wrote stay saved, and the next request prints them first. A look at another slide goes ahead as before.
- Measured on 14 saved builds with three or more looks: `one point at a passing score` ended in a finished post in 3 of 5, the rest in 1 of 9, a fourth look in 0 of 5.
- A fact a newcomer has not followed in several wordings is the fault, not the words: the slide takes another fact of the post's pack.
- Check: engine/test_repair_round.py (`test_a_slide_two_looks_have_blocked…`, `test_a_fourth_look…`, `test_a_new_request_gives…`).

## E-589 · 2026-12-27 · A picture refused as too alike was bought again with the refused scene in its order
- Symptom: midday-2026-12-25-v2, slides 5 and 7: four new pictures in two builds, all refused again. The bell stood beside the nameplate that should replace it, the office building behind the slip box.
- Cause: the refusal was added behind the whole old order. And the last two pictures never reached the slides: the review's new last line broke "Follow slide", no slide was blamed for it, and the whole round went back.
- Rule: when the review names another scene, that scene is the order; only the way it is photographed, its place and what no picture may show are kept. No other scene named, or one that recent posts show or this post was refused for: nothing is bought. "Follow slide" blames the last slide alone.
- Check: engine/test_other_scene.py.

## E-594 · 2026-12-27 · Four finished builds were called worse because another post was being redrawn
- Symptom: the recovery card of 27 December, 05:09 IST, marked four builds worse and 15 posts finishing where the one before had 18. Two of them, replayed on the same engine code three hours later, finish.
- Cause: a replay kept the list of posts of its day (E-446) but read their slides and their row of elements as they are today. evening-2026-12-26-v2 was between two redraws when the card was made. The scratch copy also left out the pictures of older neighbours, so an old build was compared with fewer posts than on its day.
- Rule: the posts before a build are laid as that build's commit has them: finished slides, words, palette and elements.
- Any change of the card at this commit is a correction of the replay, never recovery.
- Check: engine/test_replay_of_its_day.py (`replay_history.neighbours`).
## E-592 · 2026-12-27 · Two growth rates for one thing on two slides
- Symptom: evening-2026-12-26-v2: the cover said gold loan growth slowed to about 67%, slide 2 that the gold loan book grew 61%. They are another month and another count. The pair stood in the paid looks of five builds; three of them asked about it.
- Cause: nothing compared what two growth figures count. Both facts are true, so no check on facts could see it.
- Rule: the planner is told, before it chooses, which confirmed facts give the growth of one thing twice: tell one growth, the other its size or share. The plan's own lines and the words call get the pair as a hint. It is advice, never a stop. A forecast, a share, a level, a price move, another company and a part of the company are no pair, nor are two lines that each say when and for whom.
- Check: engine/test_two_rates.py.

## E-595 · 2026-12-27 · No saved link was read by the news Action
- Symptom: the news Action failed on 26 and 27 December; the links it had read were never saved.
- Cause: news/inbox/evening-2026-12-08 has a file name ("article-lead.md") among its leads. `article.read_leads` asked for it as a web page, and the error ended the run before anything was committed.
- Rule: a lead that is no link is named and passed over; one bad entry never stops the others.
- Check: engine/test_article_leads.py.

## E-602 · 2026-12-27 · A replay that broke on a full disk was called a worse build
- Symptom: two recovery cards of 27 December (09:39 and 10:33 IST) lost one and two builds to "no scratch copy: unable to write new index file", and two of the three were listed as worse.
- Cause: three copies of the studio run side by side on GitHub's machine. Each copy grew by 100 to 130 MB with the neighbours' pictures (E-594). A full disk is the likely cause; the log does not say how much was left.
- Rule: the workflow first removes the tool sets it never uses and prints the room left. A broken replay is listed as broken, never as worse.
- Check: engine/test_replay_history.py.
## E-606 · 2026-12-27 · A cover's words stood on a leaf at the picture's edge
- Symptom: evening-2026-12-27-v2 stopped at its cover options: "to $700.87 billion by 18 December." was below 4.5:1. The pictures were already bought.
- Cause: the inks are chosen for the whole block. A small dark piece of art under its first letters is averaged away, and the page's own tile check saw it only after the purchase.
- Rule: code measures the words tile by tile, as the check does. Label, headline and second line move in together, at most 84 px; when no step clears them, the block gets its plate.
- Check: engine/test_cover_words_clear.py. Of 76 saved cover options two change, both by a step to the side.

## E-607 · 2026-12-27 · A three-line headline passed the plan and was too tall on the page
- Symptom: evening-2026-12-27-v7 stopped at its cover options: the headline took more than 32% of the cover's height (449 px, limit 432).
- Cause: the fit counted lines times size. The page adds the room above and below the letters of the last line.
- Rule: `cover_build.set_height` gives the height as the page sets it, and the fit uses it.
- Check: engine/test_cover_words_clear.py.

## E-608 · 2026-12-27 · Three answers and no slide: a repeated headline, a quarter-point in digits, a second line too long
- Symptom: evening-2026-12-27-v6 stopped at its slides after three DeepSeek calls. Slide 5 told the headline's 3% again, slide 7 had 52 words for 38 and wrote 0.25 where its fact says "a quarter-point".
- Cause: a sentence that only repeats the headline was kept whenever its figure could not be cut out of it. The plan's own body was a last resort, but never with the plan's own second line, because one name in it still had to be explained.
- Rule: in a paragraph of three sentences or more, the one whose only figure stands in the headline goes, unless the next sentence points back to it. A quarter-point stays in words. The plan's own second line and body together replace answers that stay too long; the bracket for "Federal Reserve" is written by code. Answers already paid for are judged this way first on a restart.
- Check: engine/test_slide_settled.py (the post's own saved answers).

## E-609 · 2026-12-27 · A palm trunk stood under the cover's wordmark
- Symptom: the free rehearsal of evening-2026-12-27-v2 stopped at its render: "The Rupee Magazine" read 1.8:1 over the trunk at the upper left.
- Cause: the wordmark has one place. When no ink reads there the picture goes down (E-519), which a trunk that runs off the top does not allow.
- Rule: when no approved ink reads at the upper left and one reads well in the middle of the header band, the cover's wordmark stands in the middle. Every other slide keeps its place.
- Check: engine/test_wordmark_centre.py.
## E-597 · 2026-12-27 · A plan was refused because three true facts had been thrown away
- Symptom: evening-2026-12-27-v3 stopped at its plan after two calls to the planner (22,031 tokens): "slide 5 says slide 4 again". Its record date, its one-year rise and its 52-week low were missing from the confirmed facts, so two slides had to share one.
- Cause: the title began "Stock split: …", so "stock" was taken for the article's own matter, as gold is in a gold story, and "the stock has surged 40%" was no longer the company's. And a day that was moved is told in two sentences, the new day in one and the old one in the next; the check wanted both in one.
- Rule: stock, share, scrip, company and firm are never a matter apart from the company. A moved day may stand in two neighbouring sentences when one tells the new day as moved to and the other the old one as the earlier one; swapped, changed or denied days are still refused.
- Measured on the 406 saved facts of 45 posts: these three change and nothing else.
- Check: engine/test_moved_day.py.

## E-599 · 2026-12-27 · Three paid answers were thrown away because none was right as a whole
- Symptom: evening-2026-12-27-v6 stopped at its slide words. Slide 5 said its figure twice in every answer; slide 7 was too long and gave "0.25", which its fact does not print.
- Cause: each answer was judged only whole. A good dek stood in one and a good body in another.
- Rule: before a post stops, code puts the slide together from whole sentences the answers and the plan already hold. The heading stays, a locked dek too; a sentence that points at one that went, or loses a "not" or "may", is no choice; every check has to pass.
- Check: engine/test_fresh_five.py.

## E-600 · 2026-12-27 · Sub-headings glued to the next sentence cost a post its facts
- Symptom: evening-2026-12-27-v4 lost three of ten true facts (TCS, HCL Technologies, ONGC), and its slides told about dividends without the figures. Reader score 2.
- Cause: the page came as "TCSTCS shares closed …" and "share price trendShares of HCLTech …". The figure belonged to a name nobody has. 66 of 173 saved articles have such places.
- Rule: a sub-heading is let go of the sentence behind it where both halves are words the article prints alone. "HCLTech" and "HCL Technologies" are one name when the article prints both. "Whereas" is no name.
- Measured on the 430 saved facts of 48 posts: six change, all from lost to confirmed.
- Check: engine/test_fresh_five.py.

## E-601 · 2026-12-27 · The cover director was never told what the review refuses as seen before
- Symptom: evening-2026-12-27-v4: the bought cover was refused for "dateline plate over a headline stacked at the cover's foot", which was on the list of resting elements before the cover was ordered.
- Cause: the director's prompt read that list from fresh-brief.md, which no step writes any more, so it said "none". The printed brief gave numbers in place of names.
- Rule: the prompt names the resting elements itself, from the same list the review uses.
- Check: engine/test_fresh_five.py.

## E-604 · 2026-12-27 · A slide said "That range" and had no range
- Symptom: the first review of evening-2026-12-27-v4 read twelve unclear lines and gave 2 of 5. "That range is the amount each share received" stood on a slide without a range; "a refiner" was a company the reader had not met; "shows this next" spoke of the post.
- Cause: the writer had printed the range. Our own shortening took that sentence out, for being the longest way to the word limit, and left the one that points at it. The other lines came from the plan's lead-on lines. "Finished session" was our own prompt's wording.
- Rule: a shortening takes the sentence with the slide's only figure last, and never one that the next sentence points at. A body sentence that points at nothing goes when another is left; "a refiner" becomes the company of the next slide when that slide calls it so. What code can't settle is a hint to the writer, never a stop.
- Measured on 1,799 saved slide versions of 110 posts: none is named, so the fault is rare and the check raises no false alarm there.
- Check: engine/test_points_at_nothing.py.

## E-603 · 2026-12-27 · A plan stopped on faults that were none
- Symptom: evening-2026-12-27-v3 stopped after two planner calls (20,151 tokens) with one fact on two slides while another had none.
- Cause: the step that gives such a slide the untold fact (E-515) was undone because the move left slide 2 without its group's name, a wording point the slide words call settles. The second call had been bought partly by two false faults: "₹3,225.70" for a fact that prints "₹3225.70", and "touched ₹4,160.25" because "touched" was held to own the 52 of "52-week high".
- Rule: a fact moves when all that is left is wording. A comma inside a number changes nothing. The number in "52-week" belongs to no word.
- Measured: with its two saved answers this plan now passes. Of the 45 saved plans no other gains or loses a pass.
- Check: engine/test_plan_false_faults.py.

## E-549 · 2026-12-27 · A headline said "keeps ₹30.6 of every ₹100" and left out "as operating profit"
- Symptom: the live reel flow-2026-12-27 (IRCTC). After depreciation, interest, tax and a one-off IRCTC kept ₹19.8. The label and the line under the headline said operating profit, so the desk passed it.
- Rule: a headline about profit names it, "operating profit" or "profit". One that doesn't is replaced by the code's own line, with no second call.
- Check: `title_problems` in engine/flow_build.py, test_title_checks.

## E-610 · 2026-12-27 · A finished post was stopped for its own date line
- Symptom: evening-2026-12-27-v2 had its reader at 5 and the desk's PASS; the look check stopped it for "dateline plate over a headline stacked at the cover's foot". Its date line has no plate and the headline is at the top.
- Cause: the reviewer named the look rightly. The engine merged "dateline and headline stacked at the cover's top" into an older look, because only the house's own furniture was in both names and the date line was not known as furniture.
- Rule: the cover's date line and the plate under its words belong to the house structure, like headline and second line. A look made of them alone never rests.
- Check: engine/test_second_round.py.

## E-611 · 2026-12-27 · A swinging hammock was refused as a shaking ground
- Symptom: the paid clip of evening-2026-12-27-v2 was refused: "a band of the picture is translated". Only the hammock with the tiger swings; both trunks and the ground stand still.
- Cause: the check asks whether one shift explains the band, and a subject almost as wide as the picture does that.
- Rule: a band that slides moves to its very edges. When the picture stands still at both sides, the subject moved, not the band.
- Check: engine/test_second_round.py. Of all saved clips only this one is judged otherwise; the nine others stay refused, the oil cover among them.

## E-612 · 2026-12-27 · A cover's second line one word too long ended the build
- Symptom: evening-2026-12-27-v6: Opus's first second line said what did not happen; its repair had 17 words in one sentence (limit 16) and no call was left.
- Rule: two whole clauses joined by "while", or by "and"/"but" before a named subject, are told as two sentences. A saved repair is laid on the answer it repaired and judged again before anything is asked.
- Check: engine/test_second_round.py.

## E-613 · 2026-12-27 · A list stayed under a paragraph and refused it twice more
- Symptom: slide 4 of evening-2026-12-27-v3 and -v4 stayed refused through two right corrections: "1.98% appears twice", "44 words".
- Cause: the first answer gave a list for a paragraph slide. It stood beside the corrected paragraph, and every check read both.
- Rule: a body goes into the field of the slide's block, and no other body stays.
- Check: engine/test_second_round.py (the posts' own saved answers).

## E-614 · 2026-12-27 · A headline one word too long kept good sentences out
- Symptom: evening-2026-12-27-v4 slide 4: the last answer was right but for a headline of 13 words (limit 12).
- Cause: whole sentences of the paid answers were put together only under the last headline. The plan's lines for another fact counted among them.
- Rule: a headline over its limit is tightened, or replaced by a shorter one from the answers that keeps its "at least" or "up to". Lines the plan wrote for another fact are not used. A restart puts the paid answers together this way before it asks.
- Check: engine/test_second_round.py.

## E-615 · 2026-12-27 · A follow line right under a photo was "not found on the render"
- Symptom: the free rehearsal of evening-2026-12-27-v3 stopped at its render although slide 3 prints its follow line, two bold rows close under the photo.
- Cause: both readings, of the page and of its lower half, took the two rows for a part of the photo.
- Rule: the foot of the slide is read once more alone, as one block of text, before the line is called missing.
- Check: engine/test_second_round.py.

## E-616 · 2026-12-29 · A post stopped on two words, and a place nobody had tied to the news passed
- Symptom: evening-2026-12-29-v2 ended at its slide words. Slide 5's planned second line had 18 words where 16 fit; three paid rewrites had 20, 20 and 24. Slide 2 said buyers in West Asia pay more, "a full year after volumes held flat": no fact says who pays more, and flat volumes are this year's forecast. Two HTTP 500 answers were in no receipt.
- Cause: the free cuts drop clauses or whole periods, or do nothing. Every word check reads words, not what a line ties together. The relay wrote its count only when tokens came back.
- Rule: code shortens the planner's own line first and keeps every figure, period, hedge, direction, basis and source (switch 34_spare_words). A body line may tie a place, or a finished past, only to what one fact says of it; the plan's own line takes its place when that one is sound (35_fact_ties). A failed request is counted beside the billed ones. The planner names two facts a reader would not expect together and the story's own things (36_story_surprise). All three switches are off.
- Check: engine/test_sentence_and_ties.py.

## E-617 · 2026-12-29 · The Codex login died a second time, and nobody was told before a build needed it
- Symptom: a build's Codex renewed the login, RM_SECRETS_TOKEN was missing, the renewed login was thrown away with the machine and the stored one was spent (also on 14 December).
- Cause: Codex renews only when the access has ended or is refused, so it was always a long build that did it, never the small usage job. The missing token was a warning inside a green step. The usage workflow cancelled its own running job on a second Refresh, which could lose a login just renewed. A save was not read back, not retried, and would have covered a login a person had stored meanwhile. The saving token has an end date nobody watched.
- Rule: the usage job renews the login four days before it ends, only when it can be saved; a save is tried three times and read back, never over a newer login; states and dates (never values) go to the usage page and the readiness report, the saving token's own end three weeks early. RM_APP_ID and RM_APP_KEY (a GitHub App with Secrets: read and write on this repository alone) take the place of a token that ends.
- Check: engine/test_codex_login.py, engine/test_codex_auth.py.

## E-618 · 2026-12-29 · The first complete creative-trial post: the headline's box hid the idea of the cover
- Symptom: evening-2026-12-29-v2 passed every gate, but its headline box covered the eyelet and clipped corners of the giant price tag that is the cover's whole idea; the cover clip bought for it ($0.0446) failed for the same overlap. Slide 6 lost its bar comparison and got an ordinary warehouse picture.
- Cause: the cover order asked for empty room only when all words stand on one side; with a headline above and one line below it asked for none (27 of 80 saved cover options). Slide 6: "₹50,138 crore in the previous fiscal" was refused for the label "previous fiscal", because only "in previous fiscal" was understood.
- Rule: words at both ends reserve both ends and give the picture the middle; where that leaves under 34 % the build says so. "in the <period>" ties a figure as "in <period>" does; swapped years stay refused.
- Not fixed, known: nobody counts what a bought picture shows (eleven bowls for twelve ordered, a sail not shortened); a refused drawing falls back on the slide writer's own picture line.
- Check: engine/test_cover_room.py.

## E-619 · 2026-12-29 · Before the overnight trial: nobody checked a bought picture against its order, and a cover's box was final
- Symptom: evening-2026-12-29-v2 kept a picture with eleven bowls for twelve ordered and one whose sail was not shortened; the creative call's own CHECK lines reached nobody; a clip was bought for a cover whose words stood in a box; a refused drawing became a warehouse photo; two confirmed risks were left out.
- Cause: the picture's checklist existed (picture_orders.reviewer) and no review read it; the box fallback was accepted without asking for the picture once more; `drawn` slides that were refused went back to the slide writer's art line.
- Rule (each behind the post's own switch): the existing slide review reads each picture's checklist and the CHECK lines, and may order at most two corrected pictures; a chosen cover whose headline needs a box over drawn detail is bought once more, told where the words are, and the better one is kept; no clip is bought under a box; a refused drawing is a type page unless the creative call ordered a picture; no order counts above six, and no share is shown by a number of things.
- Check: engine/test_overnight_fixes.py.

## E-620 · 2026-12-29 · Overnight build 1 stopped at the creative call: an offered form no gate takes, and a repair refused for two sizes
- Symptom: evening-2026-12-29-v3, run 52578244496: option c came as a "headline" cover without a second line, which the creative brief of switch 30 offers and the cover gate refuses; the repair wrote the line at 40 px and set the claim to 100 px, and was refused whole for that. 38,084 tokens of Opus, no picture. A resumed run would have paid again: a kept answer was checked without its orders being turned into prompts.
- Also seen in the same answers: "told Parliament on 29 December" where the article of the 29th says "on Monday"; orchid ordered as "crimson" and lime as "yellow"; both covers ordered on option a's ground; the desk's own reader note printed as a sentence.
- Rule: a form is offered only when the gate takes it; label, dek and claim are set on the nearest step the type gate takes; a kept answer goes through the same code as a paid one; a day is the day it was said (engine/said_on.py); the review is told of lines code can see are wrong.
- Check: engine/test_overnight_fixes.py.

## E-621 · 2026-12-30 · Overnight build 1b stopped at the cover's render: 30 px under a headline where the gate asks 32
- Symptom: evening-2026-12-29-v3, run 52583153609: both covers bought and clear of any box, the line under the headline set 30 px below it; gate Spacing refused it.
- Also found by drawing the rest offline before paying: the bar "18 of 97" was refused (its fact says it as "18 of the 97 … do not …"); "no aircraft anywhere" and "in the top row" were dropped from the picture orders as no measure; an order with passengers ended in "No people"; a face came back magenta because the order said "colours only".
- Rule: 32 px under a headline; the part of a whole belongs to what the sentence says of it, never the whole; absence and place are measures; people keep natural skin and hair.
- Check: engine/test_overnight_fixes.py.

## E-622 · 2026-12-30 · Overnight build 1c stopped at the render: a drawn page ran into the follow line, and no repair could reach it
- Symptom: evening-2026-12-29-v3, run 52588455130: slide 3's two bars left no room for its paragraph, which overlapped the follow line by 20 px. Every repair came back with the same overlap.
- Cause: art_direction.pages drew the page again through compose.section, which hands back a page already standing in build/custom-<n>.html. So a repaired word or a corrected drawing never reached any page code draws. Second: a slide set again carries its own ground as chrome colour, and a short "approved" list from the creative call stopped the render although color_gate.py approves that ground.
- Rule: the old page goes before the new one is drawn (and comes back when it cannot be drawn); drawings on slide 3 and beside long words are lower; the grounds the colorist gave each slide are approved in the render too.
- Check: engine/test_overnight_fixes.py; the whole render of the parked post passes offline.

## E-623 · 2026-12-30 · Overnight build 1d: the review was right, and three of its corrections could not be made
- Symptom: evening-2026-12-29-v3, run 52593958478: reader 3 of 5. Slides 2, 4, 5 and 7 took the review's words; slides 1, 3 and 6 refused every answer.
- Causes: (1) bars of 97 and 18 were told to drop the 18 their own heading may not lose; (2) "UDAN 6.0" counted as a figure told twice; (3) the review repeats the desk's long note about the reader because it is asked to, one word over the limit; (4) "That is 18 of …" under a headline about money points at the money; (5) after a repair the drawn slide was set from its old page; (6) the review asked for the cover's character on slide 3, a rule the editor retired for this trial.
- Rule: the telling that is not a drawing goes; a version number is part of a name; the desk's note about the reader is never a sentence on a slide; things counted take "These are"; every repair path draws code-owned pages again before they are set.
- Check: engine/test_overnight_fixes.py; the saved post repaired offline with the review's own answer, no model asked, every gate but the pending review passes.

## E-624 · 2026-12-30 · Carousel 1 was certified, and its editor saw what the review had been told to look for and left unsaid
- Symptom: evening-2026-12-29-v3: slide 4 ordered with four empty seats of six and drawn with two of four; slide 6's runways read as tiles; the plan's own insight line printed nowhere; a clip of two moving arms bought and refused at 4.7 % of the frame.
- Rule: the review counts each picture in its answer ("pictures": saw, point kept or lost), and code turns a lost one into a correction within the limits; the plan's insight becomes the second line of its slide when nothing is refused for it; the creative call is told that arms alone move too little.
- Check: engine/test_overnight_fixes.py. Offline only until the next build.

## E-625 · 2026-12-30 · Codex's audit of carousel 1: a dropped "scheduled", slides that repeat the cover, a chart counted as a photo
- Symptom: "airports without service" where the fact says no scheduled flights; slides 1 to 3 tell the same two figures; the medium count read four photos and no chart; my own rule of the night before let "Revenue 6.0" pass as a name and would have written "These are 30 days".
- Rule: the review is told of a line that drops the word limiting its fact (scheduled, reported) and of a slide 2 or 3 that adds no figure to the cover; the planner is asked for a comparison or the mechanism there; a slide's medium is its order's own, a drawn slide is a chart; one post's approved colours never reach another; only an all-capitals scheme name and a single digit make a version number.
- Not done, with reason: no rule by moving area for cover clips. Of 73 saved clips 2 moved under 6 %, and 9 whose action names only hands or arms all moved more than 10 %: the rule would refuse good clips.
- Check: engine/test_overnight_fixes.py; no false alarm on 45 saved posts.

## E-626 · 2026-12-30 · A second plan call for a line the first plan already had, then a refusal for a body code itself had taken out
- Symptom: evening-2026-12-29-v4 stopped at its plan after two Sol calls. The first left out REHOOK 2 beside a BODY 3; the second gave slide 5's own closing line, and was refused for "bullets with 0 items" on that slide, whose body code had handed to the slide words call a moment before.
- Rule: a BODY 3 without REHOOK 2 takes the line the slide before it ends on (none: the planner is asked as before); a body handed to the slide words call stays handed over when the next answer is judged; the plan's form says REHOOK 2 is required with BODY 3.
- Check: engine/test_overnight_fixes.py; the saved first answer now passes with no second call.

## E-627 · 2026-12-30 · The director's cover was put aside for a box, and the insides told the other cover's story
- Symptom: evening-2026-12-29-v4 chose "One enormous old case" (a trunk as tall as a building, beside two small suitcases). Its 96 px headline touched the trunk, so a box was drawn over the examiner's head, and the pick then took the other cover (a shelf of files) while slides 3 and 6 stayed suitcases and trunk. The other cover's "315 older cases" was then refused as a number outside its fact, after seven pictures. Slide 2's body repeated its second line.
- Rule, only on a post of the trial switches: a cover headline may be 80 to 92 px when a full-size one would hide the picture (Archit, 28 December); the cover the insides were ordered for is never exchanged; a plain count on the cover brings its confirmed fact when two words of its sentence stand in that fact; a body line that repeats the second line gives way to the plan's own closing line.
- Check: engine/test_overnight_fixes.py; the saved cover drawn again offline without a box and the whole post drawn with no failed check but the pending review.

## E-628 · 2026-12-30 · A folder on a "striped band" was read as a bell, a queue and an airliner of other posts
- Symptom: evening-2026-12-29-v4 passed every check but "Sameness review": its reviewer found nothing resting, the engine named six elements of other posts. Their names end in "top band" or "photo band", a place on the slide, and the engine took that word for the shape "ribbon". And the group forced into a bullet ("For digital payment users, these FY26 cases involved ₹29 crore") left the reader asking whose money it was, twice.
- Rule: an element's defining shape is read with the same places taken out as its concepts (E-336); a list line of the review never opens with the group, its own thought is printed.
- Check: engine/test_overnight_fixes.py; the saved post's gate passes with its own answer, and its next repair prints the line with no model asked.

## E-629 · 2026-12-30 · A right picture that reads as a wrong one
- Symptom: evening-2026-12-29-v4 slide 6 shows two suitcases, the right one half again as tall. It draws the average reported case (₹5.4 crore against ₹3.8 crore, worked out from the slide's own figures); the slide prints only totals 14 % apart.
- Rule: when an order compares sizes for an average, a share or a "per" and the slide never says that word, the review is told and may print it.
- Check: engine/test_overnight_fixes.py. Offline only until the next build.

## E-630 · 2026-12-30 · The source's own limits never reached a slide
- Symptom: "do not represent actual losses" and "may not be comparable with earlier years" stood in the article of evening-2026-12-29-v4 and in no fact, so slides 2 and 5 could not carry them (Codex's second audit, point 1).
- Rule: code takes the sentences in which a source limits its own figures (at most four) to the planner and the review; tax collected is never told as the gain. Posts of switch 36 (plan) and 30 (review) only.
- Check: engine/test_overnight_fixes.py. Unproven until the next build.

## E-631 · 2026-12-30 · The 80 px exception covered every text on the cover
- Symptom: an 80 px context line beside a 96 px headline passed the ladder on a post of switch 32.
- Rule: the exception holds only while the largest text of the cover is itself under the ladder's heading size. Also: a thing cut off by its frame counts as missing in the picture review.
- Check: engine/test_overnight_fixes.py.

## E-632 · 2026-12-30 · "Could not be read" for an article published after the edition's cutoff
- Symptom: the tax story (published 29 Dec 22:25) asked for as the 29 December evening edition stopped before any purchase with "the editor's link could not be read". The cutoff was right, the edition name was mine and wrong.
- Rule: the stop gives the source's own reason. A late story belongs to the next edition.
- Check: engine/test_overnight_fixes.py.

## E-633 · 2026-12-30 · A plan refused for its own old question and for a row that said "above"
- Symptom: midday-2026-12-30-v2 stopped after two Sol calls. The second answer rewrote slide 1's question and the HOOK sentence kept the old one; slide 2 had a row "FY26 | Latest total above", read as "above" where the source says "under". The second call itself was bought partly for the filing dates E-630 had brought in.
- Rule: the hook follows slide 1; a row that only points to the headline goes and the other becomes the slide's line; the source's limits are told without their dates.
- Check: engine/test_overnight_fixes.py; the two saved answers replayed.

## E-634 · 2026-12-30 · "Union government" was no name a reader can check
- Symptom: midday-2026-12-30-v2 slide 7, "Union government receives requests to cut gains tax", refused by the planner's check and three slide-word answers: a name counts only when a capital stands mid-sentence somewhere in the post.
- Rule: a named arm of the state (Union government, a named ministry, Supreme Court, Parliament, the Centre) is a name. A bare "Government" is not.
- Check: engine/test_overnight_fixes.py.

## E-635 · 2026-12-30 · Three lines failed in two looks were taken for three versions of one line
- Symptom: midday-2026-12-30-v2 slide 3: the review wrote a clear dek and body, only the dek would have been printed; the body was held back as "3 versions of this line failed".
- Rule: a line is worn after three looks, not after three failed lines. Also: a keeper is a person, so an order with a lock-keeper no longer says "No people".
- Check: engine/test_overnight_fixes.py.

## E-636 · 2026-12-30 · A limit of the source would have been dropped to satisfy the reader
- Symptom: midday-2026-12-30-v2 slide 3: the line on the filing cutoff failed the reader three times, so the repair would have printed the slide without it, although the review had written it clearly.
- Rule: a body in which the review restates a limit the source puts on its own figures is printed, never given up as worn.
- Check: engine/test_overnight_fixes.py.

## E-637 · 2026-12-30 · An 80 px context line took the headline's exception
- Symptom: found by the third review: with the headline at 88 px, a context line at 80 px beside it still passed (E-631 looked only at the largest size).
- Rule: the exception from the type ladder belongs to the largest cover text alone. Switched off, nothing changes.
- Check: engine/test_overnight_fixes.py.

## E-638 · 2026-12-30 · Three posts of one night were never compared with each other
- Symptom: slide 2 of evening-2026-12-29-v4 and slide 5 of midday-2026-12-30-v2 stand at 0.98 (limit 0.86), all four trial covers have a pink to lilac ground, and every check passed.
- Cause: a trial starts from main, where no earlier trial is recorded. Second cause, for the feed as well: a post with a moving cover has no 01.png, and the comparison then dropped slide 2 in its place.
- Rule: a trial's machine gets the earlier trials laid out where the checks look (studio/benchmarks/creative-trial/memory.py); nothing of it is committed, so the feed never sees a trial. The creative call reads
  the last winning covers in words and holds both options against them. Bars that stand as a recent page's bars do are set upright or under their words (switch 31). What could not be compared is said.
- Check: engine/test_trial_memory.py.

## E-639 · 2026-12-30 · Four trial posts looked like one: pale ground, one object in the middle, a picture band
- Symptom: 28 bought pictures of four trials are staged miniatures on a pastel ground, 19 of 24 inner slides are a picture band above or below one block of words, and one saved bust stood in three shortlists of six.
- Cause: code wrote the look. picture_orders.text added "Colours only … on a plain, even <pale> ground" and "whole … inside the frame" to every order; the brief's example palettes were pale (196 of 208 inner grounds of the last 26 posts
  have L ≥ 85); compose.py had two arrangements; 36 of 126 saved artworks went in as whole phone screenshots; the shortlist ranked by subject words alone; a saved artwork could reach only cover option a.
- Rule: with switch 37_open_direction code adds to an order only what the order says; the six references are six ways of making a picture and are cut to the artwork; a technique is borrowed with the place where it will be seen, or not at all;
  a slide's page is chosen for what it has to do (engine/open_pages.py); a refused chart gets a page its own words fill, never a blank. No list of styles, no quota, no rotation: what the last posts did is told as a measured fact.
- Check: engine/test_open_direction.py, engine/test_artwork_shortlist.py. Alike is measured by engine/likeness.py (engine/test_likeness.py): a recolour or another prop in the same scene is no new design.

## E-640 · 2026-12-30 · A cover's soft panel took a pale brand tint over a deep picture
- Symptom: switch 32 put a lilac veil over a dark cover, and a coloured word lost its contrast on the panel chosen after it.
- Cause: the veil's colour was the nearest approved token by role, and the coloured word was checked before the panel was final.
- Rule: a veil takes the picture's own hue (black and white allowed), a panel stays an approved token and never plain black or white, and the coloured word is measured again on the final ground.
- Check: engine/test_cover_place.py.

## E-641 · 2026-12-30 · Trillion beside crore, a cutoff without its date, a one-year rule without its shares
- Symptom: midday-2026-12-30-v2 set ₹1.81 trillion beside ₹18,561 crore (a tenfold rise nobody can see), said "stopped years before recent years' counts" where the source gives 31 May 2021 and 30 November 2026, and told a rule for listed shares as a rule for every sale.
- Rule (switch 33): rupees of one post stand in one measure (₹1 trillion = ₹1 lakh crore), only when its confirmed facts mix them, with the source's words kept in `as_written`; a sentence in which the source limits its figures by a date is a fact of its own;
  a holding period of one year names the shares or funds it covers. A chart of periods runs from the earliest on the left (switch 37). A cover whose picture fills the page is not measured against the palette's first ground, only against its picture.
- Check: engine/test_source_notes.py, engine/test_open_direction.py.

## E-642 · 2026-12-30 · A page of figures on slide 3 stopped the build before the render
- Symptom: the offline rehearsals of the tax and banking posts both ended at "slide 3 has no `art`": the gate asks what stands behind slide 3's words, and a page code draws orders no picture.
- Rule: with switch 37 a drawn slide 3 records that code draws its own figures or words as the page.
- Check: engine/test_open_direction.py; found by engine/rehearse.py before any purchase.

## E-643 · 2026-12-30 · A deep palette made the closing slide unreadable and one ground was refused after the purchases
- Symptom: rehearsal of evening-2026-12-29-v4 with deep grounds: slide 8's follow line stood at 1.0:1, and slide 2's oxblood ground was refused by "No earth / noir" at the render.
- Cause: carousel.py drew the closing slide on the cover's ground in the post's ink, which read only while every palette was pale; slide_fields.safe_ground swapped a refused ground only for one as dark.
- Rule (switch 37): the closing slide takes the ground and an ink that reads from its own plan; a refused ground takes the nearest approved one that passes, before any picture is bought.
- Check: engine/test_open_direction.py; found by engine/rehearse.py, nothing was bought.

## E-644 · 2026-12-30 · A drawn comparison was refused for printing the figure it compares with
- Symptom: rehearsal of midday-2026-12-30-v2: slide 2 tells ₹1.81 lakh crore, slide 3 draws it as the second bar beside ₹18,561 crore, and "a figure has one home" stopped the render.
- Rule: a drawn scale's own labels are left out of that count when one of its figures stands on no other slide. The slide's sentences and headline are held to the rule as before.
- Check: engine/test_open_direction.py; found by engine/rehearse.py, nothing was bought.

## E-645 · 2026-12-30 · Four of eighteen trial starts built nothing
- Symptom: a wrong edition name, a request taken for one that had finished, one held back for the 07:00 edition, and finished slides not carried to the new machine.
- Rule: `python3 studio/benchmarks/creative-trial/build.py check` says before a start whether it would be refused, doubled, held back or run without its parked post.
- Check: engine/test_trial_preflight.py.

## E-646 · 2026-12-30 · A new layout was shown with words the approved slide did not have
- Symptom: Codex's review of the offline before/after grids found covers without "Crisil Ratings' forecast", "Reported in FY26" and the 18-of-97 line, and inner lines that differed. The covers' stand-in answers had no second line; the inner lines came from a parked copy older than the last repair.
- Rule (switch 37): a page the engine sets is refused when a word of its slide is missing, torn or added; a cover on the planned cover's figure keeps whose forecast it is, that it was reported and its period: the plan's second line comes back, or the option is a fault. Before/after examples start from the final approved words and list each correction.
- Check: engine/word_parity.py, engine/test_word_parity.py.

## E-647 · 2026-12-30 · The same place came back under another name
- Symptom: two photographed covers with their thing above and words at the foot left, and two giant figures at 0.83 in place, were "different" because medium, view or edges differed.
- Rule: likeness.py names what returns (words in one part of the cover, one page form, busy and calm parts at 0.80 and up) beside its verdict, whatever the picture is called. With switch 37 a drawn page or a tall picture that returns to a recent post's place is set another way when a free one stands apart; nothing is rotated otherwise.
- Check: engine/test_likeness.py.

## E-648 · 2026-12-30 · A restored second line brought the black box back
- Symptom: with "Crisil Ratings' forecast for this fiscal" under it, the rose basmati cover needed more than a 60 % wash and fell to a black panel.
- Rule (switch 32): the last step before a panel is the picture falling off to dark or pale over its whole width towards the edge the words stand at.
- Check: engine/test_cover_place.py.

## E-649 · 2026-12-30 · A trial stopped in its first second, before its tools were installed
- Symptom: run 52773669547 ended at `build.py setup` with "No module named 'PIL'": laying out the earlier trials (E-638) opens their slides, and that step stood before the installation. Nothing was bought. It was noticed 27 minutes later, at the next planned look.
- Rule: a trial starts from studio/benchmarks/creative-trial/start-workflow.yml, where the tools come first; the first look at a started run comes within five minutes.
- Check: engine/test_trial_workflow.py.

## E-650 · 2026-12-30 · A finished trial was refused because earlier trials counted as published posts
- Symptom: evening-2026-12-30-v2, eight slides rendered, stopped at "Artwork 60/40": 40 % of the last ten posts. Four trials laid out for the comparison (E-638) had pushed four feed posts out of the window; without them the share is 80 %.
- Rule: a trial laid out for comparison carries its own finished test request, so every count of the feed leaves it out and every comparison still sees it.
- Check: engine/test_close_trial.py.

## E-651 · 2026-12-30 · "From 24.9% to 62%" could not be drawn
- Symptom: slide 2 was ordered as an exact scale of the stake now and under the proposal. The proof refused it because one sentence holds both figures, and the slide fell back to one giant figure.
- Rule: "<thing> from A to B" ties A to the label that names the thing and B to the label that says proposed, new, planned or later. The wrong end is refused.
- Check: engine/test_close_trial.py.

## E-652 · 2026-12-30 · A gradient under the words washed out what the picture was about
- Symptom: slide 6's three violet and two aqua chairs, the whole point of its order, were veiled to pale yellow. The words' depth was guessed at 60 px a line and came out 184 px too deep.
- Rule (switch 37): the depth is counted at the sizes the page prints; a gradient that takes more than 30 % of what is drawn is not used, and the slide takes another page.
- Check: engine/test_close_trial.py.

## E-653 · 2026-12-30 · A slide's own soft type colour counted as unapproved
- Symptom: the free rehearsal of evening-2026-12-30-v2's continuation stopped at render: slide 2, set again as a scale, took the colorist's `type_soft` #E3D6F5 for its footer, and carousel.py read only `ground` and `accent` of a slide's colours (E-622).
- Rule: ground, accent and type colours the colorist wrote for a slide are approved, as color_gate.py already reads them.
- Check: engine/test_close_trial.py; found by engine/rehearse.py, nothing was bought.

## E-654 · 2026-12-30 · Half marigold over violet printed a brown bar
- Symptom: the scale of evening-2026-12-30-v2 showed today's stake as a muddy brown block, a colour nobody chose and the editor removed on 1 December.
- Rule (switch 37): where accent over ground mixes to a brown, the quieter bar takes the slide's ink over the ground.
- Check: engine/test_close_trial.py.

## E-655 · 2026-12-30 · The review saw that a picture had lost its point, and nothing drew it again
- Symptom: slide 3 of evening-2026-12-30-v2 was ordered with one post touching a rule and one just short of it. Both touch. The review wrote "mismatch, lost", but its three places for fixes held words, one of them for the same slide, so the picture stayed.
- Rule (switch 30): a lost picture becomes a fix beside the word fixes, within one corrected picture a slide and two a post.
- Check: engine/test_close_trial.py.

## E-656 · 2026-12-30 · A line the reader could not follow stayed because it was quoted in part
- Symptom: the desk replaced "but the market had its own price" on slide 2; the new line repeated the headline's 62%, was left out silently, and the old line stood.
- Rule: a quoted part of four words or more marks the whole line as asked about, so leaving it there never settles it.
- Check: engine/test_close_trial.py.

## E-657 · 2026-12-30 · The one relation a picture was about was left out of its order
- Symptom: Opus ordered slide 3 of evening-2026-12-30-v2 with "The right post is slightly shorter and does not touch it". Code kept only counted relations and left it out as "not a measure", so the picture model was never told, and both posts touch. This is the cause behind E-655.
- Rule (switch 30): a relation the eye can settle (touching or not, a gap, taller than, open, empty, above, below) stays in the order and is what the review holds the picture to.
- Check: engine/test_close_trial.py.

## E-658 · 2026-12-30 · One refused cover line took two good repairs with it
- Symptom: run 52793895604 wrote a clearer slide 5, bought slide 3's new picture (right this time) and wrote "SMBC will pay ₹22.1 a share" on the cover. The render's fact check refused that line before drawing anything, the round read only "no audit.txt" and put everything back.
- Rule: a cover line is held to its facts when it is written, so the writer is told why and answers again; a refused cover goes back alone; the reason of a refused render is passed on; the desk's advice for an unclear line reaches the writer.
- Check: engine/test_close_trial.py.

## E-659 · 2026-12-30 · The strip cut away the bar two posts were measured against
- Symptom: slide 3's new picture showed the gap exactly as ordered, but the low strip was cut at the quiet middle: two posts under nothing, and the review called the point lost.
- Rule (orders of switch 30 only): when an order speaks of a touch, a gap or a height against a line, the cut keeps the picture's one full-width line inside, a quarter to seven tenths down the box.
- Check: engine/test_close_trial.py.

## E-660 · 2026-12-30 · A trial's running total left out the runs that were parked straight after they ended
- Symptom: evening-2026-12-30-v2 used 159,487 tokens over five runs; the tool said 132,492 over three. The total counts runs that have a request file, and `build.py park` skipped the newest one.
- Rule: every request of the post is parked, so the limit is checked against all of its runs.
- Check: engine/test_trial_workflow.py.

## E-661 · 2026-12-30 · A deal told without the approvals it still needs
- Symptom: Yes Bank's article says "The latest transaction will require regulatory and shareholder approvals". No slide of evening-2026-12-30-v2 says it, and the reader and the desk passed over it. The rule for this exists, but "increase its stake" and "to own 62% stake" were no deal to it, and "the board approved" would have counted as the missing approval.
- Rule (every post): a raised stake, an amalgamation and an open offer are deals; a board's own approval does not answer what is still needed; the short line reads "The deal still needs regulatory and shareholder approvals."
- Check: engine/test_close_trial.py.

## E-662 · 2026-12-30 · One line on approvals would have excused seven sure ones
- Symptom: evening-2026-12-30-v2 said "SMBC will buy", "is set to receive" and "will have a nominee majority" of a deal that regulators and shareholders had still to clear. E-661 asks for one sentence about that; with it added, every sure line would have passed. "₹53,180 crore" stood without the article's "up to", one sum was told in rupees and again in dollars, and the cover's two prices were told again on slide 3.
- Rule (switch 38_deal_words, off, needs 36): each sentence about a pending deal is read by itself, on the cover too; code turns "will" into "would" where that is safe, else the writer is told; a figure the article caps keeps "up to"; figures, sums and points told twice go back to the writer and stop nothing. A repair is held to the same.
- Check: engine/test_deal_words.py.

## E-663 · 2026-12-30 · A list's empty air was kept and its words shrank
- Symptom: slide 3's second line stood at 24 px and its list at 28 px while each list line had 112 px of air: the browser's own paragraph margin was added to the house padding.
- Rule (open pages, switch 37): that margin goes, the padding gives way before the type, the second line never goes under 28 px, and short list lines grow into free room up to 34 px while the picture keeps 250 px.
- Check: engine/test_deal_words.py.

## E-664 · 2026-12-30 · Three of five chairs said 60 %
- Symptom: the fact says nominees are "the majority". The order asked for three violet chairs of five, and that is a number nobody gave.
- Rule (switch 38): a split that can be counted needs its numbers in the fact; else the order says "most", and the row runs out of the frame.
- Check: engine/test_deal_words.py.

## E-665 · 2026-12-30 · Two repairs were carried over by hand between trial runs
- Symptom: after E-655 and E-659 the lost finding and the new crop were put into the saved state by a script of mine, not by the engine.
- Rule: a picture bought again is ordered from the saved creative answer as today's code reads it; a lost picture is cut again first, and only bought when the cut does not move; the second look carries the first look's lost pictures. Played again from the untouched saved answers by studio/benchmarks/creative-trial/replay_repairs.py.
- Check: engine/test_deal_words.py.

## E-666 · 2026-12-31 · A cover's idea was bought before anybody asked whether it belongs to this story
- Symptom: the Yes Bank cover (a hand just under a bar) is true and strong, and would serve every near miss. 59 of 62 past covers gave themselves 5 of 5 on the three-second test, two of them rated wrong or sent back.
- Rule (switch 39, off, observing only): the creative call scores its own two ideas with evidence and one round of self-criticism; code adds the scores up, lowers those without evidence and records the decision before a purchase. Switch 40 (off) would refuse a purchase: NOT to be used, at the proposed limits it refuses all 13 covers with a good verdict.
- Check: engine/test_cover_assess.py; studio/benchmarks/creative-trial/cover_scores.py (35 past stories).

## E-667 · 2026-12-31 · A figure lost the word it stands on
- Symptom: "net worth, assets minus debts, to rise" for a pro forma net worth; "shareholders could sell up to 26%" for a limit on the whole offer.
- Rule (switch 38): pro forma, provisional or annualised stays with its sum; net worth is after all liabilities; an offer's ceiling is told as everybody's together.
- Check: engine/test_deal_words.py.

## E-668 · 2026-12-31 · Saved facts were widened by hand for a draft
- Symptom: three facts of the reworded Yes Bank post had sentences added by a script of mine; one of them, a stake of 71.42%, does not follow from 62% and 26% and no second source was found.
- Rule (switch 38): code adds the article's own sentence as a fact of its own, or a difference worked out from one fact; a stake its parts do not explain is held back.
- Check: engine/test_deal_words.py.

## E-669 · 2026-12-31 · A trial's ceiling was read after the money had gone
- Symptom: creative-trial/build.py compared finished receipts with $0.60 a post after a whole run. A run could cross it, an unanswered request was not counted, and the night's earlier trial was unknown to it.
- Rule: on a trial machine (studio/spend-guard.json, never committed) every picture, clip, DeepSeek, Claude and Sol request is approved at its full price before it leaves, against the lesser of the trial's and the night's money, the post's tokens and the last paid hour. What nobody answered stays at its full price. The book travels with the post to the next machine. A lost limits file is a refusal.
- Check: engine/test_spend_guard.py.

## E-670 · 2026-12-31 · The clip's safety check slept with the score's switch
- Symptom: cover_assess.clip_refused did nothing unless switch 40 (refusing by score, off) was on, so a clip could be bought for a still nobody had approved.
- Rule (switch 39): no clip is asked for unless this very still passed, moving adds something named and is safe. Both callers and the purchase itself ask. The post then goes on with its still cover, told as such. Only code's free movement stays possible.
- Check: engine/test_spend_guard.py; engine/test_cover_assess.py.

## E-671 · 2026-12-31 · The spending book of a trial could be begun again
- Symptom (Codex, before cycle 2): the book was opened with a+, so a lost one came back empty. Receipts know nothing of a request nobody answered, so its price was gone.
- Rule: a book is begun once, for a post without receipts, folder or parked copy. Its rows are chained and its end is kept beside it and printed in the run's public log; a book that is deleted, empty, cut short, changed or an older copy sends nothing. build.py park asks for that printed line, and resume checks the parked copy again.
- Check: engine/test_spend_guard.py (ten kinds of damage, at the picture purchase, at the Claude launcher, at park and at resume).

## E-672 · 2026-12-31 · A model call was approved at what such calls used to cost
- Symptom (Codex): at 139,000 used, 30,000 set aside for Opus and 32,000 used breaks 170,000. Seen with the program itself: Claude Code asks up to four times when an answer is cut at its length, 32,000 each, inside one launch.
- Rule: on a trial machine Claude Code's requests go through engine/claude_gate.py on the same machine. Each one is approved at an upper bound (bytes of text, pictures by size, max_tokens lowered to what is left) or not sent. DeepSeek counts bytes too. Codex can't be bounded on its login, so it is asked nothing: the plan goes to Sonnet by the allowed fallback. A Claude run is cut at 15 minutes and does not start with fewer than 17 left.
- Check: engine/test_spend_guard.py (Codex's case at 139,000, side by side, repeats, broken answers, and the real program against a stand-in provider).

## E-673 · 2026-12-31 · The check on the cover answer refused a size its own brief offered
- Symptom: the brief of switch 32 says a headline may be 80 to 96 px, the preflight and the audit take 80, and cover_quality.ladder did not. The insurance trial's repair set 80 px, was refused, and the run stopped after 46,302 Opus tokens.
- Rule: every check of a cover's sizes reads the same smallest size, art_direction.least_headline. A saved answer that now passes is used again without a call.
- Check: engine/test_overnight_fixes.py.

## E-674 · 2026-12-31 · A first run without a clip had to show a clip
- Symptom (free rehearsal of the insurance trial, before its pictures were bought): the cover stayed still by rule, and the loop stage then failed for want of loop.mp4. The Yes Bank rehearsals passed only because an older clip lay on disk.
- Rule: the clip is no required output while the post itself says why its cover does not move. Every other missing output still fails.
- Check: engine/test_still_cover.py.

## E-675 · 2026-12-31 · A row name wrapped to a fourth line on the build machine, after the pictures were bought
- Symptom (insurance trial, slide 6): both row names ended in "share of pending motor claims". Three lines in the local browser, four on the build machine: gate "Paragraphs" stopped the post.
- Rule: a measure that ends every row name and stands in the heading is told once, in the heading. "The report says" becomes "suggests" where the article only has it suggesting. A line that announces a difference without its figure, and words where a row's figure belongs, go to the writer.
- Not covered: text that fits by a hair on one machine can still wrap on another.
- Check: engine/test_deal_words.py.

## E-676 · 2026-12-31 · A page-filling picture was ordered for a table
- Symptom (slide 5): the tall picture was bought, the page refused it ("a table needs an even ground"), and a strip of it showed neither the helmet nor what it was for.
- Rule: a slide with a table never orders that page; its picture is ordered wide. Check: engine/test_open_direction.py.

## E-677 · 2026-12-31 · The cut took away what the picture's order said must stay visible
- Symptom (slide 2): the strip that runs past the sheet lost its end, which was the point.
- Rule: the coloured thing an order says must be visible stays in the box, and its end does when the order says it ends or runs past something. Check: engine/test_compose.py.

## E-678 · 2026-12-31 · Text that fits by a hair wraps on another machine
- Rule: while a page is set, every body text is measured in a box 2 % narrower, on the machine that renders it; past three lines its type gets smaller (24 px at least), then the figures beside it. Eight font and resolution pairs are tested.
- Check: engine/test_insurance_trial.py.

## E-679 · 2026-12-31 · A tall picture lost half of what it showed in a band; an exact count no fact gave came back wrong
- Rule: a page-filling picture whose words do not read goes beside its words (the rail) before it is cut to a band. The rail keeps the part with the most drawn in it. The cut follows the largest thing in the ordered colour, never a second one. A count of five or more that is in no fact is ordered as "several".
- Not covered: code can't see a wrong count or a comparison the wrong way round in a photograph. Each relation goes to the review word for word.
- Check: engine/test_insurance_trial.py.

## E-680 · 2026-12-31 · "Paid" for a claims ratio, a share without its condition, a reserve told as money not yet received
- Rule: these three stop a render and go to the writer with the reason (switch 38). The third was in a line written by hand for the demonstration.
- Check: engine/test_insurance_trial.py.

## E-681 · 2026-12-31 · Hands over tied papers came again two trials later
- Cause: the creative brief told only of earlier covers. Rule: it also tells what earlier inner pictures showed. No picture is refused for it.
- Check: engine/test_insurance_trial.py.

## E-682 · 2026-12-31 · The slot kept for a scheduled post was only checked by whoever started a trial
- Rule: build.py asks on the build machine as well: before setup, before a resume, at the start of the loop and before every further run. In a slot it ends before anything is written or asked of a provider.
- Check: engine/test_spend_guard.py.

## E-683 · 2026-12-31 · One "has not been paid" anywhere in the sources excused every reserve of the post
- Also: a percentage with two meanings was read by the first, "these" passed with nothing above it to point at, a real payment beside a ratio was refused, a row's third cell was never read.
- Rule: a line is held against its own slide's article and, there, the sentence it is about. Check: engine/test_story_line.py.

## E-684 · 2026-12-31 · "Third-party" was said on one slide and dropped on three with the same money
- Rule: an article's narrow word ("known as third-party claims") stays on every slide whose figure it narrows and never stands beside a figure about all of them. Code puts it in, and gives shares their "These claims'", where nothing else breaks. Check: engine/test_story_line.py.

## E-685 · 2026-12-31 · "The last full count" and "fewer pending" had no source; the report was named on slide 3
- Rule: a month of another year carries its year, counted back from the article's date; "last" needs an article that says so; resolved is not fewer left; slide 2 names the report. Check: engine/test_story_line.py.

## E-686 · 2026-12-31 · The oldest claims came fifth and the plan's "Watch pending claims" was lost by the slide words
- Rule: under a cover that is one sum, the slides that split it come first, moved by code in the accepted plan. The plan's closing line comes back when the slide words drop it. Check: engine/test_story_line.py.

## E-687 · 2026-12-31 · The brief listed earlier pictures and not that hands stood in five of five
- Rule: what three or more of the last posts showed is named, and so is a post without a record. Told, never refused. Check: engine/test_story_line.py.

## E-688 · 2026-12-31 · A figure lost its year, its owner's report and its base, and passed
- Symptom: "State-run insurers' motor claims reached 110.3% of premium" printed without FY26 beside a row for FY22; "Private insurers, around 74%" gave no year; neither said that the base was all motor claims.
- Cause: the scope and source checks were hints to the writer, never a hold, and the plan's own rows came back after the last code pass. Nothing compared a figure's year or group with the article's.
- Rule: a figure keeps its year, measure, group and source through row fallback, reorder and rewrite. Code puts back what the article gives; what doesn't fit holds the post. A swapped year or group is never repaired, only held. Check: engine/test_story_line.py.

## E-689 · 2026-12-31 · A month took its year from the first article
- Cause: `dated` used the first article's date for every slide and accepted the month and year of any other matter.
- Rule: a date is read from the facts and articles its own slide stands on, against the sentence that shares its day or its substance. Printed, inferred (counted back from that article's own date) and elsewhere are told apart; a year nobody gives is refused. Check: engine/test_story_line.py.

## E-690 · 2026-12-31 · The last two slides said one thing twice
- Rule: "Watch pending claims …" stands beside the last known count from the cover, and the follow slide ends on the plan's own finding, never on the closing point again. Check: engine/test_story_line.py.

## E-691 · 2026-12-31 · A tall picture under a small table lost half of what it showed
- Rule: two or three short rows stand beside a tall picture; a larger table keeps the page's width and the picture its band. Check: engine/test_story_line.py.

## E-692 · 2026-12-31 · A copied count lost its fact, and a year of another matter passed as evidence
- Symptom: "The count at March-end …" was copied from the cover to slide 7, whose own fact says nothing of March; its year could not be traced. A year the article prints only of another matter was listed and let through.
- Rule: a line code copies carries the fact and source it came from (`carried`). A printed year is held unless its own fact or that fact's sentence in its own article gives it; an unrelated financial year proves nothing. The cover is traced and held too. Check: engine/test_story_line.py.

## E-693 · 2026-12-31 · The last slide joined two figures that count different things
- Symptom: "Private insurers keep more per claim, yet state-run insurers' claims exceed premium." set money put aside for third-party claims beside a ratio of all motor claims, with no year; "keep more" reads as profit.
- Rule: a line that joins them names both groups of claims and the year, on every slide and on the end card, or tells one of them. The plan's finding is checked before it is put back; if it fails, the oldest part of the sum stands there. Check: engine/test_story_line.py.

## E-694 · 2026-12-31 · A right figure told as another kind of truth
- Symptom: tried on saved stories nobody had tuned for, 17 of 19 damaged lines passed: a planned merger told as done, a regulator's approval nobody gave, frauds reported in a year told as frauds that happened in it, tax collected told as gains made, a forecast told as fact.
- Cause: the checks compared figures, years and groups, never what the article says the figure or the act IS.
- Rule: every line is held against the sentences of its own articles that print the same figure or tell the same act. Check: engine/status_words.py, engine/test_status_words.py, with two frozen sets of pairs in studio/benchmarks/creative-trial/evidence/generalisation.

## E-695 · 2026-12-31 · A comparison split over headline and second line passed
- Cause: the check of E-693 read one sentence at a time, and looked for the reserve language in every article of the post.
- Rule: the comparison is read over the whole slide (headline, second line, sentences, rows) against that slide's own articles. Two statements that nothing sets against each other stay free. A copied line keeps its fact through a new wording; the end card's takeaway carries one too. Check: engine/test_status_words.py.

## E-696 · 2026-12-31 · Right, and not worth reading
- Symptom: "to check later motor claim counts", "ratio stayed there"; about four in ten saved single-story posts end on a line that says nothing of what to look for next.
- Rule: accuracy holds a post, worth never does. The planner settles question, surprise, explanation and counterpoint; the writer is told once of a slide that adds nothing and an ending without a signal; code puts right the two wordings, also after a fallback. No set form is asked for. Check: engine/worth.py, engine/test_worth.py.

## E-697 · 2026-12-31 · The cut took away what the men were carrying
- Rule: where the picture's order says that something is carried and the ground is plain, the cut keeps its top edge. Check: engine/compose.py high_end, engine/test_picture_crop.py.

## E-698 · 2026-12-31 · A balance excused a repayment nobody reported
- Symptom: "Reliance cleared ₹8,800 crore" passed, because the article gives the same amount as the size of the debt; the repayment is only expected. The miss stood in the tests as a known exception.
- Rule: a sum told as repaid, spent, raised, bought, sold, built, lent or paid out needs a sentence of the article that tells that same act as finished, by the same company, of the same thing and period. Every sentence with the amount is asked, in any order; a balance neither proves nor excuses. No proof, no line. Check: engine/status_words.py of_moves, engine/test_status_words.py.

## E-699 · 2026-12-31 · Any year on the slide dated the ratio
- Cause: the comparison check looked for a year anywhere on the slide, so the reserves' year or another row's stood in for the ratio's.
- Rule: the year stands in the ratio's own clause or row, or in a label the whole comparison shares, with one period. A year the article does not give this ratio for, or one in which it was below 100% under "exceeded", is held. Check: engine/story_line.py ratio_years, engine/test_status_words.py.

## E-700 · 2026-12-31 · A confirmed repayment let through a planned source of the money
- Symptom: "Reliance cleared ₹8,800 crore of debt with the Jio IPO money" passed once the article said that the debt was cleared, although the IPO was only planned to pay for it.
- Cause: the check asked if the act was done and never with what.
- Rule: what an act was done with, through or because of stands only where the same finished act says so. A plan, another source or a bare mention ("before the IPO") is no proof; the act alone stays tellable. Check: engine/status_words.py linked, engine/test_status_words.py.

## E-701 · 2026-12-31 · One group's 110.3% hid the other's 74%, and Q1 FY26 passed as Q2 FY26
- Cause: ratios were pooled by year, and any shared piece of a date counted as the same period.
- Rule: a ratio is read for its group and its year, in both directions; a line that names no group is held where the groups differ. Quarter, month and year are each held against their own kind. Check: engine/story_line.py misread, engine/status_words.py same_time, engine/test_story_line.py, engine/test_status_words.py.

## E-702 · 2026-12-31 · A denied source of money, and any quarter beside "this financial year"
- Cause: the whole sentence after an act was searched for the source, so "a bank loan, not the Jio IPO" named the IPO; and a relative year switched the period check off.
- Rule: the source counts only when that sentence affirms it for the same act, not when it denies it, plans it or gives it to another purpose. A relative year is counted from the article's date and the quarter beside it still counts. Check: engine/status_words.py funded, dated, engine/test_status_words.py with pairs17.py.

## E-703 · 2026-12-31 · The plan's fallback line named a receiver no source gives, under a headline that was out of date
- Symptom: "The money went to its banks." was accepted after three refusals, although the article only tells the repayment; "Reliance may clear its debt" stood over "Reliance cleared ₹8,800 crore of debt".
- Cause: the word checks read acts, sums and periods, never who got the money; a line about the future was never held against what the article tells as done; the finished slide was not read once more before it was called done.
- Rule: who got the money stands in the article beside that act (a bank is a creditor, a creditor need not be a bank). A headline may not expect what the article tells as done. A faulty locked headline stops before a writer is asked; the finished slide is read whole after every retry, new order and fallback, and held for review if it says more. Check: engine/status_words.py of_receivers, of_overtaken; engine/deal_words.py plan_faults, unproven; engine/slide_build.py plan; engine/test_status_words.py, engine/test_slide_build.py.

## E-704 · 2026-12-31 · Who confirmed a payment was taken for who got it
- Symptom: "The money went to its banks." passed because the article said "Its bankers have confirmed the payment".
- Cause: any mention of the role beside the act counted as proof, and the test pair carried the same wrong label.
- Rule: the article must link the receiver to that same payment: paid to, repaid, loans of, received, received by. Confirming, processing, arranging or advising is no receipt, nor is a payment still to come or another sum. Money and shares are read apart. Check: engine/status_words.py receivers, of_receivers; engine/test_status_words.py.

## E-705 · 2026-12-31 · Investors who received shares were told as receiving the money
- Symptom: "Institutional investors received the money, ₹2,500 crore." could pass on an article that only gives them the shares.
- Cause: the match for "received" ended at the verb, so what was received was lost and one receipt proved both.
- Rule: the first thing named after the act (shares, or money) is bound to its receiver, active and passive; a line about money needs a receipt of money and one about shares a receipt of shares. When the article does not name the thing, it proves neither. Check: engine/status_words.py thing, passed, receivers, of_receivers; engine/test_status_words.py with slides20.py.

## E-706 · 2027-01-01 · A trial that starts in a new year would have lost its receipts at the second machine
- Symptom: found before a start, nothing lost: build.py parked and searched only studio/model-usage/2026-12.json.
- Cause: the month was written into the code; production writes one receipt book a month.
- Rule: every receipt book there is read, parked and put back. Check: studio/benchmarks/creative-trial/build.py books, engine/test_spend_guard.py.

## E-707 · 2027-01-01 · A slide printed "44.9%</br>"
- Symptom: midday-2027-01-01-v2, slide 2: a tag from the planner's table stood in the value.
- Cause: nothing between the planner and the page took markup out of a slide's words.
- Rule: words that come in or are already saved lose HTML tags; "< 5%" stays. Check: slide_build.untagged and no_tags (preflight.fix), engine/test_first_paid_test.py.

## E-708 · 2027-01-01 · The last line of three slides only said the second line again
- Symptom: slides 4, 6 and 7 of the same post; slide 6 left out that the deadline had been moved twice before, although its fact says so, and slide 4 never explained its tea and refrigerator.
- Cause: the writer had its two tries, then the repeat was reported and printed; the fact's two Decembers could not be printed either, because the year check wants one year for one month.
- Rule: code puts in the fact's untold part, else what the picture shows, else the second line's own last sentence; every word rule must let it stand. A month with two years in one fact keeps the year that follows the same words there. Check: deal_words.once, story_line.months_told, engine/test_first_paid_test.py.

## E-709 · 2027-01-01 · A tall picture was cut where the grass was busiest, and the follow line ran over it
- Symptom: slide 3: the two lorries were cut off; "Follow The Rupee Magazine…" crossed from the words onto the picture.
- Cause: the crop looked for drawn detail, which brushwork has everywhere; the follow line knew nothing of the words' column.
- Rule: where detail is everywhere, the crop looks for what stands out from its own row; the follow line keeps to the column. Check: open_pages.across and rail, engine/test_first_paid_test.py.

## E-710 · 2027-01-01 · A picture that fills the slide had pegs and string under the magazine's name
- Symptom: slide 7 stopped the build at "Header band clear in art" (3.0% against 1.8%), after every picture was paid for.
- Cause: the page was set without measuring what the picture has in the top 124 px.
- Rule: such a picture starts under the header, on the approved colour nearest its own top; a calm one still fills the slide. Check: open_pages.head_ink and bleed, engine/test_first_paid_test.py.

## E-711 · 2027-01-01 · Pegs across a whole picture stood beside the words as three pegs
- Symptom: slide 7 after its second picture: the steps outlined with string were cut to a narrow strip that showed a post and a line; the reviewer said the point was lost.
- Cause: a picture that cannot fill the slide always went to the rail, which keeps a tall thing whole and cuts a wide one; the band was cut at its middle.
- Rule: what stands on the picture's ground is measured; where the rail loses more than a third of it and a band much less, it goes in a band cut round it. Check: open_pages.band_is_kinder and down, art_direction.pages, engine/test_first_paid_test.py.

## E-712 · 2027-01-01 · Two shares added up to 76.3% on slide 2, and slide 5 gave the same two as 76.81%
- Symptom: a reader meets one thing with two values. The cover said "The 30% UPI limit", which reads as a limit on what a person may pay.
- Cause: the article gives the joint share without a month; nobody compared it with the parts. The page also broke a name ("Google. Pay with 31.4%"), so the first version of the check, tested on a cleaned text, missed the real article.
- Rule: an undated joint share is left out where its dated parts are told; code adds the parts up with their month. A limit on a share says a share of what, is never a reader's own limit, and is not broken before its date. Check: engine/share_words.py, engine/test_share_words.py. Switch 38.

## E-713 · 2027-01-01 · The cover headline said who gets a year and not what for
- Symptom: "PhonePe and Google Pay get one more year". The plan wrote one headline, so nothing could be chosen.
- Rule: the plan gives three; code takes the first one that is whole (what for, no label, no empty phrase) and passes every check the first had to pass. No taste score: a tried one agreed with 2 of the editor's 10 choices. Check: engine/headline.py, engine/test_headline_and_ending.py. Switch 38.

## E-714 · 2027-01-01 · The last slide only promised to tell more
- Symptom: "Learn how that plan may touch the UPI apps you use." 35 of 44 saved posts end on such a line, and 19 have a slide that tells the cover's news again. The article's other side (experts who call the cap not feasible) never reached the plan.
- Cause: the planner was asked for what the reader gets next; only sentences with figures became facts.
- Rule: the plan names what is still open and the last slide says it; a headline that repeats the cover is written new by the call that writes the slide; the other side is shown to the plan as somebody's view. Check: engine/worth.py, engine/test_headline_and_ending.py. Switch 38.

## E-715 · 2027-01-01 · A post about two apps everybody knows showed lorries, sockets and a roof
- Symptom: the UPI carousel had eight unrelated grounds and no slide on which a reader could see PhonePe or Google Pay.
- Cause: "no logos" is right for an image model and was read as a rule for the whole post; only the subject held the slides together.
- Rule: the story's own companies appear as their real marks (file, page, publisher and checksum kept), one colour for one company, at most three grounds; a mark is never redrawn or sent to a model, never on the end card, and a missing one is logged and said in type. The artist may write an exception. Check: engine/marks.py, engine/test_told_pages.py. Switch 42.

## E-716 · 2027-01-01 · A roof for a cap and pegs for stages taught nothing
- Symptom: slides 6 and 7 bought pictures for a word association; each had a good reason in its order, which the reader never sees.
- Cause: every inner slide had a picture to fill, and the review was given the order's own reason.
- Rule: first what the slide has to make plain. Exact relations are drawn from the facts; a picture is ordered only when a thing seen in it is in the slide's words or its fact, and the reason is never read. Otherwise no order is sent, on a retry neither. Known loss: a sound metaphor whose thing no line names (a thermometer for inflation) is not ordered inside; covers are not touched by this rule. Check: engine/told_pages.py, engine/test_told_pages.py. Switch 41.

## E-717 · 2027-01-01 · An earlier share was called a peak
- Symptom: the repair of a joint share wrote "down from a peak of" for the largest figure of the sentence, whatever that figure was (found by Codex as a risk; the saved article does say peak).
- Cause: every percentage of a sentence was kept as one list, without what each one is.
- Rule: a figure is a peak only where the article calls it one, for the same companies, the same measure and not after the shares it is read beside; else the dated sum stands alone. Check: engine/share_words.py `peak`, engine/test_share_words.py. Switch 38.

## E-718 · 2027-01-01 · A safe headline won because it came first
- Symptom: of three options the first one without a fault ran; better ones never competed.
- Cause: code can only refuse, and it was also asked to choose.
- Rule: the planner ranks its own options, each with the line under it, in the answer it gives anyway; code takes the best-ranked pair that passes every check and keeps the safe one when none does. Check: engine/headline.py, engine/test_headline_and_ending.py. Switch 38.

## E-719 · 2027-01-01 · A picture that explains nothing could still be bought by another road
- Symptom: the page decision held on the first build; a saved order, an incomplete order, the plan's own picture or a retry could still reach the image model with an empty metaphor.
- Cause: the question was asked where orders are written, not where money is spent, and a saved answer was used again after the slide's words, facts or order had changed.
- Rule: one question (`told_pages.may_buy`) right before the only slide purchase, whoever asks; a saved decision carries a mark of what it was judged by and is judged anew when that changes; a refused picture's order is cleared and a factual page stands. Check: engine/test_told_pages.py (purchase spies: slides 6 and 7 on six routes, twice, zero orders; slide 4 still bought). Switch 41.

## E-720 · 2027-01-01 · The post spent its last reading on another try of its words
- Symptom: with 30,213 tokens left a writer's try took 3,235; the finished slides then needed a reading priced at 59,186 (real ones took about 20,000) and ended unread.
- Cause: nobody kept room for the review, and a byte counted as a token prices plain words about three times too high.
- Rule: a trial's limits may keep `reading` tokens that only the reader may use; with `count: true` the provider counts a request that bytes alone would refuse, and a missing or odd count refuses as before. Both are off unless the limits file says so. Check: engine/test_spend_guard.py.

## E-721 · 2027-01-01 · A fraction in words had nobody checking it
- Symptom: "three in four", "a third" passed every figure check, right or wrong; they make the clearest covers, so more of them will come.
- Cause: the checks read digits.
- Rule: a fraction in words needs a figure of the article near it (a share, two shares added for a pair, two amounts), or the article's own words. Check: engine/share_words.py `untold`, engine/test_share_words.py. Switch 38. Tried beside it and thrown out: two new wordings of the headline brief, which a blind reader liked no better than the old one (4 to 6 and 4 to 5 on twenty stories; studio/benchmarks/creative-trial/evidence/headline-briefs).

## E-722 · 2027-01-01 · Two gates refused what the new direction asks for
- Symptom: a cover on the real PhonePe and Google Pay marks failed "Artwork 60/40" (take a saved picture instead); a post whose pages code draws failed "Fresh build" at 0.41 beside another post.
- Cause: the share rule knew only saved pictures and "our own"; the page check took the engine's shared page frame for a build copied from another post.
- Rule: under switch 42 a cover whose file stands on the lead company's sound mark is left out of the share, for itself and for the posts after it; a copied or hand-written page is still compared, pages framed by engine/open_pages.py are not (their look is measured by "Composition echo"). Check: engine/marks.py `stands`, engine/test_real_subject_gates.py.

## E-723 · 2027-01-01 · Two companies, one cover; and the mark stood on the wrong side of its line
- Symptom: a strict blind look called the UPI and Yes Bank posts one template: both covers had the marks on top, a full-width line and a label under it. On Yes Bank the headline said "closes below deal price" while the bank's sign stood above the deal price line. Slides 4 and 7 of Yes Bank were one page twice.
- Cause: one cover composition for every real mark; pages were compared with other posts only, never inside a post.
- Rule: the side of the line comes from the story. Above a limit, the marks stand on it; a share that closed under a price has its company's mark hanging under that price, with the words above. The second sheet of a post is set as slips when its lines fit. Nothing rotates. Check: engine/test_real_subject_gates.py. Open: two stories with the same relation still get the same cover composition.
- Seen on the same redraw: "two shares added up: about three in every four" was refused, because "up" was read as a rise (E-721). "Added up" and "make up" are sums. Check: engine/test_share_words.py.
- Later the same day: a fresh reader said the sign alone "adds no information" and could not tell whether the deal was settled. The mark now hangs with the closing price, and the line reads "proposed" while a confirmed fact says that approvals are missing (engine/marks.py `closed_under`).

## E-724 · 2027-01-01 · A pending deal told as over passed, when no "will" stood in the line
- Symptom: "Zen Group now controls Acme Bank", "Acme Bank has a new owner" and "completes its purchase" passed while regulators and shareholders still had to agree. "Regulators have cleared" was refused after the article said all approvals were in.
- Cause: the check looked for will, set to and gets; a short sentence naming the missing approval (seven words) was not read.
- Rule: a deal that still needs an approval is no fact in any wording; one cast is tested as pending, half approved and completed. Check: engine/deal_words.py `OVER`, `over`; engine/test_deal_words.py `test_one_cast_three_states`. Switch 38.

## E-725 · 2027-01-01 · One shared word let a picture through
- Symptom: a refrigerator alone would have been bought for "a tea and a refrigerator each add one payment".
- Cause: `told_pages.explains` asked for one thing in common and never for the relation.
- Rule: a slide that sets two things side by side needs both in the picture and something that shows them equal or apart; the order's own reason is never read. A picture without a shared word passes only when what can be counted in it is the slide's own share. In doubt the slide's words or a labelled page stand. Check: engine/test_told_pages.py `CASES`. Switch 41.

## E-726 · 2027-01-01 · Half a reading could be paid for
- Symptom: the last review is two requests, each held against the balance by itself, so the blind half could be paid and the half with the facts refused.
- Cause: nobody added up both.
- Rule: on a guarded machine both halves are added up at their hard bound before the first leaves; the optional list of names goes first, then nothing is sent. No estimate and no provider count; `count` stays off. `python3 engine/reading_room.py <slug>` gives the room to keep. Check: engine/test_reading_room.py.

## E-727 · 2027-01-01 · 39 paise is not a headline
- Symptom: three fresh readers gave "Yes Bank stock closes below deal price" 4, 4 and 5 of 10 whatever stood in the picture, and asked who was buying the bank.
- Cause: nothing weighed how large the thing in the headline is.
- Rule: a headline that rests on a gap under 5% to a deal price gives way to the plan's next right pair, and stays when there is none. Issue prices, records and round marks are left alone. Check: engine/headline.py `slight`, engine/test_slight_gap.py. Switch 38.

## E-728 · 2027-01-01 · A headline that is a figure stood under "Decided"
- Symptom: with the cover line "Two apps handled three in four UPI payments", slide 7 printed it as what had been decided. The line also changed after the page's words had been checked.
- Cause: the page took whatever the cover's headline was at the moment of drawing.
- Rule: under "Decided" stands a line of the post that tells of an act and is about the settled fact; it is kept with the page from then on. Without such a line the page isn't made. Check: engine/told_pages.py `decision`, engine/test_decided_line.py. Switch 41.

## E-729 · 2027-01-01 · The stronger headline lost the two company marks
- Symptom: "Two apps handled three in four UPI payments" got no mark cover, though the line under it names PhonePe and Google Pay.
- Cause: only names in the headline itself counted as the cover's subject.
- Rule: a headline that counts its companies takes them from the line under it, when that names exactly as many and each stands in a confirmed fact; otherwise nobody's mark is used. Check: engine/marks.py `COUNTED`, engine/test_counted_subjects.py. Switch 42.

## E-730 · 2027-01-01 · A share and its sum were the same bar twice
- Symptom: slide 2 compared two apps in bars and slide 5 added them up in one more bar; "three in four" had to be believed.
- Cause: one drawing for two questions, how much and how many of all.
- Rule: a sum of shares is counted in a hundred squares, four blocks of 25, rounded so that they always make a hundred; the exact figure stands in the slide's words. Check: engine/told_pages.py `hundred`, `total`; engine/test_told_pages.py `test_the_hundred_squares_always_make_a_hundred`. Switch 41.
- Later the same day: the freshness reviewer still found slide 5 a repeat of the cover. Where the slide tells the peak, the squares the companies have lost since then stand in outline, so the page shows a change the cover does not.

## E-731 · 2027-01-01 · Two mark covers, one template
- Symptom: PhonePe with Google Pay and Yes Bank both had marks, a coloured rule and a label at its right end. "The same skeleton flipped", a blind reviewer said.
- Cause: the code knew one picture for marks, a line, whatever the headline said.
- Rule: the headline's own claim chooses the form. What companies hold together is drawn as the whole itself, each colour as wide as its share; a limit or a price stays a line. No rotation and no quota. A field too narrow for its mark, or a missing colour, falls back to the line. Check: engine/marks.py `held_together`, `fields`; engine/test_shared_cover.py. Switch 42.

## E-732 · 2027-01-01 · The cover told the small gap because it had no way to show the stake
- Symptom: three readers gave the Yes Bank price covers 4, 5 and 4 of 10; the story's news, a 62% stake, had no cover form. Its first drawing set the bank's sign on the other shareholders' part: two of two readers thought for a moment that the bank keeps 38% of itself.
- Cause: marks knew a line only. A mark inside one part of a whole says that the part is its own.
- Rule: a headline on who would own a company, with the share before and after in a confirmed fact, is drawn as the company itself under its own sign, cut by what the buyer holds now, would hold, and the rest, each named; what is only proposed is paler and says so. Too little room or contrast: the older form. Check: engine/marks.py `stake_told`, `owned`; engine/test_shared_cover.py. Switch 42.

## E-733 · 2027-01-01 · A shared colour stood for an equal count
- Symptom: "both objects are the same colour, two tokens by the fridge and one by the tea" passed for "each counts once"; two sentences ("Tea counts once. A fridge counts once too.") weren't read as a comparison. A close of ₹105 on an offer of ₹100 was a gap of 4.8%.
- Cause: a word of equality anywhere was enough; two prices were sorted and lost whose they were.
- Rule: numbers are bound to the thing they stand beside, two that disagree refuse the picture, and equality of a colour, size or place counts for nothing. A gap is measured from the price offered, and only when one price is the offer's and one the market's. Check: engine/told_pages.py `related`, `counted`, engine/headline.py `slight`; cases in test_told_pages.py and test_slight_gap.py.

## E-734 · 2027-01-01 · The white card came back in the next post
- Symptom: a blind reviewer knew slide 3 of one post as slide 4 of the other: lines on a white card. One of them told an exchange, "money in return for shares".
- Cause: whatever had no page of its own fell to the card.
- Rule: a sentence in which one named party gives and gets something back from another, borne out by a fact, is drawn: both parties, an arrow each way, dashes while it is open. A third party, no return or another giver: no such page. Check: engine/told_pages.py `swap`, `traded`; engine/test_swap_page.py. Switch 41.

## E-735 · 2027-01-01 · The article answered the reader and the post did not
- Symptom: two fresh readers read two whole carousels, gave each 3 of 5 and asked the same: what does it mean for me? They also asked whether the 62% includes the public offer. Both articles say it: customers can't be forced to switch apps; Zen's 62% becomes 71.42% if everybody sells.
- Cause: a sentence without a figure is no fact here, and nobody looked for what a figure in use rests on.
- Rule: one sentence on what the reader may, can, must or gets is kept as a fact, in the article's own words, and the plan is asked to tell it first on one slide. The condition of a figure in use joins that figure's own fact, as a slide cites one fact. The review is told where either is missing; it never stops a post, and a silent article changes nothing. Check: engine/your_side.py, engine/test_your_side.py. Switch 38.

## E-736 · 2027-01-01 · The most surprising line of the article never reached the facts
- Symptom: Yes Bank's post told the reader three times who sits on the board, and not that an owner's votes in an Indian private bank stop at 26%, however much it owns. The article says it four paragraphs under the last fact that was kept.
- Cause: a standing rule is about no company and no day, so it looked like background.
- Rule: where the news is a stake, one sentence on the rule in force that limits an owner (votes before holdings) is kept with the sentence it leans on, and the plan gives it a slide before seats and procedure. It is told as a rule for such companies, never as a term of the deal. 595 saved articles: two hits, both right. Check: engine/your_side.py held, engine/test_your_side.py. Switch 38.

## E-737 · 2027-01-01 · Two measures of one owner shared one drawing, and a long figure left the page
- Symptom: "up to 71.42%" of the company and "up to 26%" of the votes were the same strip; "Up to 71.42%" ran over the right edge.
- Cause: every share had one page, and its figure one size.
- Rule: a holding is a strip, votes are a hundred counted squares; the figure's size follows its length. Check: engine/told_pages.py part, engine/test_told_pages.py. Switch 41.

## E-738 · 2027-01-01 · A comparison could be bought the wrong way round
- Symptom (found by Codex in the code, none was bought): "Tea counts once. A fridge counts twice." accepted two coins by the tea and one by the fridge, or one against three.
- Cause: two counts only had to differ.
- Rule: counts are bound to each thing and compared in the slide's order and by its multiple; two counts for one thing refuse the picture; "more than" has to point the same way in a clause that names both. What can't be told for certain is no picture. Check: engine/told_pages.py related, CASES in engine/test_told_pages.py.

## E-739 · 2027-01-01 · A cover could put one deal's buyer under another company's sign
- Cause: the first stake page of the post was taken, whoever it was about.
- Rule: buyer, company and both shares come from one cited fact; missing approvals count only for the deal that names them; two deals in one company need the headline to say which. Otherwise a plain cover. Check: engine/marks.py stake_told, engine/test_shared_cover.py.

## E-740 · 2027-01-01 · A white card said nothing by itself
- Symptom: the card of the UPI post stood where the card of the Yes Bank post stood, and the freshness review called them one page.
- Rule: where the slide has an answer and a reason, the answer stands large on the slide's own ground and the reason under a rule, with no container. Check: engine/open_pages.py document, set "lines"; engine/test_told_pages.py.

## E-741 · 2027-01-01 · A saying was taken for a thing in the picture
- Symptom: "a step-by-step plan" brought back an old picture of a road with steps, in another post's colours.
- Rule: a saying ("step by step", "on the table", "on track", "road ahead") is left out before a slide's words are held against a picture. Check: engine/told_pages.py SAYING, engine/test_told_pages.py.
