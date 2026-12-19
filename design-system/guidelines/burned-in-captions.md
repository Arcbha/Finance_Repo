# Burned-in captions — required in every video

Every reel ships with captions **burned into the render**. Never rely on
Instagram's or TikTok's auto-caption track: it re-flows, mis-hears tickers and
company names, sits wherever the platform decides, and disappears on reposts
and downloads. If the voiceover says it, the caption says it, in the file.

Captions are added in the **V2 audio pass**, alongside voice and SFX — never in
a first draft. They are written against the final approved narration script, so
the words on screen and the words spoken are identical.

## Font: one family, no mixing

The system defines two families — **Satoshi** (`--font-display` / `--font-label`)
and **Inter** (`--font-body`). Captions always use **Inter** (`--caption-font`).
Satoshi carries display headlines, hero numerals and data furniture — tickers,
dated labels, axis values, window names — and never a spoken-word caption, no
matter how technical the line. There is no mono family in this system.

Fixed for every reel, so captions read as one continuous voice across the feed:

| Property | Value |
| --- | --- |
| Family | **Inter** (`--caption-font`) |
| Weight | **800** — heavy enough to hold over video, below the 900 reserved for Satoshi display headlines |
| Size | **58px** on the 1080×1920 canvas |
| Line height | **1.12** |
| Tracking | **−0.02em** |
| Case | Sentence case. Never all-caps a full caption; caps are for mono labels and one-word emphasis |
| Alignment | Centred, `text-wrap: balance`, max 2 lines |
| Max width | **820px** |

Do not switch family, weight or size per reel. Geometry consistency is what
makes the captions feel like a channel rather than a one-off edit.

## Colour: inherited from the reel being published

The caption *fill* is fixed white with a soft drop shadow. The **accent**, used
for the one emphasised word or number per caption, is taken from the palette of
the reel it ships with — the same accent already driving that reel's charts,
markers and end card. A reel built on the electric-blue register gets blue
emphasis; a loss-led reel running red gets red; the editorial paper register
gets its ink accent.

Set it once on the reel root and every caption follows:

```html
<div class="reel-frame" style="--caption-accent: var(--red-500)">
  …
  <div class="caption-layer">
    <p class="caption">Porsche just sold its IT arm for <em>€1.2 billion</em>.</p>
  </div>
</div>
```

`<em>` (or `.caption-key`) renders in `--caption-accent`, upright, not italic.
One emphasis per caption at most. If a line needs two, it needs to be two
captions.

Direction colour still wins where it applies: a caption naming a fall uses
`--accent-neg`, a caption naming a gain uses `--accent-pos`, regardless of the
reel's base accent. Never colour a positive number red or a negative green.

## Placement

Captions sit inside the safe zone (see `guidelines/layout-safe-zone-spec.card.html`).
`.caption-layer` is pinned to the safe left/right margins with its baseline
**470px** from the bottom of the canvas — clear of the platform's caption and
audio-credit strip, and low enough that it never collides with the hero number
or chart occupying the upper two-thirds.

- Two lines maximum. A third line means the narration line is too long — split
  the beat, don't shrink the type.
- Captions never overlap a chart, a stat card or the wordmark. If a beat's
  composition reaches down into the caption band, move the composition up.
- On busy or light-value footage, add `caption--plate`: a translucent dark
  plate with blur behind the text. Use it only where contrast actually fails;
  the shadow alone is the default. **Contrast floor:** against the plate's
  resolved colour over the footage beneath it, white fill must clear **4.5:1**
  and the accent word **3:1**. The default `--caption-plate` (42% black) only
  achieves that over dark and mid footage; over the paper register or any light
  frame, use `caption--plate-light` (78% black, `--caption-plate-light`) or
  raise opacity until both floors pass. A plate that leaves the accent word
  unreadable is worse than no plate — measure it, don't eyeball it.
- The plate's own padding eats into the caption measure. Widen the caption's
  container by the plate padding (or reduce the inset) so a plated caption
  still wraps to two lines, not three.
- No caption on the end card. The wordmark and CTA stand alone.

## Timing

- One caption per spoken clause, cut on the same `<break>` tags used in the
  narration script — the caption changes where the voice pauses.
- Minimum 0.9s on screen. Anything shorter is unreadable; merge it into the
  neighbouring caption.
- Captions cut hard — no fade, no typewriter, no word-by-word karaoke fill.
  The visual layer carries the motion; captions stay still so they can be read.
- The final caption clears **before** the end card animates in, not with it.

## Tokens

`tokens/captions.css` — `--caption-*` for family, weight, size, leading,
tracking, max-width, baseline, fill, shadow and plate (`--caption-plate` for
dark/mid footage, `--caption-plate-light` for light footage); `.caption-layer`,
`.caption`, `.caption--plate`, `.caption--plate-light` and `.caption-key`
utilities. Override only `--caption-accent` per reel.
