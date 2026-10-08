A continuously scrolling ticker tape that doubles as the reel's ambient motion floor — always moving, so no frame is ever fully still.

```jsx
<TickerTape y="1180px" pxPerSec={60} items={[
  {symbol:'ADANIENT', change:-2.0},
  {symbol:'ADANIENSOL', change:-5.0},
  {symbol:'MSCI', change:+0.4},
]} />
```

Requires the keyframes in `tokens/motion.css` (`rm-ticker-ltr` / `rm-ticker-rtl`).

**Direction is right-to-left.** Items enter at the right edge and exit left — the direction every financial tape on every exchange and business channel reads in. That is `direction="left"` (the default, naming the direction of travel). `direction="right"` exists only for a deliberate contrast beat; do not use it as the default.

**Speed is px/sec, not a duration.** `pxPerSec` keeps the visible pace identical whether the tape holds 6 symbols or 14 — a duration-based tape silently slows down as you add items, which is how one reel ended up with an effectively frozen tape. Use **45** for a slow ambient crawl, **60** default, **90** for an urgent beat. Never above 110: past that it reads as a glitch and the symbols are unreadable.

**Exports need `offset`.** CSS animations do not survive a DOM serializer, so an animated tape exports frozen at phase 0 or missing entirely. For any still export or per-frame video capture, drive the phase from the render clock: `offset={t / loopSeconds}`. Leave `offset` null for live preview only.

**Contents must be relevant to the reel.** The subject company, its group siblings, its index, the named counterparty, its closest listed peers. Never a generic Nifty-50 crawl — a ticker of unrelated symbols is decoration, and viewers read it as filler. Six to ten items is enough; the tape loops.

**Placement is intentionally not fixed.** Vary `y` from reel to reel: low (`1180px`) under a chart, high (`330px`) beneath a section label, or mid-frame as a divider between a headline and a stat block. A ticker that appears at the same pixel in every reel becomes a rigid format and the channel starts to look like a template. Pick the position from the frame's composition, keep it inside the safe zone, and log it in `notes.md` so consecutive reels differ.

**Contrast.** Default `tier="tertiary"` — the tape is furniture and must never out-shout the headline. Raise to `secondary` only if the tape is genuinely the beat's content. Delta colours always come from `--canvas-pos` / `--canvas-neg`, so they stay legible on light and dark alike.
