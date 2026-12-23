
## Final · combined review (2026-12-22T20:56:00+00:00)

Reviewer: sonnet, one structured call (cold_read.py, PR 4): fresh read, freshness, then this desk final.
Export: 6760e7519ffe76cc

- Fix slide 1: Change the label to '23 December · Open', the headline to 'Chip selloff hits AMD after Asia's fall', and the dek to 'AMD fell 8% overnight. South Korea's Kospi had fallen 2.2% on Tuesday.' India already traded on 22 December, the day of the Kospi fall.
- Fix slide 2: Change the headline to 'Advanced Micro Devices (AMD) shares sink 8%'. Replace the body with 'The selloff came amid chip export curbs linked to China. GIFT Nifty, a Nifty futures contract traded at GIFT City, was at 25,547.00, up 0.23%, at 2:18 am IST on 23 December.'
- Fix slide 4: Replace the dek 'Vedanta Aluminium shareholders could sell eligible shares back to the company.' with 'The record date, which decides who can take part, is 29 December. The company may buy back up to 8 crore shares.'

Why: The figures hold, but the cover is dated to a session that has already happened, and slides 2 and 4 leave a first-time investor without key context.
Cold read: FAIL — 14 problem(s) in cold-read.json
Voice: PASS
Verdict: 4 fixes

## Final · combined review (2026-12-23T12:08:55+00:00)

Reviewer: sonnet, one structured call (cold_read.py, PR 4): fresh read, freshness, then this desk final.
Export: d90c81037d929371

- Fix slide 1: Change the label '22 December · Open' to '23 December · Open', and replace the dek with: 'Advanced Micro Devices fell 8% and South Korea's Kospi fell 2.2% on Tuesday.'
- Fix slide 2: Replace the headline 'Amd shares sink 8% vs previous close' with 'Advanced Micro Devices shares sink 8% vs previous close'.
- Fix slide 4: Replace the dek with: 'Vedanta Aluminium shareholders on the 29 December record date could qualify.'

Why: The cover date is wrong, AMD is miscapitalised and not named in full, the buyback omits its record date, and slide 2's GIFT Nifty reading differs from the pack's later F90 reading (25,476.00, -0.05% at 17:31 IST on 23 December), so code should recheck it and whether this opening post is now stale.
Cold read: FAIL — 14 problem(s) in cold-read.json
Voice: PASS
Verdict: 4 fixes
