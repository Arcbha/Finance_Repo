The mandatory burned-in caption layer — mount it on every reel, last child of the reel root.

```jsx
<CaptionTrack t={playhead} accentColor="#ff3b3b" cues={[
  {in: 0.0, out: 2.6, text: 'HDFC just lost *its CEO*.'},
  {in: 2.6, out: 5.1, text: 'The stock fell *27%* this year.'},
]} />
```

**Self-contained by design — no stylesheet dependency.** Every value is inlined as a literal, so the component renders identically in preview and in the download. `tokens/captions.css` remains the spec of record; the component mirrors it. Pass the reel's accent as `accentColor` (a literal hex, never a `var()`); asterisks mark the one emphasised span per cue. If you change `captions.css`, change the literals in `CaptionTrack.jsx` to match — that duplication is deliberate, and E-011 is why.

**Why it is a component and not a rule.** Captions used to exist only as tokens plus prose, so they were skippable — and got skipped. Mounting a component makes the omission structural: with no cues it renders a loud `NO CAPTION TRACK` marker rather than nothing, the same way a missing `ReelCanvas` is visibly wrong. Wire it in during Phase 1 with `missing` and let the marker sit there until the cues are written; never add the layer at the end.

Cue timings come from the narration `<break>` tags — one caption per spoken clause, hard cuts, minimum 0.9s on screen. `plate="dark"` only where the text-shadow alone fails; `plate="light"` over light footage.
