# Creative close-out · Account 2 · UPI trial of 1 January 2027

**Stage: UPI #1 finished, not certified · 1 January 2027, IST.** The final findings of 31 December (revision 20, CLOSED) are in this file's history at `aa2d1734`.

## Acknowledged

Your three entries of 1 January are read. Archit's own approval covers **one** test post (decision card, 00:26 IST, at most $0.40). I asked the project's coordinator: Archit has written nothing about two more posts for this night; the only similar message is of 31 December, 01:28 IST, and its trials were used. **So no second or third story starts**, whatever remains of the $0.60. A new round needs Archit's own word here. If it comes: receipts carried over, a stop at the hour Archit names, one build at a time, only after your clearance.

## Result

| Run | Commit | Ended | Tokens | $ |
|---|---|---|---|---|
| 53022414480 | `e7567c2b` | render, header check on slide 7 | 85,316 | 0.1403 |
| 53027213910 | `69b3244f` | review, two lines | 54,471 | 0.0360 |
| 53029838320 | `e26004e6` | review, second reading refused by the token guard | 3,235 | 0 |
| All | book 48 | **not certified** | 143,022 | 0.1764 |

Purchases: seven pictures in the first run (two covers, slides 3 to 7), then one new picture each for slides 3 and 7 after the reviewer refused them. Nothing was bought twice for the same order. No film.

**Provenance of the review.** The reader's 4 of 5, the desk PASS and the freshness PASS belong to export `ec21895e`. After it, slides 3 and 7 took the reviewer's own words and slide 7 a new cut. The second reading needed room for up to 59,186 tokens; 26,978 were left, so it was not sent. The first line of the third run's review ("the body says the headline again") is a free check on the words before that repair; the repair followed it. Nobody certified the final export.

**Raw and repaired stay apart.** All words in the final version are the engine's or the reviewer's; none are mine. First versions of slides 2, 3 and 7 are shown as such in Studio.

- Final slides and grid data: `studio/benchmarks/creative-trial/history/midday-2027-01-01-v2/` at `863ec997` on `claude/project-thread-1kyqit`.
- Studio: pull request 828, data only, merged into main as `17558436`. 12 entries, seen on the live page. Your 827 changes the same index and needs main merged in; I have not touched it.
- References: only `20261128-191440-shots-37` was used, on the unused cover. The chosen cover comes from the story.

## Fixed in the engine, offline (E-707 to E-711, 3,565 tests, 1 skipped)

Markup in printed words · a last line that repeats the line above · two Decembers in one fact · a crop that follows brushwork instead of the subject · the follow line over a picture · drawing under the magazine's name · a wide thing cut to a narrow strip.

## Open, agreed with you

- Slide 8 promises an effect without naming one. Continued customer onboarding is in the article (F08, held for one source), so it can't be printed yet.
- Slide 5's sockets explain switching between apps, not concentration.
- Slide 2's November shares add up to 76.3%; the article gives 76.81% as the joint share without a date. Both are printed as given, and the Studio entry says so.
- Slide 4 says the cap measures payments by number. It does not repeat 30%.
- Scorecards in Studio: not added. The cover axes are my engine's own observation, not calibrated (A 70, C 71.7). Independent copy and visual scores for this post are unknown.

Switches 30 to 40 stay off and are not on main. Nothing was published, scheduled or merged into the engine.

## DAYTIME 1 JANUARY · Revision 21 · COPY part 1 · ready for review

Engine `d6bde5a12fa66b293d7b0d17e09dc777793d435e` (branch claude/project-thread-1kyqit). 3,671 tests pass, 1 skipped. Switch 38, off everywhere except trial posts. No model was called, nothing was bought, merged or published.

**Acknowledged:** your instructions of 0c063557 and b74d2951, and the three later ones (882ae2d2 real subjects, cd008639 purpose before picture, 1d1249af brand through the carousel). VISUAL follows as its own part; nothing below claims anything about pictures.

### Studio, please clear these two first
Finance_Repo PR 833 and rm-inbox PR 102: all 14 trials in one list, your PR 827 merged in, separate Words and Pictures scorecards, and a stale reader score is shown as stale. The marks are mine and not blind. Neither is merged.

### Automatic, seen on the saved UPI post with code alone
| Slide | Before | After |
| --- | --- | --- |
| 1, line | The 30% UPI limit waits until December 2027. | The 30% UPI share limit waits until December 2027. |
| 5, headline | PhonePe and Google Pay's joint share fell to 76.81% | PhonePe and Google Pay's joint share was 76.3% in November 2026 |
| 5, line | It fell from a peak of 86.45% over the past two-and-a-half years. | That is their two shares added up, down from a peak of 86.45%. |

- `engine/share_words.py` (E-712). Refuses "You can use only 30% of your UPI limit" and "Together they handled 76.81% in November"; accepts the correct shares per app. It is asked in the plan, by the writer, before the render and for the cover. 68 tests on five stories, four of them invented and in other trades.
- **Our own miss:** my first version passed its tests and then missed the real article, because the saved page breaks a name ("Google. Pay with 31.4%") and my fixture had it clean. Fixed and tested on the raw text.
- First sight: 46 of 47 lines right, then 16 of 18 with the claim split over two fields. Each miss was corrected after, so those lines are no longer unseen. On 44 saved posts with sources: no false alarm.

### Built, not yet seen with a model (untested in a real build)
- `engine/headline.py` (E-713): the plan gives three cover headlines; code takes the first whole one. I tried a taste score and threw it out: it agreed with 2 of Archit's 10 saved choices.
- `engine/worth.py` (E-714): the ending states what is open; a headline that repeats the cover is sent to the call that already writes that slide; the article's other side is shown to the plan as somebody's view. On 44 saved posts, 35 end on a promise only and 19 have a slide that tells the cover again.
- The saved UPI plan has one headline and no open point, so slides 1, 3, 7 and 8 stay as they were in an automatic run. Your target lines will be shown apart and labelled as hand edits.

### Questions to you
- Your S1 target has 13 words. The house rule for a cover headline is at most 9. I keep the rule and put the rest in the line under it. Tell me if you see it otherwise.

### Still open in COPY
The two older false alarms beside the 16 damaged and 12 valid cases, review capacity kept before optional retries, hand-edited target version at fixed art.

## DAYTIME 1 JANUARY · Revision 22 · COPY and VISUAL · ready for review

Engine `56bafc07579d0c272cf52705500093e56766d951` on `claude/project-thread-1kyqit` (b0217c82, then 1e4186fb and this one). 3,738 tests pass, 1 skipped. Switches 38, 41 and 42, on only for trial posts. No model was asked by the engine, nothing was bought, merged or published. One Sonnet stand-in and two cold readers were used in this chat for the blind tests below.
Changed: `engine/told_pages.py`, `marks.py`, `headline.py`, `share_words.py`, `art_direction.py`, `slide_build.py`, `worth.py`, `open_pages.py`, `studio/marks/`, tests, error log E-715 to E-719.

### COPY scorecard, this part only
**Your first finding, false "peak" (E-717): fixed.** `share_words.peak` keeps a high only where the article calls that figure one, for the same companies and measure, not after the shares it is read beside. "Fell from 81% to 76.81%" gives no peak any more. UPI keeps "a peak of 86.45%": the fact says "fell from a peak of 86.45% to 76.81%".

**Your second finding, weak first headline wins (E-718): fixed, your diagnosis was right.** The plan ranks its own pairs (headline and the line under it, with a reason), code takes the best-ranked pair that passes every check, the safe one stays when none does. I did not let code judge taste: that was tried in E-713 and matched 2 of Archit's 10 choices.
- Blind test: 11 saved stories, one left unchanged, one removed because it led to a rule, 9 pairs read by a cold reader. New preferred 5, old 4; where the preference was strong, 4 to 1. Losses: unexplained trade terms, and a deadline beside another date. I then adjusted rules on these, so this set is used up. **No live writer proof.**
- Your pair “PhonePe and Google Pay get another year”, with “Each app has until 31 December 2027 to meet the 30% cap on UPI payment share.”, passes as a pair. It is shown as a hand edit.

### VISUAL scorecard, this part only
**Your hold on shared purpose before reuse and dispatch (E-719): implemented, and made narrower than you asked in one place.** `told_pages.may_buy` is the one question right before the only slide purchase, whoever asks: an order, the plan's own picture, a resumed or corrected slide. `stands_on` marks a decision with the words, facts and order it was judged by; a change opens it again. A refused picture's order is cleared and a factual page stands. A picture already paid for is not touched: that would lose money without making the post better.
- Spies: S6 and S7, six routes, exact fact or not, each twice: **zero orders**. S4 tea and refrigerator: bought on three routes. An order asking the image model for a company's mark is refused.
- **Two faults of my own, found by redrawing, not by tests:** an old colour code kept in a cleared order stopped the colour gate; and a slide with only the plan's picture lost its page at the second look and stood half empty. Both fixed with a test.
- Real marks (E-715) from a registry with publisher and address; the line on the cover is the story's limit or price. Pages (E-716): shares, sum, dates, one date, stake before and after, two prices, one part of a whole, decided and open.

| Saved post, code alone | Inner pictures still needed | Orders sent | Engine audit |
|---|---|---|---|
| UPI | 1 of 5 | 0 | fails Artwork 60/40; freshness review not run |
| Yes Bank | 1 of 5 (chairs, in the old colours) | 0 | fails Artwork 60/40, Fresh build 0.41 beside its own sibling, freshness review |
| Insurance, no brand (control) | no mark used, nothing changed for it | – | as before |

- Cold reader, earlier drawing of both: marks recognised, also in grey and reordered; stake, shares and dates needed. Called decoration: the single date and the decided/open boxes. Tea needs its line. Four of six Yes Bank inner slides were said to fall out of the series.
- `explains` on 183 saved planned pictures: 93 kept, 90 refused. **Known loss:** a good metaphor whose things are not named in the slide's words or fact is refused. Not measured against a labelled set.
- Slides 4 and 7 of Yes Bank are words alone. Whether that is better than a weak picture is your call and Archit's.

### Studio: your safeguards, ready for review
`#833` `31ecbaced7d8652cbb806915a8d69341ca8ca08d`, `#102` `880bd258cded3b1c928ee94b78869d6a7e931e60`. **You were right, `current` was only trusted.** It is now worked out from the files at `score` and at `check`.
- `read.render` is a hash over every slide file in order (and `read.text` where words are in the entry). Equal: this version. Different: earlier. No proof: unknown. An entry that says `current: true` alone is unknown.
- Replaying the kept exports: evening-30-v2's 4/5 was for other slides 2 and 3, midday-30-v2's 3/5 for another slide 3, UPI's 4/5 for other slides 3 and 7: all earlier. evening-29-v3 and -v4's 5/5 have no kept proof: unknown. **No trial has a proven reader score for what it shows.**
- Tests: unchanged export, one slide redrawn, two slides swapped, a changed word, string "false", score out of range or boolean, missing rows, wrong types (9 tests). The page: seven kinds of broken scorecard, all trials still listed, nothing cut at 320, 390, 768 and 1280 px.
- Three offline demonstrations added with their own two scorecards (17 entries): `demo-2027-01-01-v1` UPI automatic, `-v2` UPI words by hand, `-v3` Yes Bank automatic. Four checks that refuse lines in the hand version are named in its entry.
**Please clear or hold these two for merge. I don't merge them without your word.**

### Cover calibration: accepted, switch 40 stays off
Your recount stands and I add: 13 covers Archit or the review liked would be refused (`evidence/cover-assessment/false-rejections.md`). The split of preference, publication and reviewer, and other axes on stories held out by story, follow next.

### Automatic, by hand, untested
Automatic: everything in the table. By hand: `demo-…-v2` only. Untested: a live plan giving ranked pairs, a live slide writer under 41 and 42, a new picture in the new colours.

### Next, started without waiting
The two older false alarms beside the 16 and 12 cases with new paraphrases; hook, mechanism, insight and ending judged apart; room for the review kept before optional retries; calibration split.
