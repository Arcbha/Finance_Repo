# Carousel optimisation: status

Plan: Archit's Account 1 brief (25 Dec 09:32 IST), on top of the Carousel Optimisation Plan (24 Dec). This file is the one backlog
and the handoff. One editor: the "Optimise Sol, Sonnet and Opus usage" thread (primary); the midday thread ("Cut midday and
evening post costs") and the leaks thread ("Find the next token and call leaks") send it their entries. Last update: 2026-12-26 12:30 IST.

## Handoff (read first)

- 27 Dec 07:10 IST: milestone not met. The current run of five is certified (reader 5 each): 152,599 tokens and $0.205 a post,
  26 attempts, 28 with the two thin pages. Reviews were 61 % of tokens. No new milestone stories until two free checks are on main
  (clashing growth rates; an estimate stated as fact): Account 2 has until 18:00 IST, then the carousel thread v2 builds them.
  Then gather fresh stories and append.
- 26 Dec 20:50 IST: milestone: v5 and v7 certified (4 attempts each, reader 5); v6, evening-24-v5 and v4 not. Stories 6 and 7
  appended from the 20:41 gather: midday-2026-12-26-v8 (gold loan relief), -v9 (India-EU trade deal), with the carousel thread v2.
  The short-cover paid comparison (25_short_cover_answer) waits until the milestone is met.
- 26 Dec 12:30 IST: NEW MILESTONE (Archit 12:22 IST): five consecutive fresh certified carousels, average 110K tokens or less,
  at most 7 attempts across the five, average $0.20 or less, reader 4/5 or better, no repeat purchases; failed attempts count,
  no cherry-picking, no reset after fixes; then towards 75K. Option A approved: one minor reader question passes only when the
  desk confirms it was understood and the score is 4 or more (midday thread, E-503). Window FIXED before any build
  (studio/benchmarks/milestone-v2.json): evening-2026-12-24-v5 (index fund outflows), midday-2026-12-26-v4 (daily goods
  makers), then the next three fresh stories from the 26 Dec gather (PR 744); later fresh stories are appended in queue order;
  a story that stops for good is a failure, never replaced. Scorecard: tools/report/milestone.py; build_now writes
  studio/benchmarks/milestone.json after every build ("now" = latest certified run, "all" = every story since opening) for
  Studio Analytics (PR 745). Account 2 assignments of 26 Dec in the table below.

- 26 Dec 09:30 IST: SCORE (tools/report/overnight_table.py). Publishable carousels tonight: midday-2026-12-24-v3 (Q9 Scripbox,
  FRESH, 2 attempts, 110,025 tokens, $0.249), midday-2026-12-20-v3 (R1, 6 attempts, 118,354, $0.179), postmarket-2026-12-16-v2
  (9 attempts, 205,752, $0.210). Needs-repair: evening-2026-12-21-v5, evening-2026-12-19-v2, midday-2026-12-19-v3. Stopped before
  a model on too little text (cost 764-840 tokens each): midday-2026-12-25-v5, -v6, evening-2026-12-24-v3. Reels: 5 publishable of
  6 builds, about 4.7K tokens each, $0. Recovery card 07:12 IST (engine ae525cdbd): 136 failed builds of 26 posts, 33 cleared,
  7 of 26 posts finish offline; comparable only with 06:39 IST (31, 6 of 25). Wake trial: 2 timed runs since 26 Dec 00:00 IST
  (21:54Z, 02:11Z) against about 57 the cron asks for; GitHub fires few timers, continuation relies on the end-of-run chain.
  Error blocks: midday E-400–409/450–459/480–489, leaks E-410–419/440–449/460–469, mine E-420–429, reel E-430–439/470–479.

- 26 Dec 04:10 IST: SCORE SO FAR (tools/report/overnight_table.py, from the build records). Clean carousels: 2 (Lupin, gold
  loans). Needs-repair, not counted: Pernod; banks' cash evening-2026-12-21-v5 (6 attempts, 129,024 tokens, $0.170, one reader
  question open); 16 Dec postmarket-2026-12-16-v2 (8 attempts, 193,797, $0.210). Fresh reels: 5 publishable from 6 builds
  (flow-2026-12-25-v2 to v6, 4,576 to 4,934 tokens each, $0, no Sol/Opus, nothing bought). Fresh carousels: Q1 Straive at
  attempt 2; Q2 SEBI curbs parked at a limit; Q3 FMCG (midday-2026-12-25-v6) stopped at facts, its Mint page gives 65 words
  and no figure (764 tokens); Q4 PhonePe stopped at plan (21,682). Account 2: 5 findings implemented here tonight (PRs 685,
  690, 694, 704; the flow-reel one on main). PR 685's palettes backfill pushed test posts into the artwork share and the live
  feed: fixed by E-401 (PR 695) and E-415 (PR 702). Recovery card 03:33 IST (engine 3e2331d7c): 121 failed builds of 19 posts,
  27 cleared, 7 of 19 posts finish offline by latest attempt (part of the rise is the stand-in reviewer's corrected picture
  names). Error blocks: midday E-400–409, leaks E-410–419, mine E-420–429, reel E-430–439.

- 25 Dec 23:40 IST: NEW BRIEF (Archit 23:11): continuous production loop through 26 Dec, reels back in scope, targets five
  certified carousels and two reels. Rolling queue of 18 stories below (10 fresh from 24–25 Dec, 8 past reserves), all declared.
  Continuation by code only (Archit 23:23: no recurring Claude chat): each build-now run starts the next waiting request itself
  (45 of 49 runs on 25 Dec), every automerge re-checks the queue, plus schedule.yml :17 and build-now :11/:41 timers (GitHub fired
  6 of 24 and 4 of 48 on 25 Dec) and the RM kick tasks. Gap: a request parked at a limit at a quiet hour waits for the next timer
  that fires or the next push; the wake trial from 26 Dec measures it.
  HOLD: evening-2026-12-21-v5 (banks' cash, RBI) until Account 2 finding 1 (removing repetition must never delete an essential
  figure) is fixed by the midday thread. Findings 2 (calendar must not move announcement dates, PR 645) and 3 (approvals not
  weakened, PR 650): owners as the coordinator splits them.

- 25 Dec 21:40 IST: stories 3 and 5 stopped on engine faults (rows 3.1, 3.2, 5.1), all fixed on the midday thread's PR 673
  (E-349 and the three causes). Next in the slot: story 5 from facts, story 3 after its bought pictures, then Vedanta. Scorecard so
  far: 1 of 5 V1 stories finished clean (Lupin), 1 needs-repair (Pernod), 3 open.

- 25 Dec 20:40 IST: story 2 (Pernod) ended needs-repair (still cover; reader 5), 127,399 tokens, $0.197, 3 attempts: not counted as
  passed. Story 3 (postmarket-2026-12-16-v2) queued 20:39. NSE 2027 holidays in (PR 667). Failure replay's first valid scorecard
  (leaks thread, studio/benchmarks/history.json): 102 failed builds of 14 posts, 19 cleared, 1 of 14 posts finishing offline by
  latest attempt; earlier 15 of 97 / 2 of 13 are withdrawn.

- 25 Dec 19:25 IST: story 1 (Lupin) FINISHED clean at 18:27: ready, desk PASS, reader 5, 128,982 tokens over 8 attempts, $0.206.
  Story 2 (Pernod) at attempt 2: 102,457 tokens, $0.197, stopped at review on slide 4 wording and the clip; attempt 3 after the
  midday thread's E-343/E-344 runs end. Then story 3 (postmarket-2026-12-16-v2) and story 5.

- 25 Dec 18:30 IST: Lupin at attempt 7 (128,982 tokens, over the 110,000 target), attempt 8 queued by the midday thread after
  PR 657 (E-342). Story 2 (Pernod) running since 18:20 on main with PRs 654 (the review sees the slides code measured alike,
  E-332) and 655 (late stories skipped before counting, E-333). Reserves declared: 5 in PR 655, 4 more in PR 659 (held until the
  queued builds end). Pre-market 21 Dec left out: its GIFT Nifty level is approximate.

- 25 Dec 15:30 IST: V1 story 1 (Lupin) at attempt 4, 60,406 tokens, about $0.002, no picture bought (log below). Main has 634, 637, 640,
  642, 643, 644, 647; 646 (validation gate) next. Story 2 (Pernod) and 3 (post-market, 16 Dec if 18 Dec is thin) follow Lupin,
  each after a free rehearsal of every later stage. Story 4 needs Monday's GIFT Nifty reading.

- 25 Dec ~11:10 IST: main has PRs 620 (one-company %), 624 (Account 2 01–05), 626 (enrol stop), 627 (cover name, quarters), 628 (spend once).
- Archit's 10:47 list: 1–3 with the leaks and midday threads (629 open: Vedanta parent name, quarters); 4, 5, 7 done (PR 628, rm-inbox 93).
- Ledger now: a request's $ once (`counted_in` on the rest); attempts `fresh|rework|continuation` + `waited`; `first_pass` per attempt and post.
- Before V1: PR 629 (leaks), PR 630 plan repeat (midday, E-310). Then test 41 from options, then V1 story 1. Count plan calls per post in V1.
- Next command after any build: `python3 engine/run_report.py <build> --card` and `python3 engine/token_ledger.py <slug>`.

## Backlog (one tracker; claim before starting)

| ID | Pri | Owner | Item | Modules | Evidence | Acceptance test | Status | Next action |
|---|---|---|---|---|---|---|---|---|
| B1 | P0 | midday thread (R1) | Recovery after a provider outage | provider_ready, produce | Seedream 403 24 Dec, 5 waits then dead (test 41) | E-302: empty balance retried every 3 h for 5 days, saved work kept | merged | measure on next outage |
| B2 | P0 | midday thread (R2, R3) | Repeated Sonnet reviews; a words-only repair costs a full second review; no loop on the same failure and inputs | repair_round, recheck, post_state | Belrise 5 looks / 110,416; gold loans and Vedanta about 27K per second review | Belrise replay: one review + rechecks; same failure + inputs stops | merged (PR 614, E-304–E-306) | measure on tests 55–57: Belrise's looks 2–3 were full because the reviewer's own rewording counted as changed slides; Vedanta's second look would have been slides 3 and 6, not 8 (estimate) |
| B3 | P1 | this thread | Opus cover call over 20K | creative_director | 5 calls 24 Dec: 22,648–24,171 (12.1–12.6K in, 10.5–11.9K out, answer ≈ 3.5K, ≈ 7K thinking); medium effort cut nothing | next validation post's cover call ≤ 20K with the cover passing its checks first time | merged (PR 615, E-243, phase 23_low_effort_opus) | measure on the first fresh post |
| FE-1 | P0 | leaks thread | Financial and editorial integrity (entity, period, unit, derived %, conditions) | claims.py (new), fact_pack, slide_build, editorial_coordinator, edition, repair, preflight | Belrise never states the approvals its article names; Vedanta slide 6 prints 30 % where its prices give 35 %; AE Group's margin put on Belrise; a 10:36 AM price called a close | test_claims.py, replay R56–R59, no false alarm on saved posts | PR 617 (E-291), PR 610 merged | package findings on claims, figures and copy go to the leaks thread |
| B5 | P0 | this thread | Five-post validation window | model-routing validation | none finished yet | 5 fresh certified posts in a row, averages in targets | declared (V1 below), slugs in the lists; held until Patch 06 is merged (coordinator) | queue story 1 after Patch 06 |
| B6 | P1 | this thread | Account 2's package: decision table | — | received 10:25 IST | every finding decided (table below) | 01–05 in PR 624; 06 with the leaks thread | merge 624, then 06 |
| B8 | P1 | this thread | Cover headline that tells no event | creative_director | gold loans: 3 Sonnet reviews refused "Manappuram Finance lends against a moving gold price" | test_cover_headline; 5 of 69 saved cover titles flagged, each a state or mood | PR 618 (E-244) | merge; first cover call shows no extra correction |
| FE-2 | P0 | leaks thread | GIFT Nifty previous close stale | gift_nifty | previousClose 25,488.00 in every Groww reading 23 Dec 02:44 – 24 Dec 07:50 | a stale previous close is refused or re-taken; 24 Dec slide 2 % re-checked | sent 25 Dec 10:15 | leaks thread |
| B7 | P2 | this thread | Step rows miss calls the receipts count | run_report, token_ledger | midday-2026-12-21-v2: receipts 662,840 vs step rows 542,875 (DeepSeek facts/slides not in rows; 3 Sonnet runs short by 23K, 13K, 17K) | receipts stay the source; rows only place tokens by stage | open | low: receipts are complete |
| B9 | P0 | this thread | Spend counted on every continuation of one request (Archit item 4) | token_ledger, run_report | gold loans build-20261224-221946: $0.2028 × 6 = $1.22 shown, receipts $0.2026 once | test_token_ledger pays-once (fails on old main); 45 posts $25.62 → $23.62, tokens unchanged | merged (PR 628, E-247) | none |
| B10 | P0 | this thread | Attempt kinds and first-pass acceptance as a KPI (items 5, 7) | token_ledger, rm-inbox app.js | none shown before | post-tokens.json kinds + first_pass; RM Inbox Tokens box | merged (PR 628, rm-inbox 93) | report first-pass per post in V1 |

## Validation window V1 (brief §5) — OPEN 25 Dec 11:33 IST

- Opened at main a0e82a21 (PRs 620, 624, 626, 627, 628, 629, 630 in) with story 1, request build-20261225-113314-midday-2026-12-20-v2. Was to open with the first queued story below, after PR 621 (E-307) is merged and tests 41, 55–57 have run. The commit and the
  switch set are written here when it opens; no engine change during the window except a fix for a stop inside it, which is
  logged here and counts the failed attempt.
- Switches: every list in `validation.lists` of studio/model-routing.json (premarket 19, edition 13, incl. 23_low_effort_opus).
- Stories, in order (fresh: no build of these slugs before; unpublished):
  1. midday-2026-12-20-v2 · Lupin sells Medquimica ($40M, Brazil approval pending) · seeded by the midday thread
  2. evening-2026-12-21-v4 · Pernod Ricard India files IPO papers · seeded by the midday thread
  3. postmarket-2026-12-16-v2 · the 16 Dec session (25 of 25 candidates in time; 18 Dec had 8, so it was replaced as Archit allowed, 13:54 IST) · PR 655
  4. premarket-2026-12-28-v2 · test copy of Monday's 07:00 story with that morning's GIFT Nifty reading (no past day has a sound
     reading: 21 Dec has no previous close, 10–16 Dec have no source link, and Groww's previous close stayed 25,488.00 from
     23 Dec 02:44 to 24 Dec 07:50, FE-2)
  5. evening-2026-12-21-v5 · banks' cash shortage before bulk deposit maturities (Mint) · declared in PR 655
- Counting: every failed attempt, retry, correction, fallback and restart in the window; tokens over certified posts (undefined
  with none); cache reads once; provider waits apart; needs-repair, blocked or incomplete = not passed; failed stories stay listed.

### V1 log (every attempt counts)

| # | Story | Request | Engine | Result | Tokens | Change after it |
|---|---|---|---|---|---|---|
| 1.1 | midday-2026-12-20-v2 | build-20261225-113314 | a0e82a21 | failed at facts: 3 true facts with no figure held (", as of 20 December 2026" added by the call) | 1,756 DeepSeek | PR 632: E-311 (refused clip → still cover, checked first), E-312 (article's own day taken off before the look) |
| 1.2 | midday-2026-12-20-v2 from facts | build-20261225-114858 | PR 632 | failed at facts: a true fact held over the article's own year/weekday | 1,972 DeepSeek (3,728 over 1.1–1.2) | PR 636 (E-313), then PR 637 (E-314, E-315: support, not wording) |
| 1.3 | midday-2026-12-20-v2 from facts | build-20261225-121401 | PRs 636, 637 | a GitHub set-up failure (technical wait, re-ran), then stopped at the free dry run: slide 2 named no affected group. Nothing bought | 50,590 (54,318 over 1.1–1.3) | PR 643 (midday thread: reviewer checks a why can be the fact's cause; Vedanta's Friday date passes); PR 634 (patch 10, claims.owner patch 13, E-322) |
| 1.4 | midday-2026-12-20-v2 from slides, creative kept | build-20261225-150142 | PRs 634, 640, 643 | stopped at slide words after 3 DeepSeek calls, about $0.001, no picture: the new promise check refused a true line on slide 5; a false line ("Shareholders in Lupin Ltd back a sale") passed | 6,088 (60,406 over 1.1–1.4) | midday thread fixes both on the saved replies |
| 1.5 | midday-2026-12-20-v2 from slides (words settled by code, E-318) | build-20261225-153333 | PRs 644, 646 | desk PASS, reader 4, freshness PASS; stopped at certify on the likeness gate (the review wrote "upper band", the engine knows only "top") | 48,017 (108,423 over 1.1–1.5; Sonnet 45,015; $0.206) | midday thread E-319: band words, soft cover subjects held still under the words, the review's own line on the last slide |
| 1.6 | midday-2026-12-20-v2, cover loop again + one look at slides 1, 2, 8 | build-20261225-163741 | E-319 | review failed: the Brazil affiliate point told on slides 1, 5 and 8; the reader guessed what "stays local" means | 10,483 Sonnet (118,906 over 1.1–1.6) | midday thread E-340, E-341: the last look's lines printed by code |
| 1.7 | midday-2026-12-20-v2, nothing made again, one look at slides 1, 5, 8 | build-20261225-171242 | E-340, E-341 | desk PASS, reader 5; review failed on slide 8 repeating slides 1 and 5 (the reviewer was shown a follow-slide headline that is never printed) | 10,076 Sonnet (128,982 over 1.1–1.7; $0.206) | PR 657 (E-342); attempt 8 queued 18:09 IST |
| 2.1 | evening-2026-12-21-v4 (Pernod Ricard India IPO papers) | build-20261225-181658 | main ff529032 (PRs 654, 655, 657) | failed at facts: 4 of 6 usable; the 20 sites after a brand list were read as Absolut's, and the filing sentence refused for the word "advertisement" | 2,539 DeepSeek | PR 663 (E-334): on the saved draft 6 of 6 |
| 2.2 | evening-2026-12-21-v4 from facts | build-20261225-185553 | PR 663 | first pass through facts, plan, slides, creative, pictures (2 options + 6, $0.15) and render; desk PASS on figures, reader 4; clip refused (25% of the motion under words, want ≤ 15%); after one repair the review still failed slide 4: "the parent's shares" read as the French parent's stock, and slide 4 repeats slide 2's offer for sale | 99,918 (102,457 over 2.1–2.2; Sonnet 45,031, Opus 21,688, Sol 19,937; $0.197) | midday thread E-343 (cover words keep the bought clip), E-344 (one words call for open reader lines); attempt 3 after a free rehearsal |
| 2.3 | evening-2026-12-21-v4, nothing made again; slide 4's open line printed by code, one look | build-20261225-200451 | E-344 (rehearsed --redo: PASS, 0 paid) | done, reader 5, every word check passed; **needs-repair**: both cuts of the one bought cover clip were refused, so the cover is a still (Archit's 23 Dec rule). The take was right to be refused: Seedance invented a meadow, sky and made-up lettering behind the headline, which showed as 25% of the motion under the words | 24,942 Sonnet (127,399 over 2.1–2.3; $0.197) | gap noted: no check names invented text or scenery in a take; only motion-under-words caught it. A held-still-under-words cut was tried offline and dropped: it would have let that take through |
| 3.1 | postmarket-2026-12-16-v2 (the 16 Dec session) | build-20261225-203925 | engine 40bc8dae (after PRs 663–668, before E-348) | stopped at slide 4's words: the word check counted "yields" as a second unexplained term right after the slide explained "a bond yield"; the dek was locked, so no rewrite could clear it | 41,819 (Sol 18,245; $0.005) | midday thread E-348 |
| 3.2 | postmarket-2026-12-16-v2 from slides | build-20261225-210349 | PR 672 (E-347, E-348) | through creative and pictures (2 options + 6, $0.16); stopped at the final check: it judged the post by 16 Dec's rules (no headline/subheading check, no fresh reader asked), and slide 3 printed its follow line twice instead of its story | 28,725 (70,544 over 3.1–3.2; Opus 22,875; $0.164) | midday thread, PR 673 |
| 3.3 | postmarket-2026-12-16-v2 | build-20261225-214904 | engine 82a1d514 | through render and cover video; stopped at review: the word checks refused the reviewer's own wording on slide 4 | 40,000 (Sonnet 31,569; $0.046) | midday thread E-373–375 |
| 3.4 | postmarket-2026-12-16-v2 | build-20261225-223705 | engine 4ae66b6e | stopped at review: the reader could not tell why oil and US yields weighed on bonds, nor slide 6's share purchase | 28,841 (Sonnet 26,329) | midday thread |
| 3.5 | postmarket-2026-12-16-v2 | build-20261225-232021 | engine d82adc43 | stopped at review again on the same reader point (direction of oil and yields not stated) | 10,926 Sonnet; post so far 5 attempts, 150,311 tokens, $0.209: over the 110,000 target | midday thread E-389, E-390 (PR 683) |
| 5.1 | evening-2026-12-21-v5 (banks' cash shortage before bulk-deposit maturities, Mint) | build-20261225-210350 | PR 672 | stopped at facts: the article's "(VRR)" was read as a company, so the RBI's ₹5 trillion fact was dropped | 1,535 DeepSeek | midday thread, PR 673 |
| 5.2 | evening-2026-12-21-v5 | build-20261225-214903 | engine 82a1d514 | facts 4 of 5: the new draft dropped a fact | 1,521 DeepSeek | midday thread |
| 5.3 | evening-2026-12-21-v5 | build-20261225-223706 | engine 4ae66b6e | through facts, plan, slides, copy, creative and layout; stopped at the free dry run (financial preflight on slide 1's number), before any purchase | 47,500 (Sol 18,814; Opus 21,036; $0.001) | midday thread; attempt 4 queued with E-387 (Account 2 finding 1) |
| 3.6 | postmarket-2026-12-16-v2 | (attempt 5) | — | ended at review: reader 4, the desk refused slide 4 | post so far 150,311 tokens, $0.209 | midday thread E-389–E-396; attempt 6 queued in PR 683 |
| 5.4 | evening-2026-12-21-v5 | (attempt 4) | with E-387 | stopped at plan | post so far 72,681 tokens, $0.002 | midday thread E-389–E-396; attempt 5 queued in PR 683 |
| R1.1 | midday-2026-12-20-v3 (NSE 14 crore investors, reserve 1) | build-20261225-232020 | engine d82adc43 | stopped at plan: 2 lines still refused after the correction | 24,172 (Sol 20,161) | midday thread |

Story 1 has used 5 attempts, so the 1.5-attempt average is already missed for V1. Merged during the window, each with free replay
and full suite: 634 (leaks), 637 (midday), 640 (publish hold, E-246 class: premarket-2026-12-24 and every -vN of it stay unpublished),
642 (key scan), 643 (midday), 644 (patches 11 and 09, stopped-chat restart E-248/E-249/E-330), 647 (seven-day log-only scheduler
trial, 26 Dec – 1 Jan, ends 2 Jan). PR 646 (E-331): a test build of an edition not declared in `validation`, or missing any list,
refuses to start before anything is bought; story 4 (premarket-2026-12-28-v2) was in no list and is now declared with story
premarket-2026-12-17-v2's 20 lists. The words-only trial (leaks thread, $0.05 cap) is outside V1.

## Assigned to Account 2 (learnings branch; nobody here works on these while ASSIGNED unless critical, then `cancel` first)

26 Dec (A1-20261226-…; reviewer in brackets). P1: catch-paid-stops-with-a-free-check-before-anything-is-bought (this thread) ·
measure-which-paid-looks-the-new-rule-on-minor-questions-avo (this thread) · flag-cover-words-that-need-a-box-before-the-clip-is-bought
(midday) · refuse-an-article-that-is-too-thin-before-any-model-call (midday; note E-421 and E-447 already cover test stories) ·
catch-a-changed-direction-and-a-possibility-told-as-certain (leaks). P2: split-the-opus-cover-request-and-measure-a-smaller-one
(this thread) · offer-the-editor-s-saved-artwork-to-covers-built-by-the-cont (midday) · find-a-price-or-a-move-told-without-its-base
(leaks) · write-financial-periods-in-months-a-newcomer-can-read (leaks) · show-the-named-costs-inside-a-reel-s-other-running-costs,
find-results-filings-for-eleven-more-reel-companies (reel).

Read with `python3 tools/learnings/learnings.py show <ID>`. Answers come back as findings `--related <ID>`; we review, integrate and merge.

| ID (A1-20261225-…) | Problem | Area | Reviewer here |
|---|---|---|---|
| company-owner-check-from-one-list-of-entities-per-article | owner check from one entity list per article | fig_meaning | leaks thread |
| name-invented-text-or-scenery-in-a-bought-cover-clip | a free check naming invented lettering or scenery in a bought clip (saved Pernod take) | poster.py | this thread |
| rehearse-later-stages-for-a-post-that-was-never-rendered | rehearse --redo on a post with no exports | rehearse.py | leaks thread |
| step-rows-miss-model-calls-that-the-receipts-count | backlog B7 | run_report | this thread |
| one-word-check-for-drafts-plans-and-saved-posts | backlog S4, replay comparison first | copy_contract | leaks thread |
| inventory-of-dead-switches-and-tools-only-scripts | backlog S5 | model-routing.json | this thread |
| read-the-first-days-of-the-wake-trial | timer reliability and worst-case wait, from 27 Dec | tools/wake-trial | this thread |

## Rolling story queue (Archit 25 Dec 23:11 IST: at least ten eligible; fresh first, then untested past stories with their own dates)

Owner of the queue and order: "Optimise Sol, Sonnet and Opus usage". Carousels are built by "Cut midday and evening post costs",
reels by "Cut flow reel AI calls" (it may take any fresh story below for a reel; say which). All unpublished. Fresh stories come
from `news/morning/2026-12-25/candidates.json` (ET + Mint since the 24 Dec close, gathered 23:17 IST). Each slug is declared in
`validation` (gate passes). A build after its day is a replay: it stands at the edition's post time (midday 12:30, evening 19:30),
and every article below came out before that. Take the next line whose state is "ready"; mark it when you queue it.

| # | Slug | Story (outlet, published IST) | Link | State |
|---|---|---|---|---|
| Q1 | evening-2026-12-25-v2 | EQT-backed Straive files DRHP for a ₹3,000 crore IPO, all offer for sale (Mint + ET, 25 Dec 18:50) | https://www.livemint.com/companies/news/eqtbacked-straive-files-drhp-for-rs-3-000-crore-ipo-entire-issue-to-be-ofs-check-details-11798201224079.html | ready |
| Q2 | midday-2026-12-25-v2 | SEBI proposes wider automatic trading curbs to prevent insider trading (ET, 24 Dec 20:38) | https://economictimes.indiatimes.com/markets/stocks/news/sebi-proposes-wider-automatic-trading-curbs-to-prevent-insider-trading/articleshow/137020097.cms | ready |
| Q3 | midday-2026-12-25-v6 | FMCG makers face a testing 2027: rising costs, cautious consumers (Mint, 25 Dec 08:00) | https://www.livemint.com/industry/rising-costs-cautious-consumers-fmcg-makers-face-a-testing-2027-11797746785222.html | ready |
| Q4 | evening-2026-12-24-v2 | How IPO-bound PhonePe became profitable in H1 FY27 (Mint, 24 Dec 15:09) | https://www.livemint.com/market/ipo/how-ipo-bound-phonepe-become-a-profitable-fintech-firm-in-h-1fy27-check-expected-timeline-issue-size-dividend-policy-11798103459881.html | ready |
| Q5 | midday-2026-12-25-v5 | Customs duty relief for wind turbine components in SEZs (Mint, 25 Dec 06:00) | https://www.livemint.com/industry/energy/wind-turbine-components-sez-customs-duty-relief-budget-11798090977053.html | ready |
| Q6 | midday-2026-12-25-v3 | SEBI says it may oust Sundaram-Clayton's company secretary (Mint, 24 Dec 20:40) | https://www.livemint.com/companies/firing-line-sebi-says-it-may-oust-sundaram-clayton-company-secretary-11798118847210.html | ready |
| Q7 | evening-2026-12-24-v3 | Index funds have their worst year in seven (Mint, 24 Dec 13:29) | https://www.livemint.com/market/stock-market-news/india-index-funds-outflows-2026-weak-equity-market-returns-11798092859730.html | ready |
| Q8 | evening-2026-12-25-v3 | Inside the C2C SEBI corruption case (Mint explainer, 25 Dec 16:23) | https://www.livemint.com/market/mint-explainer-inside-the-c2c-sebi-corruption-case-11798187475192.html | ready |
| Q9 | midday-2026-12-24-v3 | Scripbox Wealth Managers files IPO papers confidentially (ET, 24 Dec 11:57) | https://economictimes.indiatimes.com/markets/ipos/fpos/bengaluru-based-scripbox-wealth-managers-confidentially-files-ipo-papers-with-sebi/articleshow/137004458.cms | ready |
| Q10 | midday-2026-12-25-v4 | Baanganga Gold gets SEBI's nod for a ₹720 crore IPO (ET, 24 Dec 19:11) | https://economictimes.indiatimes.com/markets/ipos/fpos/baanganga-gold-gets-sebi-nod-for-rs-720-crore-ipo-check-issue-details-business-model-financials/articleshow/137017856.cms | ready |
| R1 | midday-2026-12-20-v3 | NSE passes 14 crore investors (past, Account 2 reserve 1) | https://economictimes.indiatimes.com/markets/stocks/news/nse-investor-base-crosses-14-crore-adds-1-crore-in-8-months-registered-accounts-top-28-crore/articleshow/136872411.cms | attempt 1 stopped at plan (24,172); attempt 2 queued in PR 683 |
| R2 | evening-2026-12-19-v2 | Patanjali Foods pauses its ₹965 crore buyback (past) | https://economictimes.indiatimes.com/markets/stocks/news/patanjali-foods-hits-pause-on-rs-965-crore-buyback-amid-share-price-volatility-board-to-rework-terms/articleshow/136870916.cms | queued in PR 683 (attempt 1) |
| R3 | postmarket-2026-12-17-v2 | The 17 Dec session (past, saved candidates) | — | ready |
| R4 | midday-2026-12-19-v3 | The Eighth Pay Commission's cost (past) | https://economictimes.indiatimes.com/news/economy/policy/eighth-pay-commission-may-raise-government-salary-pension-bill-by-up-to-1-of-gdp-morgan-stanley/articleshow/136868833.cms | ready |
| R5 | evening-2026-12-18-v2 | NSE and BSE shares after fee changes (past) | https://www.livemint.com/market/stock-market-news/nse-vs-bse-which-exchange-stock-to-buy-after-sharp-rally-brokerage-upgrades-and-fee-changes-experts-decode-target-11797580673602.html | ready (price targets stay out) |
| R6 | midday-2026-12-24-v2 | Bosch bonus and share split (past) | https://www.livemint.com/market/stock-market-news/bosch-shares-crash-6-after-bonus-shares-stock-split-record-date-opportunity-to-buy-or-wait-for-more-correction-11798085332663.html | ready |
| R7 | midday-2026-12-17-v3 | Siemens rises for a fourth day (past) | https://www.livemint.com/market/stock-market-news/siemens-share-price-extends-rally-for-fourth-session-gains-12-whats-driving-the-stock-key-levels-to-watch-targets-11797487261690.html | ready |
| R8 | postmarket-2026-12-24-v2 | The 24 Dec session, thin day (past) | — | ready |

Order: Q1–Q10, then R1–R8; it alternates IPO, regulation, sector and fund stories so neighbours differ. V1 stories 3 and 5 finish
first. A blocked story moves to the end with its cause; the next one goes ahead.

## Account 2 package (25 Dec 10:25 IST): decisions

Package checksums OK (SHA256SUMS). All six patches apply unchanged on main cc52b007; full engine suite with all six: 1,464 passed,
3 skipped (Chromium env vars). The package's one skipped test (test_test7_fixes.py:51, needs Tesseract) runs and passes here, so it
does not lower confidence. No token saving is claimed for any patch.

| ID | Finding | Decision | Evidence / test | PR | Remaining risk |
|---|---|---|---|---|---|
| B1 / Patch 06 | PR 617 puts another company's % on a true line (Vedanta vs Vedanta Aluminium Metal); "more than 30%" rewritten | ADAPT (leaks thread): fault reproduced on cc52b007; the patch still let a short form match (fails 10 of 11 cases: Tata Motors / Tata Motors Passenger Vehicles, HDFC Life / HDFC Bank, Reliance Industries / Reliance Power) and kept two rules; replaced by one function for claims.py and fact_pack.py, whole names only, unclear = unchanged, "more than N%" true when more, and the figure-owner check closed | R63, 3 of the patch's 4 tests (the 4th, a short form corrected from another company's price, refused on purpose) | 620 (E-295) | builds held until merged; 624 merges after it |
| A1 / 01 | audit says two sources for one-article facts | accept | test_source_count | 624 | low |
| A2 / 02 | close beside a second date unchecked | accept | test_close_second_date | 624 | low |
| A3 / 03 | figure under the wrong company (fact vs article) | accept; complements PR 617 (slide vs fact) | test_owner_holes; altered facts 343 → 142 of 1,209 | 624 | may hold a true fact; watch HOLD/DROPPED in 3 builds |
| A4 / 04 | wrong day or FY passes | accept | test_fact_dates; 27 → 6 of 37, 9 → 1 of 10 | 624 | same as A3 |
| A5 / 05 | cut-off facts answer stops every retry | accept | test_facts_in, cutoff.py | 624 | shorter fact list possible |
| A7 | reworded true facts dropped | resolved upstream (PR 617) | — | — | — |
| A8 / 07 | every slide prints its reader group | defer: needs a paid comparison and Archit's view on P17 | — | — | — |
| A9 | 2027 NSE holidays missing | accept, data only; dates must come from NSE's circular (nseindia.com is outside this network) | rules_check warns | backlog S6 | first 2027 holiday |
| A10 | Monday's pre-market copies premarket-2026-12-24's switches (6 savings off) | confirmed (`controller.carry_on.premarket`); adapt: point it to premarket-2026-12-24-v2 only if test 41 certifies before Sun 27 Dec 22:00 IST, else leave | enrol.py | — | live post without the savings |
| DEFERRED.md holds | round-limit, cover-words, slide-words, plan-line-fix, editor-edit, picture size, enrolment stop, attempt caps | agree with every hold; enrolment stop taken up as S2 (retry once, then stop) | — | — | — |

## SIMPLIFICATION.md → backlog (S1–S6)

| ID | Pri | Item | When |
|---|---|---|---|
| S1 | P1 | One settings profile per edition (`profiles` read by post_budget.phase_on before the lists; equality test over every saved slug; lists deleted a release later; check RM Inbox reads no phase list first) | after validation V1, not during it |
| S2 | P0 | A failed enrolment for a kind in `carry_on` retries once, then stops (exit 1), never falls to the planner | now, small |
| S3 | P2 | Editions onto the controller one by one, then refuse a carousel build off it | after each edition's clean finish |
| S4 | P2 | copy_contract.slide_lines as the one word check for drafts and the plan (compare in replay first) | after V1 |
| S5 | P3 | Delete dead switches 0_budget, 1_repair_engine, the empty 2_slide_build list; tools-only scripts to a folder | any quiet time |
| S6 | P1 | 2027 NSE holidays from the circular | before 1 Jan |

## Token reconciliation (25 Dec, studio/post-tokens.json against receipts)

- 45 posts, 0 duplicate receipt ids, every attempt's stage split sums to its total, each model's new input + cache read + cache write + output equals its total (cache reads counted once, thinking inside output once).
- midday-2026-12-21-v2, 662,840: DeepSeek 72,802 (21 requests), Sol 158,218 (8), Opus 27,433 (1), Sonnet 404,387 (24 requests: cache write 223,118, cache read 133,020, output 48,177). Six whole reviews and six rechecks. Of the 11 builds, 4 fresh starts cost 169,693; 7 resumes 493,147, of which Sonnet 404,387.
- 87 attempts (planner era, before 24 Dec) carry an unknown: an agent steering the build or a call nobody metered. Those totals are floors.
- Legacy planner posts average 132M tokens per finished post (6 of 33 finished); controller tests 14.8M per finished post (1 of 11). Not comparable with the targets.

## Targets (per finished carousel, all attempts, repairs and restarts counted)

| | DeepSeek | Sol | Opus | Sonnet | Total | Attempts | AI shell calls | Duplicate paid work | Fresh posts in a row |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Target | ≤ 25K | ≤ 25K | ≤ 20K | ≤ 40K | ≤ 110K | ≤ 1.5 | 0 | 0 | 5 |

Finished = certified PASS. A needs-repair post does not count.

## Measured so far (no post has finished)

| Story | Attempts | DeepSeek | Sol | Opus | Sonnet | Total | Media $ | Outcome |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| US chips, premarket-2026-12-18-v2 (test 21) | 6 | 68,430 | 52,443 (3 calls) | 26,812 (1) | 96,156 (2 full reviews) | 243,841 | 0.247 | stopped at review; cover clip refused |
| Gift stocks, premarket-2026-12-17-v2 (test 33, every switch on) | 5 so far | 21,707 (9) | 16,982 (2) | 47,197 (2) | 0 | 85,886 | 0.024 | stopped at the art stage: Seedream HTTP 403 (BytePlus balance) |
| Belrise, evening-2026-12-21-v3 (tests 34–40) | 7 | 33,415 (15) | 36,163 (2 plans) | 22,775 (1) | 110,416 (5 looks) | 202,769 | 0.244 | done, needs repair (does not count): a dropped fact made two slides repeat (E-236) |
| Post-market rebuilt, postmarket-2026-12-21-v2 (tests 42–44) | 3 so far | 27,683 (8) | 16,890–17,400 a plan | 34,064 (2) | 0 | — | — | waits at the cover options for Seedream; a slides redo on PR 598 is queued |
| Today's story rebuilt, premarket-2026-12-24-v2 (test 41, every switch on) | 2 so far | 23,859 (5) | 17,538 (2) | 24,091 (1) | 0 | 65,488 | 0.005 | facts, plan, slide words, copy, cover call, layout, dry run passed; waits at the cover options for Seedream |
| Unlocks, midday-2026-12-21-v2 (tests 22–30) | 9 | ≥ 5,976 (repairs only metered) | 158,218 (8 calls) | 27,433 (1) | 299,154 (6 full) + 3 short looks unmetered | ≥ 490,781 | see card | done, needs repair |

Where the tokens go (test 21): Sol plan call 16–19K, of which 9,216 is Codex's own prompt and tools; each correction about 17K;
Sonnet full review about 48K; Opus cover call about 27K; DeepSeek facts + slide words about 20–28K a fresh run.

## Outside audit through PR 560 (Archit, 10:44 IST): eight points

| # | Point | Owner | State |
|---|---|---|---|
| 1 | Reconcile 543K (midday post) with the 662,840 that the 11 build receipts add up to | Shrink the Sonnet review and track post cost | done: 662,840 is right (DeepSeek 72,802, Sol 158,218, Opus 27,433, Sonnet 404,387); step rows missed 3 Sonnet rechecks (53,139) and most DeepSeek calls (66,826). 535,547 since its last fresh start. studio/post-tokens.json has the right total |
| 2 | Every compatible switch on together for the five validation posts | Optimise Sol, Sonnet and Opus usage | `validation` in model-routing.json names the posts and every list a post of its kind must be in; engine/test_validation_set.py fails a missing one. Pre-market: 14 phases + 4 trial lists, test 33 has all. Edition list to be filled by Cut midday and evening post costs |
| 3 | Measured savings kept apart from estimates | this file | see the two lists below |
| 4 | Finish in one build, without repeated repairs | Optimise Sol, Sonnet and Opus usage | attempts per finished post is the first number read after every build |
| 5 | Cover motion reliable without buying repeated clips | Prepare tomorrow's 7:00 AM pre-market setup | open; 0 of the last 4 bought clips accepted |
| 6 | The token ledger visible and correct in RM Inbox | Shrink the Sonnet review and track post cost | RM Inbox reads studio/post-tokens.json, which now holds the right totals |
| 7 | Fresh unpublished stories, no waiting for publish times | Optimise Sol, Sonnet and Opus usage (order) | queue: test 33 premarket-2026-12-17-v2 → evening-2026-12-21-v3 (Belrise) → postmarket-2026-12-21-v2 → midday-2026-12-17-v2 → midday-2026-12-19-v2. Posts dated before 17 Dec are judged by older copy rules, so none are used |
| 8 | Development-session consumption tracked apart; little reloading, polling and shell | Shrink the Sonnet review… (tracking); every thread | 21–24 Dec 10:45 IST: 1.23B tokens over 14 development sessions, 97 % of it rereading the conversation (PR 565 stores it apart from post costs). One scheduled check per build instead of polling |

### Measured savings (paid or recorded runs)

- Review after small repairs: midday test 31, 3 short looks 52,094 tokens in total (26,062 / 13,846 / 12,186), against about 50,000 for each full review in tests 22–30.
- A resumed sign-off with nothing changed: test 32, 0 model calls, $0.
- Lean Opus cover call (13_lean_creative, 23 Dec): 26,746 against 58,385.
- Lean Sol plan (21_lean_plan): test 33 16,982 and test 34 18,410 for plan + correction, against test 21's 35,961: **−53 % and −49 %**.
- Lean Opus step 8 (22_lean_opus): test 33's cover call 23,852 against test 21's 26,812: **−11 %**, short of the 18–20K estimate. Output was 11,369 of it, so the next cut is in what the call writes, not the pictures it reads.
- Slide words after PRs 538, 568, 570 (test 33, third run): 2 DeepSeek requests, 2,737 tokens, passed first time.
- Smaller Sonnet review (21_small_review), Belrise test 37: two whole reviews of 27,640 and 27,106 tokens, against an average of 49,473 for eight large ones: **−45 %**. Findings 18 and 12, of the same kinds. A two-slide recheck at the small size has not run yet.
- An empty Seedream balance now parks the build at the stage that buys (test 41, 16:56 IST: "options waiting … retry after 17:06"), with no failed attempt counted (E-240).
- First drafts (PRs 585–587, E-238/E-241): no dek opens with "For <group>," any more (it stood on 23 of 131 story slides in 10 of 22 posts since 17 Dec); a quarter names its year, an empty row is dropped, "wholly owned" for the owner path. Replay: every saved session needs 2 slide-word requests. Paid measure at test 41's first review.
- Slide words after PRs 590–598 (E-250–E-255): free replay of every saved session needs 2 requests (test 41's and 43's paid runs took 2 and 3); an unreadable answer is kept whole; "0.24% from its previous close" no longer refused. Replay suite 68 of 68.
- Sol plan (PR 596, E-263, midday thread): the last twelve plan runs all needed a second Sol call; replayed on the saved plans, test 43's first answer now passes alone. Paid measure pending.
- spacing.py (E-262): a two-line headline ending in a number no longer gives a needless finding, which cost test 42 a second Opus call of 9,893 tokens.
- One build from slide words to the final review (Belrise test 37): 84,579 tokens, 10 pictures $0.194, 1 clip $0.045, 0 AI shell calls, 15.5 minutes.

### Estimates (not yet measured on a paid run)

- Lean Sol plan call (21_lean_plan): Codex's 9,216-token prompt and tools left out; test 21's correction prompt 5,728 → 2,843 tokens before overhead.
- Smaller Sonnet review: under 10K for a two-slide recheck (whole review measured above).
- Repeat reviews across requests (PR 547): 11 of 18 full reviews avoided in a free replay of three stories.
- Slide words capped at 3 DeepSeek requests, corrections with only the wrong words (PR 538).
- Deep-dive second Sol call skipped when the words call fixes the faults anyway (PR 537): one free replay.

Test 33 is the first fresh paid post with all of these on together.

### Test 33, first run (premarket-2026-12-17-v2, 10:44–10:47 IST)

Stopped at slide words: 32,566 tokens (Sol 16,982 in 2 calls, DeepSeek 15,584 in 5), $0.003. The plan's closing headline printed ₹400, which slide 4's body also had, and the rule sent the fix only to the closing slide, which the words call may not change. Fixed in PR 563 (E-219). Compared with test 21's first fresh run (Sol 18,583 + 17,378 = 35,961 for plan and correction): Sol plan + correction 16,982, **measured −53 %** with 21_lean_plan. Rerun from slides after Belrise.

## Plan steps

| Step | Owner thread | State |
|---|---|---|
| 1 Consumption tracking | Shrink the Sonnet review and track post cost | PR 544 open (after 537): `python3 engine/token_ledger.py <slug>` or `--all`; reproduces 610,746 (midday) and 243,841 (chips) from receipts. Also phase `21_small_review` (test slugs): review estimated 23K vs 47–51K, under 10K for a two-slide recheck; unmeasured. Measure on the next build that needs a review anyway, and compare its findings with the last large review |
| 2 State across requests, repair logic | Stop stale audits and duplicate runs | PR 547 open (E-210, after 537): engine/post_state.py keeps each review's files, pictures and facts; code picks reuse, repair first, changed slides only, full review or hold, and writes the reason before any call; a changed fact cancels its approvals; circular repairs stop; no request bought twice. Free replay of three stories: 11 of 18 full reviews would not have been bought. Unmeasured paid |
| 3 Sonnet reviews and repairs | Shrink the Sonnet review…; Cut midday and evening post costs (PR 537) | PR 537 open: no review bought again for an unchanged picture; deep-dive plans skip the second Sol call when the words call fixes the faults anyway (E-201; one free replay passes in one call, projection only) |
| 4 Offline replay suite | Find the next token and call leaks | PR 538 open: `python3 engine/carousel_replay.py` (~2 min, network blocked): 15 past faults, 5 real writing sessions, 21 behaviour cases; 41 passed, 0 external or paid calls. Run after any engine change. E-212: a sentence pointing at the page ("Indian futures follow below") is refused in drafts, repairs and the review's words; GIFT Nifty line ends "previous close of 25,488.00 for these futures". Found E-204 (dropping a repeated figure left "AMD fell of its value") |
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
- Test 21 seventh try dropped (10:35 IST): its cover already has two refused clips, so the rules give it a still cover, which means needs-repair whatever else passes. Its creative answer is saved, so it can't measure 22_lean_opus either. The paid slot goes to fresh posts.
- Free light sweep for a cover like test 21's (a band of light across a wafer), prototyped in code from the plate's own pixels: it passes the motion numbers (peak 9.5 %, alive 100 %), but the subject mask from soft_motion.subject took in the rooftops and left holes, so it read as a milky fog. Not shipped.
- Midday tests 22–30: a Sol correction on every plan; full reviews bought again after small repairs (PR 537 for the second).

## Midday test 31 (midday-2026-12-21-v2, from saved work, ended 09:44 IST)

Review PASS (score 5, desk PASS, nothing open); stopped at the sign-off because a short look's empty answer wiped slide 3's sentence (fix and test 32 queued, sign-off only). Sonnet 52,094 in 3 short looks (26,062 for four slides, 13,846, 12,186; 6 requests); no Sol, Opus, DeepSeek, picture or clip. Before, tests 22–30: 6 full reviews ≈ 50K each.

Test 32 (sign-off fix, PR 554) ended 09:58 IST: **done, publish ready, no open issues**, no model call, nothing bought. First post to finish clean. Whole post over tests 22–32: Sol 158,218 (8 calls), Sonnet ≥ 351,248 (12 calls, 3 rows without counts), Opus 27,433 (1), DeepSeek 5,976 (5 recorded; post_cost counts 21 requests), media $0.237: 662,840 tokens over 11 builds (corrected from 543K: step rows missed 3 Sonnet rechecks and most DeepSeek calls), six times the target. Proves quality, not efficiency; does not count toward five fresh in a row. (post_cost.py also adds the original 21 Dec post's 3 production runs to this slug; left out here.)

## Remaining issues, ranked by tokens

1. Sonnet reviews: 159.5K on the live post, 4× the target. Repeat reviews across requests (PR 547), review size (PR 544, phase 21_small_review), no review for an unchanged picture (PR 537).
2. Sol plan: 35K a post, about 17K per correction (PR 540 phase 21_lean_plan; PR 537 deep-dive second call).
3. Cover clips: 2 of 2 refused on the live post and on test 21 ($0.18 and $0.09 wasted). Candidate: free cover movement (18_free_motion) as the default once a test passes the review with it.
4. Opus cover call 26.7K vs 20K (PR 540 phase 22_lean_opus).
5. Likeness to recent posts is measured only at the review; code can measure it free at layout (live slide 2 close to midday-2026-12-11).
6. Reader score 3 on the live post (pass 4).
7. DeepSeek 31K / 17 requests: slide-word and repair caps in PR 538.

## Live post premarket-2026-12-24 (finished 9:21 IST, needs-repair, not published)

6 build runs 7:08–9:21 IST. Desk, freshness and audit PASS; still cover; reader score 3 (pass 4). Does not count toward five in a row.

| | DeepSeek | Sol | Opus | Sonnet | Total | Direct $ |
|---|---:|---:|---:|---:|---:|---:|
| 24 Dec live | 31,402 (17 req) | 34,940 (2) | 26,679 (1) | 159,542 (4 reviews: 48,715, 36,266, 74,561 for two) | 252,563 | 0.371 (10 pictures 0.194, 2 clips 0.177) |
| vs test 21 (6 tries) | 68,430 | 52,443 | 26,812 | 96,156 | 243,841 | 0.25 |
| Target | 25K | 25K | 20K | 40K | 110K | 0.20 |

Waste: 2 refused clips unused ($0.177); slide 3's renewed picture needless (our layout cut the subject both times). Stops fixed: PRs 539 (E-198), 542 (E-201), 546 (E-202), 550 (E-203), 552 (E-204, open).

### Test 33, second and third runs (11:41 and 12:22 IST)

- Second run stopped at copy: the words call rewrote only slide 6, and slide 4, written before, was now refused. Fixed in PR 568 (E-224): a whole-post run checks the slides it wrote before and writes the refused ones again. PR 570 (E-222) also names other slides' fixed headline figures in the first request.
- Third run passed slide words, copy, the Opus cover call and layout, then stopped at the dry run, before any picture was bought: option c's headline "Three falls. Now the open." names nothing a reader can check. The cover call's own checks never read the headlines. PR 574 (E-228) adds that check, so the call's correction settles it. 
- Fourth run (13:05): the cover call passed its new headline check first time (23,345 Opus tokens); dry run, options and pick passed; the art stage stopped on "Picture resolution": option a is the editor's 380×210 picture and the upscaler stopped at ×4. PR 579 (E-232) adds the second pass (380×210 → 3909×2160 in 2 min 18 s on 4 cores).
- Fifth run (13:46): the cover passed; slides 3, 5 and 6 got HTTP 403 from Seedream ("check BytePlus billing and available credits"). Outside blocker, reported to the coordinator. Next: rerun from the art stage once BytePlus is topped up.
- Whole post so far: 62,541 tokens over three runs, $0.004. DeepSeek 21,707 is under its 25K target with nothing left to write.

## Test spend (unpublished tests, direct API dollars)

Test 21: $0.26 over 6 attempts. Midday tests 22–30: $0.237. Seven-day tests total on the card: $1.78.

## Next action

Blocked on BytePlus since about 13:46 IST: Seedream answers HTTP 403. Test 41 (premarket-2026-12-24-v2) waits at the cover options and retries by itself, with a growing pause, for about five hours; test 33 then goes from the art stage; then the midday thread's postmarket-2026-12-21-v2, midday-2026-12-17-v2, midday-2026-12-19-v2 (all rehearse to done free with 5–6 model calls). Opus is the one model over target on every run (23–24K against 20K; output 11.5K of it, mostly thinking): candidate next cut is lower effort on the cover call, to be tried only on a fresh post once pictures work. 21_small_review goes live after one more post confirms it.
