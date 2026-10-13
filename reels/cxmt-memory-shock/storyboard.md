# Storyboard — cxmt-memory-shock
Timings: 3ae214e6e8dc

<!-- One row per frame. Derive In/Dur from timings.json (npm run vo prints them).
     Motion column: name the PRIMARY and the AMBIENT motion. Never "static", "hold" or "—".
     Breather: seconds after the last value resolves, ≤1.5s. -->

Measured VO: 37.57s total, voice ends 35.37s. Patterns pinned for the whole reel: `<ReelCanvas>` canvas + one pattern, ticker at one y, ambient drift + grain everywhere — named once below, not repeated per row.
Ambient (every frame): pattern drifts one full cycle per ~30s, grain re-seeds each frame, ticker scrolls 60 px/s — never stops, including through breathers.

| # | Beat | On screen | In | Dur | Motion (continuous) | Breather |
|---|------|-----------|-----|-----|---------------------|----------|
| 1 | hook | Hero `−3.9%` + `MICRON · ONE SESSION` · `THE SAME WEEK` rule · CXMT / server-DRAM line · underline landing on `2026` | 0.00s | 9.44s | Hero enters 0.35, counts down and lands on the word "3.9" (1.16) → 1.74; red rule draws L→R under "one session" 1.90→2.65; status line enters 3.61→4.24; CXMT + server DRAM line enters, keying on "CXMT" letters (4.79→5.42); accent underline draws under "2026" 6.85→8.00; ambient drift + grain + ticker throughout | 0.63s tail |
| 2 | context | Two dated rows: `SEP 2026 · FIFTH-GENERATION LINE — MASS PRODUCTION` / `10 OCT 2026 · DENSER CELL SHOWN — SHANGHAI` | 9.44s | 7.20s | Row 1 enters 9.56→10.53, its rule draws 10.53→11.11 ("entered"); row 2 enters 12.80→13.74, its date chip lands on "tenth October" (15.27→15.54); both rules then drift to their final 2px lift 15.54→15.70; ambient drift + grain + ticker throughout | 0.59s tail |
| 3 | price | MU line (21 closes, 1 MONTH) drawing tip→tail · marker dot on 12 OCT · hero `−3.9%` `12 OCT` · comparison chip `NASDAQ −0.4%` · contrast label `A STOCK MOVE, NOT A MARKET MOVE` | 16.64s | 8.73s | Line draws tip→tail 16.76→18.60; marker dot enters on "12 Oct" (16.91→17.20) and hero `−3.9` lands on the word "3.9" (19.02→19.83); Nasdaq chip enters 20.15→20.87 and counts to `−0.4` on the word "0.4" (20.97→21.63); contrast label enters 22.58→23.35, its rule draws 23.35→23.90; ambient drift + grain + ticker throughout | 0.71s tail |
| 4 | sowhat | Four supplier marks in a row (fourth in accent) + `FOUR SUPPLIERS` label · margin bar compressing · word `MARGINS` in accent | 25.37s | 6.09s | Marks 1–3 enter 25.49→26.50; mark 4 enters in accent 26.60→27.30; label enters 27.30→27.66; margin bar compresses with the word "squeezes" (29.03→29.42) and settles on "margins" (30.15→30.72); ambient drift + grain + ticker throughout | 0.74s tail |
| 5 | end | `<EndCard>`: wordmark + tagline + follow line · no third-party marks | 31.46s | 6.11s | Wordmark enters 31.58→32.10; tagline enters 33.59→34.10; follow chip pops as a second primary (its own resolve) 35.00→36.00; ambient drift + grain + ticker continue | 1.50s tail (36.00→37.57, ambient only) |
