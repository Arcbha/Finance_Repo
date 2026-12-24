# Carousel optimisation: status

Master plan: Archit's Carousel Optimisation Plan (2026-12-24). This file is how the work resumes after a restart. One editor: the
"Optimise Sol, Sonnet and Opus usage" thread. Other threads send it their entries. Last update: 2026-12-24 09:14 IST.

## Targets (per finished carousel, all attempts, repairs and restarts counted)

| | DeepSeek | Sol | Opus | Sonnet | Total | Attempts | AI shell calls | Duplicate paid work | Fresh posts in a row |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Target | ≤ 25K | ≤ 25K | ≤ 20K | ≤ 40K | ≤ 110K | ≤ 1.5 | 0 | 0 | 5 |

Finished = certified PASS. A needs-repair post does not count.

## Measured so far (no post has finished)

| Story | Attempts | DeepSeek | Sol | Opus | Sonnet | Total | Media $ | Outcome |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| US chips, premarket-2026-12-18-v2 (test 21) | 6 | 68,430 | 52,443 (3 calls) | 26,812 (1) | 96,156 (2 full reviews) | 243,841 | 0.247 | stopped at review; cover clip refused |
| Unlocks, midday-2026-12-21-v2 (tests 22–30) | 9 | ≥ 5,976 (repairs only metered) | 158,218 (8 calls) | 27,433 (1) | 299,154 (6 full) + 3 short looks unmetered | ≥ 490,781 | see card | done, needs repair |

Where the tokens go (test 21): Sol plan call 16–19K, of which 9,216 is Codex's own prompt and tools; each correction about 17K;
Sonnet full review about 48K; Opus cover call about 27K; DeepSeek facts + slide words about 20–28K a fresh run.

## Plan steps

| Step | Owner thread | State |
|---|---|---|
| 1 Consumption tracking | Shrink the Sonnet review and track post cost | PR 544 open (after 537): `python3 engine/token_ledger.py <slug>` or `--all`; reproduces 610,746 (midday) and 243,841 (chips) from receipts. Also phase `21_small_review` (test slugs): review estimated 23K vs 47–51K, under 10K for a two-slide recheck; unmeasured. Measure on the next build that needs a review anyway, and compare its findings with the last large review |
| 2 State across requests, repair logic | Stop stale audits and duplicate runs | PR 547 open (E-210, after 537): engine/post_state.py keeps each review's files, pictures and facts; code picks reuse, repair first, changed slides only, full review or hold, and writes the reason before any call; a changed fact cancels its approvals; circular repairs stop; no request bought twice. Free replay of three stories: 11 of 18 full reviews would not have been bought. Unmeasured paid |
| 3 Sonnet reviews and repairs | Shrink the Sonnet review…; Cut midday and evening post costs (PR 537) | PR 537 open: no review bought again for an unchanged picture; deep-dive plans skip the second Sol call when the words call fixes the faults anyway (E-201; one free replay passes in one call, projection only) |
| 4 Offline replay suite | Find the next token and call leaks | PR 538 open: `python3 engine/carousel_replay.py` (~2 min, network blocked): 15 past faults, 5 real writing sessions, 21 behaviour cases; 41 passed, 0 external or paid calls. Run after any engine change. Found E-204 (dropping a repeated figure left "AMD fell of its value") |
| 5 Sol planning ≤ 25K | Optimise Sol, Sonnet and Opus usage | PR 540 open: Codex's 9K built-in prompt and tools off, a correction with only the refused parts (test 21's correction prompt 5,728 → 2,843 tokens before overhead); on for evening-2026-12-21-v3 |
| 6 DeepSeek ≤ 25K | Find the next token and call leaks | PR 538 open: 24 Dec live first build 25,048 tokens in 7 requests (corrections 9,300 of 15,300 slide-word tokens); slide words capped at 3 requests, corrections carry only the wrong words; free facts-to-done rehearsal 4 requests. Unmeasured paid. Repairs: told a word limit a little under what fits, code drops a bracket or side clause before asking again (24 Dec slide 7, one word over, cost 2 extra requests); E-211 code re-lays the cover's two lines when one is too wide (24 Dec: 2 good answers refused). 24 Dec repair rounds: 5 requests, 4 refused. Unmeasured paid |
| 7 One deterministic validator | Find the next token and call leaks | PR 538 open: `engine/copy_contract.py` is the one reading of the word rules (first drafts, repairs, replay); `python3 engine/copy_contract.py <slug>` checks a saved post free |
| 8 Opus and media | Optimise Sol, Sonnet and Opus usage | PR 540 open: sheets above 1.15 MP resized (recent.jpg was ~4,800 tokens), `--effort medium` (≈ 7K of 11K output was thinking); expected ≈ 18–20K from 26.8K, on for test 21. Pictures and clips already never bought twice (paid_calls, Seedream links) |
| Five-post validation | Optimise Sol, Sonnet and Opus usage | after 1–8 |

## Fixes merged overnight 23–24 Dec (each from a paid or free test stop)

Test 21 lane: 509 earlier-day intake · 516 market rows in the fact table · 522 a heading's figure repeated in the body ·
526 leading zeros in times · 529 paragraph lines measured and shortened in code · 531 a dying clip retried for steady motion ·
533 "% of what?" no longer refuses a move · 515/517/519 facts and reserve stories. Midday lane: 508, 517, 520, 524, 527, 530,
532, 534, 535. 7:00 lane: 494, 499, 501, 504, 514, 521, 525, 536, 539.

## Failed experiments and root causes

- Test 21 tries 1–4 (≤ $0.01): stopped before any picture each time; causes fixed above.
- Test 21 try 5 ($0.25): cover clip died out (61 % of frames moving, 80 % wanted) after 2 takes; desk wording refused by our own checks.
- Test 21 try 6 ($0.001): `controller_redo loop` re-judged the saved clip without a new take (no change, no purchase); the desk's own
  sentence was refused by "% of what?" (PR 533).
- Midday tests 22–30: a Sol correction on every plan; full reviews bought again after small repairs (PR 537 for the second).

## Remaining issues, ranked by tokens

1. Sonnet full reviews bought again (≈ 50K each): step 3, PR 537.
2. Sol corrections (≈ 17K each, every midday plan): PR 540 here; deep-dive plan correction in edition_plan.py (midday thread).
3. Codex's own prompt in every Sol call (9K): PR 540.
4. Opus cover call 27K vs 20K: step 8.
5. Cover clips refused (two takes, $0.09, then a still cover = needs-repair).
6. Metering gaps: DeepSeek in slide stages, Sonnet short looks (step 1, PR 537 part).

## Live post premarket-2026-12-24 (token_ledger, 08:17 IST)

139,649 tokens over 3 builds: DeepSeek 29,315, Sol 34,940, Opus 26,679, Sonnet 48,715; $0.25. Not finished: the last build stopped at certify at 09:04 IST on the sameness review. Finished posts in a row within 110K: 0 of 5.

## Test spend (unpublished tests, direct API dollars)

Test 21: $0.26 over 6 attempts. Midday tests 22–30: $0.237. Seven-day tests total on the card: $1.78.

## Next action

Merge PRs 537, 538, 540 once the 7:00 post ends. Then test 21 from saved work: slide 4's prompt cleaned and one picture bought again,
a new cover take, the review. Then step 8.
