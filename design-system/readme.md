# Rupee Mechanics Design System

Rupee Mechanics is a **capital-markets / investing motion-design brand** — short, punchy explainer videos ("capital markets · in less than a minute") covering market news, stock moves and company deals for an Indian retail-investor audience (₹ pricing, NSE/BSE tickers, AMC names).

This build supersedes an earlier from-scratch version of the same system. That version was written from three reference stills with no working code. This one is built from an **actual production reel** (a 9:16 explainer about Porsche selling its IT arm MHP to TCS), which gave real component code, real tokens, real motion timings, and real assets — far more reliable than stills alone.

**Sources on file:**

- `Chat To Portfolio.dc.html` + `chat-portfolio-scenes.jsx` + `light-beats.jsx` + `depth-tokens.css` + `audio-cues.js` — the full source of a shipped 9:16 reel (local codebase folder "Portfolio Down Query Animation"). This is the ground truth for tokens, components, motion and copy in this build.
- `uploads/` in that codebase — real production stills, portrait photos, AI-render, and money-note cutouts used in the reel (copied into `assets/reference/` here).
- The original 3 title-reveal stills (`Screenshot 2026-07-25 …png`) from an earlier session — kept in `assets/reference/`.
- No GitHub repo, Figma link, or brand logo file was ever provided.

## Two visual registers

Production code revealed the brand runs **two distinct visual registers**, not one:

1. **App / chat register (dark)** — the "Rupee Mechanics" portfolio-assistant chat UI: black canvas, `--ink-900/800` surfaces, electric blue `--blue-500` accent, pill radii, `Badge`/`DeltaValue` components. This is what the original components/tokens (`colors.css`, `effects.css`) describe.
2. **Editorial / explainer register (light)** — the actual beat-by-beat explainer footage: warm paper canvas (`--paper-base`), ink-gradient display numerals, duotone (grayscale + multiply) photography, fine print-grain texture, a three-shadow ramp, directional motion blur and chromatic aberration on fast entries. Tokens live in `tokens/depth.css`, motion patterns are documented in the "Brand" guideline cards.

Both registers share the same type system (Satoshi display/numerals/labels, Inter body + captions) and the same positive/negative market-color logic, just inverted (green/red on black vs. `--accent-pos`/`--accent-neg` on paper).

## Content fundamentals

- **Tone**: punchy, fast, confident — short declarative fragments, not full sentences. Real lines from the reel: "Porsche just sold its IT arm." / "The buyer — TCS." / "TCS pays ₹3,600 Cr for MHP · 4,500 people." / "Porsche pays back ₹14,000 Cr over 5 years." / "What the ₹14,000 Cr buys" → Design / Build / Sell.
- **Casing**: labels and captions are set in uppercase with wide tracking ("CAPITAL MARKETS · IN LESS THAN A MINUTE", "52W HIGH · 3,350"); headline sentences are sentence case.
- **Address**: the chat-assistant UI speaks second person ("Ask about your portfolio…", "Are you thinking of selling portfolio because market is down?"); the explainer narration is third person/reportage about the companies in the story.
- **Numbers over adjectives**: every beat leads with a number — ₹ amount, % move, headcount, years — set in the heaviest weight on the page.
- **Attribution as a device**: named executives ("K Krithivasan, CEO TCS" / "Michael Leiters, CEO Porsche") are credited under a strip, giving quotes/claims a face.
- **Sign-off**: closes on the wordmark + tagline + a "Follow us →" pill. This is the fixed end-card formula.
- **Emoji**: none, anywhere. Copy stays typographic.

## Visual foundations

- **Color**: two registers (see above). Dark app UI: black base, `--ink-900/800` surfaces, `--blue-500` accent, `--green-500`/`--red-500` for gains/losses. Light editorial: warm paper gradient base, near-black `--ink`, `--accent-pos` (#0A7A4F) / `--accent-neg` (#C0392B) for market direction, `--muted` (#8A8F98) for captions.
- **Type**: bold grotesk sans (**Satoshi** for display/numerals/labels, **Inter** for body + captions) at 800–900 for headlines, tight/negative letter-spacing (down to −0.075em on the largest display numerals), line-height near 0.9–1.0 on display type. Captions and labels are uppercase Satoshi with wide tracking (0.16–0.22em) and tabular figures. Editorial-register display numbers additionally get a vertical ink-gradient fill (`--ink-fill`, `background-clip:text`) rather than a flat color.
- **Backgrounds**: **never a flat fill.** Every reel background is a professional canvas colour — `white`, `paper`, `grey`, `black`, `ink` or `navy` — plus one subtle geometric structure at 5–8% contrast: 72px grid, 24px fine grid, 34px dot lattice, 60°/120° isometric mesh, concentric rings, 120px column rules, or 45° hatch. Finished with a centre vignette and 3–5.5% film grain. One canvas per reel held across all beats; the pair rotates between reels so a run stays varied. All of it comes from `ReelCanvas` + `tokens/backgrounds.css`; full rules and the story→canvas mapping in `guidelines/canvas-backgrounds.md`. Forbidden: layered patterns, coloured or gradient structure, pattern strong enough to read before the headline, and gradient blobs of any kind.
- **Animation**: fast, confident ease-out reveals (slide + fade), no bounce/elastic. Three named motion helpers, nothing else eases: `enter` (ease-out cubic, one-shot reveal), `draw` (ease-in-out cubic, continuous/looping push), `pop` (sine, up-and-down). Timings in the dark register: 150/300/600ms. Editorial beats run longer, cinematic entrances (0.3–1.2s) with the same ease-out cubic curve. Fast-moving elements (money notes, sliding strips) carry **directional Gaussian blur** along their travel axis that resolves to 0 on settle, and entries carry a **3px red/blue chromatic-aberration split** that also resolves to 0.
- **Hover/press**: buttons darken one step on hover (`--accent-primary`→`--accent-primary-hover`), scale to 0.97 on press. No color inversion, no added shadow on interaction.
- **Borders & radii**: `sm 6 / md 10 / lg 16 / xl 24 / pill 999`. Dark-register borders are low-opacity white (`rgba(255,255,255,.10–.22)`) except an accent-blue border + soft blue glow reserved for "featured/live" state. Light-register panels use a 1px hairline (`rgba(17,19,24,.06)`) plus a 1px solid ink top/bottom rule on attribution strips.
- **Shadows**: dark register is mostly flat/matte with one soft blue glow used sparingly. Light register composites a **three-shadow ramp** on every raised surface — `0 1px 2px`, `0 4px 12px`, `0 16px 40px`, each a slightly different rgba(17,19,24,·) — plus a colored "bloom" drop-shadow in the element's own hue (green for gains, red for losses/ink) instead of a generic dark shadow.
- **Cards**: dark-register cards are `--ink-800`/`--ink-700` on black, thin subtle border, no shadow unless elevated/accented. Light-register cards sit on `--paper-mid`, 20px radius, hairline border, the three-shadow ramp plus an inset top highlight (`inset 0 1px 0 rgba(255,255,255,.9)`).
- **Transparency/blur**: overlays sit on a near-opaque scrim (`rgba(17,17,19,.9)`) rather than heavy glass-blur. No frosted-glass anywhere.
- **Imagery**: real photography is treated as **duotone** — grayscale, contrast \~1.9, `mix-blend-mode: screen` over ink, then the paper color multiplied back over the top. This is applied to every photographic still in the editorial register (never shown in native color). AI-generated/render imagery (e.g. the AI head) is used at native color with a soft colored bloom.
- **Corner radii scale**: `sm 6 / md 10 / lg 16 / xl 24 / pill 999`, same scale across both registers.
- **Layout rule**: editorial beats are composed for 9:16 (1080×1920) reels; the dark chat/app UI is a phone-shaped surface centered in that same 9:16 frame. The original demo UI kit ships 16:9 (1280×720) frames for generic video/product use — pick the aspect that matches the surface you're building.
- **Imagery & assets**: reels are **not** type-on-grid alone — every reel carries at least two real visual assets (the CEO's photograph, the company mark, the acquirer's mark, the product, the filing header), sourced from the web and copied in, never hotlinked. Photographs always go through `DuotoneImage` and are cropped tight with a slow ≤3% push; logos stay full-colour, small, and never duotoned (recognition is the point); documents are hard-cropped to the one line that matters. Full rules in `guidelines/visual-assets.md`.
- **Safe zone**: every 9:16 reel keeps headlines, stats and CTAs inside a fixed safe area — 250px clear at top, 420px at bottom, 70px left, 193px right — so nothing sits under Instagram's own account bar, caption/username strip, or like/comment/share/audio rail. Tokens + `.reel-frame`/`.reel-safe-content` utilities in `tokens/safe-zone.css`; overlay component `SafeZoneGuide` (`components/layout/`) for checking placement while composing.

## Audio & SFX

Voice must sound like **one performance, not stitched paragraphs**: the whole script is generated as a single continuous take and split at the pauses, `<break>` lengths vary as punctuation (0.15s inside a line up to 1.2s before the reel's biggest number, never two the same in a row), clips butt-join on the breath with 15–30ms crossfades, the voice is normalised as a whole rather than clip-by-clip, and a continuous ambient bed (−34 to −28 dBFS) runs under everything so the lines share one room. SFX ride across seams, offset 80–150ms, never landing on a join.

Audio is a **second-pass layer, never in a first draft** — visuals iterate too much for a rendered voice track to survive. Once the user green-lights the visuals, V2 adds the ElevenLabs voiceover (Lucan Rook — Energetic Male, Eleven Multilingual v2, speed 1.09, stability 35%, similarity 20%, style 34%, speaker boost on) plus a deliberately varied SFX mix: risers, swooshes/whooshes, machine noises (the brand's signature — ratchets, servos, latches) and one designed one-off per reel. Every reel then ships **one** `audio/master.wav`, rendered from a cue sheet of all the individual clips. Full spec, copy conventions and mixing rules: `guidelines/audio-and-sfx.md`; the master render method: `guidelines/audio-render-master-wav.md`.

## Burned-in captions

Every video ships with captions **baked into the render**, never a platform auto-caption track. Type is fixed across the whole channel — **Inter, weight 800, 58px, 1.12 leading, −0.02em, sentence case, centred, two lines max** (JetBrains Mono is data furniture only and never carries a caption). The one thing that varies per reel is `--caption-accent`, inherited from the palette of the reel being published, used on a single emphasised word or number; direction colour still overrides it for gains and falls. Baseline sits 470px up inside the safe zone, cuts are hard and follow the narration `<break>` tags, and captions are written in the V2 pass against the approved script. Full spec: `guidelines/burned-in-captions.md`; tokens in `tokens/captions.css`.

## Price action & data integrity

Every reel about a listed company carries **one dedicated price-action beat** — the useful long window first (hero move + named window, line drawn tip to tail with dated event markers), then the recent reaction continuing on the *same* line; solid and direction-coloured if the market has traded, dashed blue ending in `?` if it hasn't yet. No figure reaches the screen until it has been read off **two fixed sources that agree** — NSE India (official) and Yahoo Finance (independent) — with the percentage recomputed by hand from two dated closes and corporate actions checked. Sources disagree, the number doesn't ship. Full spec, the pre-flight checklist and the provenance-note format: `guidelines/price-action-beat.md`.

## Iconography

No icon system, icon font, or SVG icon set was present in any supplied material — dark or light register. Nothing has been fabricated. What the reel actually uses instead of icons:

- Plain glyphs: `▲`/`▼`-style up/down deltas rendered as colored text (see `DeltaValue`), a hand-drawn `→` arrow (SVG `<line>`+`<polygon>`, drawn/animated, not a stock icon) for "pays"/"pays back" beats, and a plain `↑` in a circle for the chat composer's send button.
- No emoji, no Unicode pictographs beyond the arrows above.
- If Rupee Mechanics has or wants a real icon set, attach it and it will be wired in here.

**Third-party imagery flag**: `assets/reference/crest-shield.png` is a Porsche crest still used in the source reel to identify the company the story is *about* — it is not a Rupee Mechanics brand asset and must never be treated as this design system's logo or reused outside "content depicting Porsche." Kept here only as a reference for how the editorial register composites a subject's own mark. `duotone-source-still.jpg` is a licensed Unsplash photo (credit: Laurent Perren) used as the duotone-treatment source; `ai-head-keyed.png` and `duotone-portrait-a.png` are the reel's own pre-keyed/production stills, kept as duotone/compositing references.

## Fonts

No font files were ever provided or found in the codebase (the source code loaded Inter + JetBrains Mono from Google Fonts, hardcoded). The pairing has since been set by the brand owner to **Satoshi + Inter**; JetBrains Mono is retired and no mono family is used anywhere. Both families are now **self-hosted** in `assets/fonts/` with `@font-face` rules in `tokens/fonts.css` — no CDN dependency at runtime. Satoshi came from the official Fontshare CDN (it is not on Google Fonts) in weights 400/500/700/900; note it has **no 600**, so `--weight-semibold` is Inter-only. Inter is a single variable file covering 100–900.

**Licences**: Satoshi is under the ITF Free Font License — free but *not* open source; read it before shipping to production. Inter is SIL OFL. If Rupee Mechanics has a licensed brand typeface, attach the files and it will be swapped in.

## No logo provided

No Rupee Mechanics logo or wordmark file was ever supplied. The wordmark is set in plain type wherever a mark would go (Satoshi Black on dark; ink-uppercase on paper). Attach a logo file to replace this.

## Intentional additions

- **`SafeZoneGuide` + `tokens/safe-zone.css`** — no source material shows Instagram/TikTok's own UI chrome, but every reel this system produces is exported onto it. The margins are standard platform-chrome clearances (not brand-derived), added so content never gets built where the platform will cover it.
- **Market-direction semantics** (`--positive`/`--negative` on dark, `--accent-pos`/`--accent-neg` on light) — required by the "capital markets" content domain, now directly confirmed by production code.
- **`--font-label`** (Satoshi, wide tracking, tabular figures) for numeric/ticker/axis data — replaces the retired mono role. `--font-mono` survives only as a deprecated alias so older files keep resolving.

## Index

- `styles.css` — root stylesheet; imports every token file below.
- `PRODUCTION.md` (root) — **start here when building a reel.** The operating contract: token-discipline read protocol (per-phase read lists, never echo `.md` files), crisp-reply rule, input contract (news screenshot + image for duotone), and the three-phase sequence — V1 silent visuals → green-light → ElevenLabs audio handoff for the user to download and resubmit → captions + master render. Two Opus sessions, hard ceiling.
- `reels/_notes.template.md` — per-reel notes skeleton: data cross-check provenance, beats, narration, SFX cue table, and what the reel deliberately doesn't claim.
- `guidelines/export-parity.md` — the download must be pixel-identical to the browser preview. Why they diverge (the export is a DOM serializer, not a screenshot), and the seven prohibitions: no CSS variable inside a shorthand, no conditional CSS at all (`@media`, `@supports`, `@container`, hover), no viewport units, no `background-clip: text`, animations need a prop-driven phase, fallthroughs must land on the intended colour, structural colour passed as literals.
- `guidelines/audit-before-publish.md` — the pre-publish gate. Say **"Audit before publish"** and every gate is checked and reported as a tickmark list with observed values: captions, motion continuity, audio smoothness, data provenance, text contrast, export safety, visual assets, background variety, safe zone, pipeline integrity. Verdict is READY TO PUBLISH or NOT READY with the blockers named. Grows as new failure classes are found.
- `guidelines/error-log.md` — **read first.** Running record of real production failures and their fixes (export-breaking CSS, hallucinated capability limits, motionless frames, stitched audio, unreadable ticker). Append new entries; never delete one.
- `guidelines/text-contrast.md` — the text legibility standard: APCA Lc thresholds, the four text tiers that replace hand-picked hexes, and the rule for protecting text over animated or photographic backgrounds (scrim / plate / tier promotion / glow).
- `guidelines/visual-assets.md` — make reels visually enriching rather than documentary: the two-asset minimum, what to source in priority order (the person, the marks, the thing, the document), the rule to search the web and copy assets in yourself before asking the user, how each asset type is treated (photos duotoned and cropped tight, logos full-colour and small), and where they sit in the beat structure.
- `guidelines/pipeline-order.md` — the fixed order of work: script → VO → storyboard → animation, why that order, the storyboard format, and the invalidation rule (a late script edit forces the VO, storyboard row and animation for that frame to be re-derived in the same turn).
- `guidelines/motion-continuity.md` — nothing on screen is ever still: what counts as primary vs ambient motion, the ambient background drift speeds, and the read-breather (max 1.5s at a frame's tail, after the last value resolves, so numbers can be read).
- `guidelines/canvas-backgrounds.md` — the background rule: every reel is a professional canvas colour (white / paper / grey / black / ink / navy) plus one subtle geometric structure (grid, fine grid, dot lattice, isometric mesh, concentric rings, column rules, hatch) at 5–8% contrast, finished with vignette and grain. Includes the story→canvas mapping, the rotation rule that keeps a run of reels varied, and what is forbidden.
- `tokens/` — `fonts.css` (self-hosted Satoshi + Inter `@font-face` rules), `backgrounds.css` (canvas themes + pattern geometries), `contrast.css` (APCA-checked text tiers per canvas), `motion.css` (keyframes + easings), `colors.css`, `typography.css`, `spacing.css`, `effects.css` (dark/app register), `depth.css` (light/editorial register), `safe-zone.css` (Reels/Stories safe-area margins + utility classes), `captions.css` (burned-in caption type, geometry + `.caption` utilities).
- `assets/fonts/` — self-hosted webfonts: Satoshi 400/500/700/900 (Fontshare, ITF FFL) and Inter Variable 100–900 (SIL OFL).
- `assets/reference/` — source stills and production imagery; see the third-party flag above before reusing any of it.
- `guidelines/` — foundation specimen cards shown in the Design System tab (Colors, Type, Spacing, Brand, Layout, Audio, Content groups — Brand includes the editorial duotone + motion specs, Layout has the Reels safe-zone spec, Audio has the voice + SFX + master-render specs, Content has the price-action beat + data cross-check).
- `guidelines/burned-in-captions.md` — the caption system: fixed Inter 800/58px geometry, per-reel accent inheritance, safe-zone placement, plate treatment for low-contrast footage, and timing against the narration break tags.
- `guidelines/price-action-beat.md` — the mandatory price-action screen (structure, colour semantics, motion, 6–8s placement) plus the **two-source data cross-check**: NSE India + Yahoo Finance, dated closes, hand-recomputed percentages, corporate-action checks, and what to do when the sources disagree.
- `guidelines/audio-and-sfx.md` — audio guide: the **V2-only rule** (drafts stay silent until visuals are green-lit), the house ElevenLabs voice + exact settings, break-tag copy conventions, and the four-family SFX palette (risers / swoosh-whoosh / machine / designed one-offs) with mixing rules.
- `guidelines/audio-render-master-wav.md` — the master-render method: every individual mp3/wav goes into a cue sheet and renders to one 48kHz stereo `audio/master.wav` (SFX auto-ducked under voice, normalised to −1 dBFS). The doc carries the runnable script — paste it into `run_script`.
- `components/` — reusable React primitives:
  - `core/` — `Button`, `Badge`, `Tag`
  - `data/` — `StatCard`, `DeltaValue`
  - `forms/` — `Input`, `Switch`
  - `feedback/` — `Tooltip`
  - `layout/` — `SafeZoneGuide` (Reels/Stories safe-area overlay)
  - `media/` — `DuotoneImage` (editorial ink/paper ramp for supplied photography)
  - `data/` — `DeltaValue`, `StatCard`, `TickerTape` (story-relevant scrolling tape; placement varies per reel)
  - `captions/` — `CaptionTrack` (mandatory burned-in caption layer; renders an absence marker when cues are missing)
  - `canvas/` — `ReelCanvas` (mandatory background layer: canvas theme × geometric structure × vignette + grain)
- `ui_kits/motion-design/` — an interactive 5-frame overlay storyboard (16:9, dark register) for generic capital-markets explainer overlays.
- `thumbnail.html` — project tile.
- `SKILL.md` — portable skill wrapper for use in Claude Code.

## Caveats & ask

- **No logo, no licensed font files, no icon set** — still true after this update; the pairing is now Satoshi + Inter by brand-owner instruction and the no-icon approach is a real production choice, but a real wordmark/typeface would still sharpen this.
- The editorial (light/paper) register was reverse-engineered from one production reel about a single news story (Porsche/TCS). It's a strong, detailed sample but a single data point — more reels would confirm which choices are house style vs. one-off for that story.
- **Please attach**: a logo/wordmark file if one exists, brand font files if licensed, more reels (ideally covering different stories) to confirm the editorial register generalizes, and any icon set if the brand wants one.
- Iterate with me — flag any color, type, motion value, or component that doesn't feel right and I'll adjust it directly.
