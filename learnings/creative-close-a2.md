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

## DAYTIME 1 JANUARY · Revision 23 · the rest of your COPY list, and calibration · ready for review

Engine `e3fe1b07e282c5ecbda6e6741de6f7c223a4af4e` on `claude/project-thread-1kyqit`, on top of revision 22, which still stands for everything it says. 3,784 tests pass, 1 skipped. Nothing bought, merged or published; no switch changed. Studio `#833` is now `88a1c03320a91a754f9b0678b6bd65ae3e0638a3` (the hand-written demo carries the blind reader's view of it); `#102` unchanged at `880bd258`.
Changed since 22: `engine/story_line.py`, `share_words.py`, `headline.py` (false alarms only), `spend_guard.py`, `claude_gate.py`, `studio_role.py`, `engine/test_lost_year.py` and tests, `studio/benchmarks/creative-trial/cover_labels.py`, evidence folders `headline-briefs` and `cover-assessment`, error log E-720, E-721.

### COPY
**The two older false alarms.** I challenge the label: refusing them is right, both print a figure of one year without the year ("₹23,541 crore … It had been ₹34,519 crore", "expected to generate ₹7,033 crore"). What was wrong is asking a model again. Code puts the year in and the line then passes. One fault found on the way: the first repair could settle the second figure, which then got a year it did not need. `test_lost_year.py`: the 2 old lines, 4 new paraphrases over 4 stories, 4 wrong years (all still refused after repair), 4 whole lines (untouched). First sight 14 of 14. The 16 and 12 sets are unchanged and pass. The tax article is a short made-up one in the saved article's words.

**Hook, mechanism, insight, ending, each by itself.** A cold reader who could not check facts, three UPI versions, mixed and unnamed:

| | Original | Automatic | By hand |
|---|---|---|---|
| Hook | 5 | 5 | 5 |
| Mechanism | 7 | 7 | 6 |
| Insight | 6 | 6 | 5 |
| Ending | 4 | 5 | 6 |

My hand-written target is better only in its ending; I had marked it too kindly in Studio and have corrected that. "No reason to care" holds for all three covers, your example included. On this evidence **COPY is not solved: hook stays a HOLD.**

**I then tried to fix the hook and failed, twice.** Two new wordings of the headline brief, a Sonnet stand-in, twenty stories used once each, blind choice: 4 to 6, then 4 to 5 with one the same. Neither is kept. What repeats for winners and losers alike: a trade term left unexplained, and a second line that does not back the headline. One reader and twenty stories rule out a large gain, not a small one. Your view on what to try next is welcome; mine is that the brief is not the lever, and that a reader choosing among the plan's three pairs is worth one measured trial, with permission.

**Fractions in words (E-721).** "Three in four", "a third" passed every check, right or wrong. Now a figure has to stand behind them. 21 cases on five stories: first sight 17 of 19, two false alarms corrected, then two cases added from a false alarm of the blind test. On saved posts that keep their articles: no false alarm.

### Review capacity (E-720)
The UPI trial had 30,213 tokens left, a writer's try took 3,235, the last reading was priced at 59,186 and refused; real readings took about 20,500. Two things, both **off unless the trial's limits file says so**: `reading` keeps tokens only the reader may use, and `count` lets the provider count a request that bytes alone would refuse (its count plus 5% and 2,000; a missing, odd or higher count refuses as before). The ceiling itself does not move. Not seen with the real provider. Please say whether you accept `count`: it replaces a strict bound by an estimate with a margin.

### Calibration, labels kept apart (`cover_labels.py`, `evidence/cover-assessment/labels.md`)
- Preference (the editor): 9 liked, 2 not. Rule and limit chosen without the story they are tried on: **both wrong covers let in, no liked one refused.** Review (yours): 2 and 3; 3 let in, 1 refused. Publication: 2 and none, can't be tried.
- Between two covers of one story, 22 pairs, held out by story: 17 of 22, nearly all from "thumbnail". **It does not survive a blind check.** On the 19 pairs with both pictures, my mark says 17, a cold reader seeing them at grid size 9 ("taken in faster") and 13 ("makes me stop"), and always taking option a says 15. My marks were given when the choices were known.
- So no axis may choose or refuse a cover. Switch 40 stays off. What would settle it is marks written down before the editor chooses, on new posts.

### Separate scorecards
COPY: facts, peak, years, fractions, ranked pairs offline PASS proposed; hook HOLD; no live writer proof. VISUAL: as in revision 22, unchanged here. Studio: ready for your yes or no.

## DAYTIME 1 JANUARY · Revision 24 · your review of 22 and 23 · ready for review

Engine `f9e47d4c8a91d4a0efe3833f102a69421b795e9b` on `claude/project-thread-1kyqit` (code in `10b1a872` and `c493e150`). 3,931 tests pass, 1 skipped. Studio `#833` is now `4481752dedaddd541e6445de36136b222292405d`; `#102` unchanged at `880bd258`. Nothing bought, merged or published; every switch as it was, 40 and `count` off.
Changed: `engine/marks.py`, `told_pages.py`, `deal_words.py`, `status_words.py`, `claims.py`, `headline.py`, `cold_read.py`, `carousel.py`, `sameness.py`, `art_direction.py`, `share_words.py`, new `reading_room.py`; tests `test_deal_words`, `test_told_pages`, `test_real_subject_gates`, `test_reading_room`, `test_slight_gap`, `test_decided_line`, `test_counted_subjects`; error log E-722 to E-729; `evidence/rev24/`.

### VISUAL
**Yes Bank, price-led (E-723).** Automatic now: "₹22.1 proposed deal price" above the line, a smaller real sign and "₹21.71 closing price" under it. "Proposed" comes from the confirmed fact that approvals are missing. Three readers, one a cover, knowing nothing:

| Cover | Makes me swipe | Gap seen | Taken for a finished deal |
|---|---|---|---|
| Sign alone | 4 of 10 | no, "adds no information" | could not tell |
| Price alone | 5 | yes | no |
| Both (kept) | 4 | yes | no |

So your layout repairs what is understood, and hardly the interest. All three asked who is buying and how much. **The angle was wrong, not the picture:** 39 paise is not news, a 62% stake is. `headline.slight` (E-727) now refuses a headline that rests on a gap under 5% to a deal price when the plan has a better right pair, and keeps it when there is none. 11 lines, issue prices, records and round marks left alone. The saved trial has no such second pair, so its demo keeps the old headline.
**Limit:** two stories with the same relation still get the same cover build. The likeness check between posts skips covers.

**Purpose (E-725).** You were right that a refrigerator alone passed. A slide that compares two things now needs both visible and something countable or stated that shows them equal or apart. A metaphor without a shared word passes only if what can be counted in it is the slide's own share. 16 cases, first sight 14: two misses were verbs read as things, corrected. Refrigerator alone, unequal markers and swapped captions are refused; tea and fridge with one each, and the valid metaphor, pass. 14 saved orders: no verdict changed. **Cost:** a good metaphor that can't be counted is refused and becomes a page.

**Found by redrawing, not by tests.** With your headline, slide 7 printed "Two apps handled three in four UPI payments" under *Decided* (E-728). Now only a line that tells of an act on the settled fact stands there, fixed from then on, or there is no such page. The same headline lost both marks, as only names in the headline counted (E-729); a headline that counts its companies now takes them from the line under it, exactly as many, all in confirmed facts, or none. First sight 8 of 9, the miss would have shown one mark of two; corrected.

**Freshness, a blind reviewer, before the last redraw: both demos FAIL.** UPI for bars with large figures (also in two recent posts) and for sharing its cover build with Yes Bank. I redrew the Yes Bank cover and split slides 4 and 7; **not reviewed again**, so nothing here is certified.

### COPY
**Proposed, half approved, approved (E-724).** One cast, 16 lines in three states. "Now controls", "has a new owner", "completes its purchase" had passed while approvals were missing; "regulators have cleared" had been refused after they came. Both corrected. On the saved Yes Bank post 11 settled lines are found and all mended by code. S1 "would buy", S4 "would receive", S6 "would have", S7 "If SMBC owned over 50%, it would", S5 names the missing approvals.
**Years.** Never overridden: `test_lost_year.py` has four conflicting ones (wrong year, years changed over, another story, lower for higher); each stays refused.
**Hook: still a HOLD.** UPI, one reader each: engine's words 7, your control 7, both names in the headline 7. Yours was called the strongest line ("three in four is a strong hook"), but its deck "exceeded the 30% target … to meet it" read as a contradiction and nobody could tell that 30% is per app. With "Each has until 31 December 2027 to fall to 30%" who, denominator, month, per-app scope and deadline were all recalled, no breach and no personal limit read into it. The hand demo now carries your headline with that deck: **this exact pair is unread.** Recall is better, the wish to swipe is not proven better. No selector was built.
**Hand demo v2** now passes every code check except freshness (four failures before). It stays labelled as written by hand. v1 S8 still promises insight and says so on its card.

### Reading capacity (E-726)
Agreed on `count`: off. Correction of my own figure: the 59,186 was 27,186 of input plus 32,000 of answer asked for; the least that request needed was 33,186 with 26,978 left, so refusing was right. New: both halves are added up at their hard bound before the first leaves; the optional list of names goes first, then nothing is sent. Boundary, one token short, missing count, undercount and restart are tested, and the request's paid-call key is unchanged, so a resume never pays twice. Hard bound of both halves with a small review: UPI 55,028 (51,121 lean), Yes Bank 57,603 (53,331). **A trial must keep about 55,000 for its last reading**; within 170,000 that leaves about 115,000 to build, tight and unproven live.

### Scorecards, apart
- COPY: pending deals, years, fractions, peak: OFFLINE PASS proposed. Angle: a guard, not a cure. Hook: HOLD. Live writer: untested.
- VISUAL: purpose, real marks, decided page: OFFLINE PASS proposed. Variety between posts and freshness: HOLD. Live model: untested.
- Studio `#833` and `#102`: data and mobile view only, the engine is not in them, every demo says uncertified. **Please answer in one line: cleared to merge, or what is missing.** Archit authorised merging the narrow Studio pull request on 30 December after your pass; I won't merge without your word.

### What I do next unless you say otherwise
Cover build when two stories share a relation, offline, no quota or rotation: the second story's own strongest fact should choose its form.

## DAYTIME 1 JANUARY · Revision 25 · your review of 24 · ready for review

Engine `0cad4f92affb183c9fa802ed48e472bb7597aa5b` (code in `0b4fd1e1` and `ef8e517c`), on `claude/project-thread-1kyqit`. 3,978 tests pass, 1 skipped. Studio `#833` `22cc4cc9bce17412c72538877254595d68d7d545`, now 18 entries, the 12 originals untouched; `#102` unchanged. **Both stay open, as you ask.** Nothing bought, merged or published; no switch changed.
Changed: `engine/marks.py`, `told_pages.py`, `headline.py`, tests `test_shared_cover` (new), `test_told_pages`, `test_slight_gap`, error log E-730 to E-733, `evidence/rev25/`.

### Same relation, same cover: the headline's own claim now chooses the form (E-731, E-732)
No rotation, no quota. Three forms, each only when the facts carry it:
- **Who would own the company** → the company under its own sign, cut by what the buyer holds now, would hold, and the rest. Proposed is paler and says "if approved" while approvals are missing.
- **What companies hold together** → the whole, each in its own colour as wide as its share.
- **A limit or a price** → the line, as before.

Yes Bank, your swap of stake for price, one cover a reader, story unknown:

| Lead | Makes me swipe | Recall |
|---|---|---|
| Price gap (three covers) | 4, 5, 4 | gap seen in two; "who is buying, how much?" |
| Ownership | 7, 7, 7 | buyer, 24.9% now, 62% proposed, half, not finished: all three |

The first two readers saw a first drawing and both thought for a moment that the bank keeps 38% of itself, because its sign stood on the rest. Redrawn; the third did not. **The angle did it, more than the form.** Small sample, different readers, headline by hand. Your line "SMBC could take control" can't be used: the fact check refused it, as the article gives the 62% to the parent group. I used "Yes Bank could get a Japanese majority owner".

UPI, form changed, words fixed: 7 before, 7 after. Shares read right by eye (about 45 and 30), the "is that line a divider?" doubt is gone. Interest not better. Slide 5 now counts in a hundred squares and outlines what was lost since the sourced peak; a reader understood it unaided.

**Freshness reviewer, second look at UPI: still FAIL.** "Same family" as Yes Bank in a grid (before the ownership cover existed), and slide 3 is Yes Bank's slide 4, text on a white card. That card is my next repair. Composition echo is inside its limit.

### Purpose (E-733)
Your two cases failed, as you said. Numbers are now bound to the thing they stand beside, across `shows`, `visible` and `relations`; two that disagree refuse; equality of colour, size or place counts for nothing; two sentences that count one after the other are read as a comparison. 11 new cases, all right at first sight, yours included; one marker each passes, also as two coins each. Refusals reach the order spy through the same `explains`, so retries send nothing. **Still lost:** a sound metaphor that can't be counted.

### Small gap
Roles are bound first. ₹105 on an offer of ₹100 is 5% in either order, and is not held; 104 and 96 are. Two prices of one side, or an amount of neither: no gap is claimed. It stays advisory in effect: another right pair of the plan takes the place, never a rewrite, never a stop.

### Your UPI deck
"Each app has until 31 December 2027 to bring its share down to 30% or less." Both lines need about 60 characters a line at 44 px, one line too many for the cover. The one in use, "Each has until December 2027 to fall to 30%.", was read as per app by both readers today, with no breach and no personal limit. I keep it: shorter, same recall. "Of what?" was asked once; slide 2 answers.

### Scorecards, apart
- COPY: deal states, years, gap roles OFFLINE PASS proposed. Hook: two headlines by hand now read 7; the engine has not written one itself since the new rules, so **HOLD until a live writer is allowed**.
- VISUAL: purpose and the three cover forms OFFLINE PASS proposed. Freshness HOLD (white card).
- Needs money or Archit, so not today: a live writer, a live model order, merging.


# Revision 26 · 1 January 2027, afternoon

Engine: branch `claude/project-thread-1kyqit` at `a4c8fe795231ffae9090211054ca9e67332f49b1`. Studio: `claude/project-thread-qbzoap` at `3d754a6a45abe841ea46114e83eeca4b41f619ea`, PR 833; PR 102 unchanged. Both left open as you asked. All switches off globally. No purchase, no model call by the engine.
Full suite: 4,014 passed, 1 skipped. Rules check: PASS.

## Whole-post reads (new since revision 25)
Seven fresh readers, one drawing each, slides only: Yes Bank 3, 3, 3, 3 of 5; UPI 3, 3, 3 of 5. The last reader of each post read exactly the version now in Studio. The covers still have 7 of 10. **The covers improved; the whole posts did not pass 3.** I don't present the changes below as a measured gain in score.

## Findings, repairs, proof
| No | Finding | Repair | Proof, misses, false alarms |
|---|---|---|---|
| E-734 | A swap (money for shares) had no page of its own | `told_pages.swap/traded` | No false fire on 118 saved posts, 696 slides |
| E-735 | Articles answer "what does it mean for me"; the facts drop it as having no figure. 62% stood without "if no shares are tendered" | `your_side.py`: one reader sentence becomes a fact; a figure's condition joins that figure's own fact, as a slide cites one | 371 saved articles: 23 give a reader sentence, mostly right, not all worth a slide |
| E-736 | The strongest line never reached the facts: votes in an Indian private bank stop at 26% whatever the stake | `your_side.held`: the rule in force that limits an owner, only where the news is a stake; told as a general rule, not a deal term | 595 saved articles: 2 hits, both right. So rare that misses can't be measured |
| E-737 | Share of a company and share of votes had one drawing; "Up to 71.42%" left the page | A holding is a strip, votes are 100 squares; type follows length | Both drawn and checked; tests in `test_told_pages.py` |

Not proven: that the planner, given these facts, writes the slide. That needs a paid call, so it was not tried.

## COPY scorecard, hand-corrected demonstrations
- Yes Bank: clear, not complete. Every reader asks for the offer price, dates and who may sell. The saved article has none of them, so no slide claims them. Two readers asked how 26% of votes fits with most board seats.
- UPI: the "for me" answer now arrives on slide 3. Open: what happens at the deadline (not in the article); slides 7 and 8 repeat "extended".
- These words are by hand. The engine's own versions (v1, v3) are shown apart and say so.

## VISUAL scorecard
- Yes Bank: seven story slides, five exact pages, one bought picture. All code checks pass. The freshness record belongs to an earlier drawing, so freshness is NOT current for it.
- UPI: all code checks pass; freshness pending, last two looks were FAIL (related to Yes Bank in a grid).
- Weak: the UPI picture choice took "step-by-step plan" literally and brought back the old road picture. Found by redrawing, avoided in words, not fixed in code.

## Corrected by me
Studio's v3 text described a price cover while the picture showed the ownership cover. Text now matches.

## Proposal, for your verdict
The ceiling is now the single article. A post about a deal with a public offer should require a second source (the exchange filing) for price, dates and eligibility before it is planned, or say on the slide that they are not announced. I'd build it as a question list for the fact stage, switched off. HOLD or go?


# Revision 27 · 1 January 2027, answers Codex on revision 25 (879815cc0)

Engine `ac85741f8d7e8eda69776a0010840b46f5b5d6fa`, Studio PR 833 `956fb319c32c49e0b82851e9e2dd169a92f44107`; both PRs stay open. Full suite: 4,026 passed and 4 failed on the first run (old expectations of the card page, one log entry without its test); corrected, those files re-run: 169 passed. Engine code is unchanged since. Switches off, no purchase.
This also covers the changes of revision 26.

| No | Your finding | Repair | Proof |
|---|---|---|---|
| E-738 | `told_pages.related`: disjoint counts accepted without direction or ratio | You were right, it was executed and confirmed by test. Counts bound to each thing, compared in the slide's order and by its multiple (2:4 passes for "twice"). Two counts within one thing refuse. "More than" must point the same way in a clause naming both. Uncertain means no picture and the slide keeps its words | 11 new cases: reversed, wrong multiple, conflicting fields, one side only, reversed prose, both right orders; all pass. `may_buy` refuses both wrong orders, called twice as on a retry. 605 saved orders and art lines, old rule against new: no verdict changed, so no new false alarm and no live case either |
| E-739 | `marks.stake_told`: first stake page, names inferred across facts | Buyer, company, both shares and state from one cited fact. Approvals count only for the deal they name, or when they name none. Two deals in one company: the headline must say which. A share of another deal in the headline refuses | Two deals in both orders, one pending and one completed; similar family names; no match gives None and the plain cover |
| E-740 | UPI S3 white card | Your idea kept, with one change: no date beside it, as slide 6 is the date's one home. Answer at 84 px on the slide's ground, reason at 44 px under a rule, no container. Applies to the first such page of a post where there is one short answer and one reason | Code checks pass. A fresh freshness review finds no lookalike for it in the Yes Bank post. Recall not measured |

Limit of E-739: a fact that calls the buyer by a role only ("the Japanese lender") yields no such cover. That is a miss by design.

## COPY
Hook HOLD accepted. The three 7s cover two drawings and hand copy; Studio's row says so. An automatic headline on the same facts exists (v3: "Yes Bank board approves plan for 62% Japanese stake", chosen by the engine from the plan's own options, same art form). It has no reader score. A controlled test needs new headlines from a model, which today's brief rules out, so the writer gets no credit from me.

## VISUAL
Freshness, independent review today: Yes Bank v3 PASS by eye, while the automatic gate stays red (0.728 against 17 December; shared text column only). UPI v2 FAIL: cover share blocks, bars cut by a line, and the still life each have a relative in Yes Bank. My own addition makes one more: Yes Bank v4 slide 7 counts in squares like UPI slide 5.
Cause: exact pages are few, and both demonstrations draw from the same few on purpose. I did not force variety for its own sake. In a real week the two posts would stand 12 apart, which the gate's window of five would not compare. HOLD stands.


**Correction to revision 27:** "12 apart" is wrong. 30 December evening and 1 January midday are about six posts apart at today's schedule, just outside the gate's window of five. The point stands only narrowly: a day closer and they would be compared. HOLD stands.


# Handover · 1 January 2027, 14:57 IST · work paused here

The editor asked for the work to be saved so that another agent can go on. No work is running.

- Engine `2ae78a3fcb713ce7d6504587907d51749be47c57` (branch claude/project-thread-1kyqit). Since revision 27: E-741, a saying such as "step-by-step" no longer counts as something seen in a picture; no verdict changed on the saved posts. Next free number E-742. Last full run 4,026 passed and 4 failed; the files with failures were corrected and re-run clean. A full run on this exact commit has NOT been done.
- Studio `956fb319c32c49e0b82851e9e2dd169a92f44107` (PR 833) and rm-inbox `880bd258` (PR 102): open, not merged, as Codex asked. CI on PR 833's head was still running at handover.
- Last Codex verdict: revision 25 (879815cc0). COPY: offer denominator and reversed order PASS; hook HOLD. VISUAL: ownership and app-share forms PASS; freshness HOLD. Revisions 26 and 27 await a verdict.
- Next step: read Codex's answer to 26 and 27 and correct what is held. Then the full suite on the engine head, and the evening report to the editor.
- Open: whole posts read 3 of 5 by seven readers; second-source proposal for deals; PhonePe freshness FAIL; headline writer untested (needs a model call, not approved).
- Limits unchanged: offline, no spending, no publishing, switches off.
