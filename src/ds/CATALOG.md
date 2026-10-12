# src/ds — component catalog

Import everything from `'../../src/ds'` (inside `reels/<slug>/Reel.tsx`). All motion is frame-driven. `at` is always a **local frame inside the current Beat** — get it from `useVoice()`.

## Timeline
| Export | Use |
|---|---|
| `<TimelineProvider timings={timings}>` | Wrap the reel once. |
| `<Beat id="hook">…</Beat>` | A Sequence whose length = the measured VO for that beat. One per beat in timings.json (incl. `end`). |
| `useVoice()` | Inside a Beat: `v.word('₹3,600')`, `v.clause(1)`, `v.clauseEnd(1)`, `v.voiceEnd()` → local frames. Land every entry on a word. |

## Background & frame
| Export | Props | Notes |
|---|---|---|
| `<ReelCanvas>` | `canvas` white/paper/grey/black/ink/navy · `pattern` grid/grid-fine/dot/iso/rings/column/hatch · `cell` px · `layers=[{pattern, cell, strong, opacity, cycleSec}]` | Mandatory root. Drift + grain re-seed built in. `layers` = this reel's fresh background move. |
| `<Safe justify gap style>` | | Flex column box = the safe zone. Put beat content in it. In Studio + `npm run still`, text/images that spill out get a red SAFE ZONE OVERFLOW tag — fix the layout. |
| `<SafeZoneGuide/>` | | Studio-only overlay. Leave it mounted. |
| `SAFE` | `{top:250,bottom:420,left:70,right:193,width:817}` | |

## Type (colour = tier: `hero` `primary` `secondary` `tertiary` `accent` `pos` `neg`)
| Export | Props | Notes |
|---|---|---|
| `<Headline at tier size aberration>` | size default 96 | Satoshi 900, sentence case. `aberration` = 3px RGB split resolving on entry. |
| `<Label at tier size>` | size default 28 | Uppercase Satoshi 500, wide tracking, tabular. Data furniture, windows, dates. |
| `<Body at tier size>` | size default 36 | Inter 500. |
| `<HeroNumber at to from prefix suffix decimals signed tier size countFrames inkFill bloom>` | | Counts up to the value. Indian digit grouping. `inkFill` = editorial ink-gradient numerals (light canvases). `bloom` with pos/neg. One hero per frame. |

## Data
| Export | Props | Notes |
|---|---|---|
| `<PriceLine points splitDate traded nextSession events windowLabel reactionLabel at heroAt drawFrames reactionFrames width height demo>` | pass straight from `prices.json` | The mandatory price-action beat. Computes both % moves from the closes. Long window draws tip→tail, markers land as the line passes, reaction continues on the same line; `traded={false}` → dashed blue + "?". |
| `<TickerTape items y pxPerSec tier>` | `items=[{symbol, change}]` | Right→left. Story-relevant symbols only. |

## Media & blocks
| Export | Props | Notes |
|---|---|---|
| `<DuotoneImage src width height shadow highlight focus push radius>` | `src="assets/x.jpg"` | Every photograph. `shadow="#2a0d10"` tints toward a loss. Push ≤3% over its Sequence. |
| `<LogoPlate src at height plate>` | | Company marks, full colour, small. Never duotone. |
| `<AttributionStrip photo name role at photoSize shadow>` | | Named person: duotone photo between ink rules. |
| `<Card at>` | | Raised plate, three-shadow ramp, 2px settle lift. |
| `<DrawnArrow at dur length color>` | | "pays" / "pays back" arrow, draws tail→head. |
| `<EndCard at>` | | Fixed sign-off: wordmark + tagline + Follow us →. |
| `<CaptionTrack cues accentColor plate>` | `cues={captions}` `accentColor={cfg.accent}` | Mandatory. `plate="light"` on white/paper/grey. |

## Motion helpers (pure functions of frame)
| Export | Returns |
|---|---|
| `enter(frame, at, {dur, aberration})` | style: fade + 0.985→1 scale + resolving blur (ease-out cubic) |
| `draw(frame, at, dur)` | 0→1 ease-in-out cubic — rules, lines, widths |
| `pop(frame, at, dur)` | 0→1→0 sine |
| `countUp(frame, at, dur, from, to)` | number |
| `travel(frame, at, dur, fromPx, 'x')` | style with directional motion blur resolving to 0 |
| `breathe(frame, periodFrames)` | −1..1 ambient |
| `progress(frame, at, dur, easing)` · `sec(s, fps)` · `inr(n)` | utilities |

## Pattern (copy from `reels/demo-acme/Reel.tsx`)
```tsx
function Price() {
  const v = useVoice();
  return (
    <Safe justify="flex-start" style={{ top: 380 }}>
      <PriceLine {...prices} at={4} heroAt={v.word('27%')} drawFrames={Math.max(36, v.clauseEnd(1) - 28)} reactionFrames={24} />
    </Safe>
  );
}
// in Reel(): <Beat id="price"><Price /></Beat>
```
