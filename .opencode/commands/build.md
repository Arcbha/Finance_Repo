---
description: Builder writes/updates Reel.tsx from the storyboard and checks stills
agent: builder
---
Reel: $1. Read src/ds/CATALOG.md, reels/demo-acme/Reel.tsx, reels/$1/storyboard.md, reels/$1/reel.json and the beat/clause list in reels/$1/timings.json.
Write reels/$1/Reel.tsx: one <Beat> per beat, entries landed with useVoice(), PriceLine from prices.json, ≥2 assets, TickerTape with story symbols at cfg.tickerY, CaptionTrack mounted, EndCard in `end`.
Check with `npm run still -- $1 <sec>` at the settled moment of each beat and look at each PNG; fix overlaps, safe-zone breaches, empty frames. $2
Reply with one line per beat: what's on screen + anything you couldn't do. Then tell me to preview with `npm run studio -- $1`.
