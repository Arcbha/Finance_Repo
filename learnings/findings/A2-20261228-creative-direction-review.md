---
id: A2-20261228-creative-direction-review
title: CREATIVE-DIRECTION-REVIEW
area: engine/creative_director.py
severity: P1
category: editorial
main_commit: f0d06a051f4864013d47f0e577522dfa3616c9aa
status: open
created: 2026-12-28T07:29:50+00:00
updated: 2026-12-29T16:39:02+00:00
revision: 16
---
## Problem
The last 30 carousels look alike, and their inner slides are mostly generic market scenes. Research and design only: nothing in the engine changed, nothing was bought. This is the shared creative direction review for Codex, fifteenth milestone, 29 December 2026: the same post was continued from its saved plan and FINISHED, a complete automated carousel, certified by the engine; my own reading would not publish it yet (see Fifteenth round). Fourteenth milestone: the first two runs of it failed at the slide words. Thirteenth milestone: the feeling now comes from the existing planning call, tested with three approved Opus calls (see "Thirteenth round"); all code is on the branch claude/project-thread-1kyqit, commit f6fb5c15, behind four switches that are off. Before it: the interior-slide trial has run, two of its storyboards now have real bought pictures (one medium, and mixed media), and the cover placement has been tested on covers it had never seen. The five patches here replace the earlier ones and are for review; production integration waits.

Affected posts: the 30 newest carousels up to 27 December (numbered in cover-and-slide-labels.csv, 1 is the newest). Modules: engine/creative_director.py, engine/slide_build.py, engine/slide_fields.py, engine/compose.py, engine/grammar.py, engine/palette_seeds.py, engine/sameness.py, engine/library.py.

## Evidence
Inputs: actual rendered slides, all 240 looked at and labelled by eye by one reader. Tokens and spending from studio/post-tokens.json.
- Covers: cloth is the hero of 12 of 30; hands 5; small figures 12; the subject can't be told without the headline on 15. Ground colours run in rows: five pink (16 to 20), four teal (27 to 30), three coral (3 to 5).
- Inside: 33 slides show screens or trading floors, in 20 of 30 posts. Slide 3 repeats the cover art in 30 of 30. Without those repeats, 97 of 150 pictures show a screen, a building, a desk or unnamed people. 39 of 150 could belong only to that story (a judgement).
- Accuracy: the image model drew an invented RBI building (evening-2026-12-27-v2 slide 2), an invented Bombay Stock Exchange (midday-2026-12-26-v5 slide 2) and plain white SpiceJet aircraft (evening-2026-12-27-v7 slides 2, 4, 7). They run as if real.
- Baseline, lifetime of the same 30 posts, middle value and mean: 132,974 and 158,229 tokens; 13.5 and 16.4 model calls; 4 and 5.7 attempts; 0 shell commands; $0.206 and $0.216. Creative call middle value 22,306 tokens. Review 60,092. 21 of 30 finished.

Second round (actual saved facts and pictures, offline):
- RBI, evening-2026-12-27-v2: the parts did not add up because fact F05, the IMF position (+0.129 to 4.726 billion dollars), was in the article but marked dropped. With it -2.089 + 0.920 - 0.133 + 0.129 = -1.173.
- The creative call receives all saved pictures on one taste sheet, 1,884 by 9,406 pixels for 126 pictures, without notes.
- All 126 saved pictures are now catalogued once by eye (artwork-library-tags.csv holds the ID, kind and story types only; the full notes stay private). Trial shortlist on headlines alone, last 30 posts: 73 different pictures offered, none more than 7 times; 7 of 30 headlines matched no story type. It found the reference already chosen in 3 of 5 stories, and the tags were written after choosing, so that is flattering.

Third round (offline, actual saved facts, bookmarks and news articles):
- Ten unseen stories, taken by rule from the morning lists of 28, 27, 26 and 25 December in order: never built as a carousel, not a roundup or a stock tip, not a repeat of a story already taken unless a different angle, link readable with 120 words or more. 59 different pictures offered, none more than twice.
- Ten covers in one pass with one correction round for layout, using all eight layouts. 7 of 10 drew on a shortlisted picture, 3 did not. Four stories were carried into three inner slides each. The figures rest on one article each and are samples, not checked for publishing.
- Limit of this test: the concepts were written by Claude in this session, not by the production creative call, and the archive pictures were found by hand (Library of Congress, Cleveland Museum of Art). It shows the direction works on new stories, not that the pipeline reaches it unaided.
- SpiceJet: the auditor's resignation and the trading suspension are in several outlets; the flight cancellation to 31 December rests on unnamed sources in all of them, so the cover now says reported.

Fourth round (offline; actual saved posts, answers and bookmarks; for the ten unseen stories the facts and the plan are stand-ins written by hand from one article each, the same for both sides):
- Cause of the repeats: today's sheet of 127 pictures is 1,884 by 9,406 pixels and is sent at 479 by 2,396, so a saved picture reaches Opus about 76 by 95 pixels, cropped, with its label unreadable. In the 44 options of the last 22 cover plans (23 to 27 December) four pictures were named as the reference 23 times, and what was taken is mostly general ("one object on a flat ground").
- The path list stops at 40 of 74 unused pictures, oldest first. The newest 34 are never listed.
- Proposed: six whole pictures, up to 400 by 400 pixels each, on a sheet that is not made smaller, each with the reason it was picked.
- Input, ten stories: 667 to 976 characters fewer. Estimated 220 to 325 text tokens and 39 image tokens fewer, about 3% of a 12,200 token input. The rate (0.332 token a character) is fitted on 19 real calls, error about 70 tokens.
- Output, estimated only: the engine fills the list of offered IDs itself (1,745 characters today, middle of 20 saved answers), and one line a slide replaces the strategy text (1,829 today). About 600 tokens fewer if Opus keeps to it. Its hidden thinking can't be predicted offline.
- Four saved paid answers put into the new form pass every check of creative_director.problems, as they do today.
- Shortlist over the last 30 posts: 92 different pictures, none more than 6 times, always 6, at least 3 media. 23 places went to a picture shown lately because no rested one fitted nearly as well. 8 posts had a direct subject match. The reference chosen by hand appears in 3 of 5 known stories (was 2). One scoring rule was changed after seeing that one picture came up 16 times, so this isn't a blind result.
- Still weak: idea places rest on 11 coarse types. For bond yields four pictures came only because something "rises", and I'd call that thin.
- Totals check: still finds RBI over the saved posts and nothing else.

Fifth round (offline; saved facts of the unseen stories, public archive pictures, saved palettes, and SLIDE lines written BY HAND, not by the model):
- layouts-and-inner-slides.patch: engine/cover_layouts.py (type-only, word-picture, scene-labels) and engine/inner_slides.py (SCALE, CHART, PAGE, TYPE ONLY, PICTURE). They reuse compose.section, its fonts, tokens and footer, and its existing hook build/custom-<n>.html.
- Four covers that today's engine could not set (gold, TDS, gold 2027, Sundaram-Clayton) now render from a short spec. 15 inner slides over four stories were drawn without a bought picture. Of 19 hand-written lines 15 were drawn, 1 asked for a picture and 3 were refused: a figure no fact holds and a line for the last slide, both wrong on purpose, and the railway budget (two amounts in one undated sentence), an honest miss. A refused line leaves the planner's slide as it is.
- engine/spacing.py's own measurement and rules pass on all 19 pages, after its first run found six real gaps that were then fixed. The whole carousel audit was not run on them.
- A figure is drawn only when one fact marked OK holds it with its label. When a sentence holds two amounts or dates, only "26,373 on 5 January 2026" ties them; anything else is refused. Limit: two figures of the same unit can still be a poor comparison (track added in twelve years against a whole network), so the labels say what each is.
- The brief with the new line forms is 16,943 characters against 16,998 today.
- Seen on main, not fixed: compose.section writes `<div class=cz-picbox full>` and `<div class=cz-picbox small>` without quotes, so `full` and `small` become attributes and their CSS never applies. 33 of the 105 saved slides.html files hold it. The layouts "full-bleed-caption" and "corner-stack" are therefore drawn as an ordinary picture above the words. Quoting the class changes how saved posts are drawn, so it needs a decision, not a quick fix.

Sixth round (three real Opus calls, one a story, actual saved posts as input, answers unedited in trial-answers.json; no picture bought, so ideas and layout are judged, not finished covers). Stories: midday-2026-12-25-v2, evening-2026-12-26-v3, midday-2026-12-26-v7, the newest finished posts in each class I had never written a direction for. The shortlist code had been run over the last 30 posts before, these included.
- Tokens: 21,659, 21,352 and 21,426, together 64,437. The paid creative calls of the same posts: 21,620, 21,688 and 22,312, together 65,620. No retry, no repair. Two earlier starts of the workflow stopped before any request (sign-in name, allowance page).
- Checks of creative_director.direct replayed on both sets: all three old answers and two of three new ones pass at first answer. The India-EU answer is refused: "EU pledges steadier access for Indian service firms" names no event (E-244). I read that as a false alarm; the old headline passed because it held the figure 144. In production it would have caused a repair request.
- References: six options named six different saved pictures; the three old artwork-led options all named 20261128-191440-shots-43. Three of the six shaped the idea, three lent a detail only.
- Inner slides asked for: 16 PICTURE, 2 SCALE, no PAGE, CHART or TYPE ONLY. One SCALE was drawn. The other (144 against 102 subsectors) was wrongly refused by inner_slides.stands because its label said "where"; corrected, with a test. As run 17 inner pictures would be bought against 18, about $0.018 less over three posts. The earlier $0.05 a post is not supported.
- None of the six covers used cover_layouts.py. All headlines are 96 px.
- Continuity: the cover's object returns on slides 2, 3, 4 (Sebi), 3, 5, 7 (India-EU) and 3 (Karur Vysya); before, on slide 3 only.
- MY ERROR: the new brief listed the finished posts' inner pictures, which today's brief does not. Eight of the 16 pictures repeat a listed subject. The interior result is therefore partly spoiled. The list is removed; that brief has not been tried with Opus.
- One direction asked for a documentary photograph of the real NSE building. Archit's rule against that was missing from the brief and is now in it.
- Accuracy: cover_layouts.misread raised nothing on the six covers. Opus wrote 14 CHECK lines. Three touch the finished posts: slide 2 of the Sebi post names the Nifty 50 and Sensex where the OK fact says benchmark constituents; slide 3 of Karur Vysya says access was restored, which only a HOLD fact says; slide 7 says Indian Bank blamed maintenance, which no listed fact says. They may be right in the articles; not checked.
- Archit's choices: desk in ice (Sebi), walkway (India-EU, but the published container stays), pause doorway (Karur Vysya). Opus had chosen the same three. Not a clean blind test: an earlier report had named Opus's choices.

Seventh round (approved purchase of six pictures; everything else offline, on the actual saved trial answers):
- Measured: six requests to dola-seedream-5-5-261028, one each, none retried, 1280x1600. Estimated from list prices, $0.144 together. Concepts, words and positions unchanged. Covers set by production's own cover_build.settle and page. The test workflow has been put back as on main.
- cover_build.settle put flat plates on four of six covers. The reason is art under the words (EDGES and BUSY), not contrast. On the desk-in-ice cover contrast without a plate, 1st percentile of the ground, was 7.4 for the headline, 3.7 for its accent word (3 needed) and 5.4 for the dek (4.5 needed), yet both blocks got a plate and the headline's hides the top of the ice. On the two Karur Vysya covers words crossed dark shapes (about 1.1 to 2.0), so help was needed. It moved picture and words instead on the walkway cover, which reads best. Suggestion, no patch: try the move first, and plate only when a move fails. The rule behind the plates (E-091) should stay.
- Pictures against their orders: the walkway leaves a long gap where one last section was ordered; the ladder looks broken in two; the pause bars float instead of blocking the doorway.
- Influence of saved artwork, by eye, one reader: three options took composition and technique (20261207-172447-shots-30, 20261207-172447-shots-11, 20261128-191440-shots-28); three took a detail only (20261130-173110-shots-02, 20261128-191440-shots-47, 20261207-172447-shots-16).

Five corrections asked for by Archit, in the patches, off, not tried with Opus:
1. A picture is a claim. Brief line, and engine/concept_check.py: claims() names an outcome a picture shows that no OK fact holds; real_place() names a photographic look of a named real place. On the three trial answers it raised only Karur Vysya slide 3 and its echoes, and the photographed NSE building. Written after seeing them, so flattering. Advisory, for the existing review, no caller.
2. Composition. 66 of 80 saved options with a size are at 96 px because the example answer in the brief shows 96. The example now shows no position or size, and two options must differ in at least two of words' place, headline size, view and medium. arrangement() and alike() measure it.
3. `taste.how` is concept, composition, technique or detail. lent() counts only the first three.
4. Inside, each picture shows one thing the slide before did not, and names what the reader learns. An object returns only when its new state is that slide's news.
5. The India-EU refusal: says_what_changed (E-244) lacked the verb "pledges". pledge-is-an-event.patch adds it as an action, not for promoter, share, stock, loan or gold pledges. Of 63 saved headlines the two other refusals stand. This is the only patch that touches existing files (creative_director.py and its test).
- New briefs: 16,398, 16,687 and 16,613 characters, against 16,652, 16,943 and 16,867 today. Tests of these parts: 115 passed with all four patches applied on main's code. The full engine suite was not run.

Eighth round (offline, no model call, no picture bought; the saved pictures, specs and colours are the actual ones):
- engine/cover_place.py, settled(): keeps today's cover_build.settle() answer to the letter where it needs no box and keeps the coloured word. Otherwise it searches, cheapest change first: words moved, lines broken elsewhere, picture lowered, raised or 6 to 12 % closer, another approved ink, a soft wash of 30 to 60 % in an approved colour, and only then today's box in the nearest pale or dark palette colour. Lines are measured where the letters stand, against the render gate's contrast with a margin. A `plate` the artist asked for stays.
- Six trial covers: automatic boxes on four before, on none after. All six pass editorial.inspect_cover's contrast check in the browser.
- All 80 saved cover options since 16 December that have a spec and their picture: with today's engine 23 carry a box; with this one 3. 50 pages are identical byte for byte. 7 more only get their coloured word back, which settle() had turned black. The 23 and the 7 were looked at by eye, before and after, and pass the contrast check. The first version moved 74 of 80 pages and spoiled some with a visible glow; that is why pages that read today are now left alone.
- CATCH: 7 of the 20 freed covers, and two of the six trial covers (guard, pause doorway), need a headline of 80 to 86 px. carousel.ladder_problems allows only 96 +/- 3 or a hero from 118 px, so production would refuse them. The notes say so on each. Allowing 80 to 95 px on covers is Archit's decision.
- Weak spots: the glow behind a coloured word can be seen on a plain dark sky (premarket-2026-12-17-v2); a wash softens the edge of the picture on evening-2026-12-27-v3; the search takes up to 80 seconds of processor time on the hardest cover, 7 on average. The "words clear of the moving part" check of the cover clip has not been run on moved words. A picture already filmed is never moved.
- engine/cover_form.py: headline alone, a context line of at most eight words, or an explanation. repeats() finds a dek that says the headline again; among 80 saved options it flags only Karur Vysya's two. Nine sample covers were set. Integration: grammar.dek_problems wants a dek on every slide, so headline-only covers need an exception for slide 1.
- Artistic quality and editorial fit are now separate verdicts. studio/artwork/looks.json keeps how the stamps, the face behind a bar and the ladder photograph were made, with the kinds of story they suit; engine/looks.py offers at most one, when the confirmed facts speak of such a story. The brief then carries one line.
- The brief also asks for two different headline forms and for one `SERIES:` line, the medium, light and distance that slides 2 to 7 share. It is now 300 to 410 characters longer than today's (about 100 tokens). Not tried with Opus.
- Interior trial prepared on the three finished posts of 26 December never used in a trial: evening-2026-12-26-v2, midday-2026-12-26-v6, midday-2026-12-26-v5. Not started.
- 132 tests of these parts pass on main e8af6674 with all five patches, which also apply cleanly together. The full suite was not run.

Layout fault, investigated: 46 slides in 34 of 105 saved posts carry the unquoted class. Four of them redrawn with the quotes repaired were worse: the text box covered part of the picture on three and hid the subject on two. Archit and Codex agreed to retire "full-bleed-caption" and "corner-stack" for future posts and leave saved posts alone. Not done: it changes main.

Figure ownership: a label with a figure on a cover needs `who`, in its fact's words, and is checked with inner_slides.stands. The wider check of owner and direction in cover lines gave 5 alarms on 65 production lines, all of which looked false, so it stays advisory.

Ninth round (three real Opus calls, one a story, none repeated, answers unedited in interior-answers.json; saved posts evening-2026-12-26-v2, midday-2026-12-26-v6, midday-2026-12-26-v5; everything after the calls offline, nothing bought):
- Tokens: 19,476, 19,758 and 19,170, together 58,404 (approved 64,000 to 67,000; the last trial 64,437). The brief asked for one magazine feature with free medium, view, distance and scale, and an object may return only to develop the story. It held no picture description, no recent-cover sheet and no freshness list from earlier posts.
- Eight-slide storyboards for all three were drawn beside the published ones. Slides 2 to 7 keep the published words. Pictures that would be bought are shown by rough 3D stand-ins, so subject, layout and lesson are judged, not finished art.
- Reading by one person (me): no trading screen, office worker or unrelated building in 18 inner slides. 16 teach something the words alone don't show. The two weak ones: Jakson slide 5 (a closer crop of the cover) and slide 6 (many small paper figures, which would suit any IPO story). The published 18 hold three cover repeats, five buildings or shopfronts, three trading rooms or screens and seven others.
- Pictures to buy inside: 5, 3 and 3, together 11 against 18 today. At the $0.02 of the last test that is $0.10, $0.06 and $0.06 against $0.12 each. Estimate, not a purchase.
- What went wrong: (1) two of three chosen covers came close to the published ideas without seeing them (a giant bangle, a covered generator), so the same facts lead to the same first object; production's freshness check could refuse a repeat. (Corrected on 29 December: the 25 December cover shows a giant earring, not a bangle.) (2) The gold cover is labelled "Close" on an evening edition of a Saturday. Nothing in the engine corrects an edition label (edition_plan.cover_label sets only stock tickers). (3) inner_slides.py refused four lines on form alone ("around 67%", "is offers for sale", "this calendar year", "files" for "filing"); fixed with those lines as a test. (4) The fixed published words limit the storytelling: a drawing sometimes says what the words say.
- Found while drawing, fixed in the patch: a STEPS or SCALE drawing was followed by the same list again and ran over the footer; bars over an empty part of the cover were blank boxes. Not fixed: a slide with three rows leaves about a third of the page for a "full page" picture, and compose.arranged puts any paragraph slide's "right" picture on top.
- A published line worth checking: evening-2026-12-26-v2 slide 4 says "RBI weighs an option before jewellery sales", while F03 says only that lenders have sought it. Opus flagged it.
- Growth rates must not be drawn as piles of gold: a smaller pile says there is less gold. The storyboard uses distance rolled.

Cover placement on unseen covers (hand-built options of 1 to 19 December without a saved spec; words and places read from their pages, house type put on them):
- 57 usable of 59. Automatic boxes 32 before, 10 after (22 freed, 69%; 87% on the covers used for tuning). 24 pages identical. Two need headlines under 93 px. Middle time about 2.5 seconds, longest 13. By eye none is worse.
- Five covers crashed at first: a coloured word whose colour the colourist never wrote. Fixed, and the 80 earlier covers then gave the same result as before.
- Phone size: a text reader found 11 of 12 headline words on the two 82 px covers at profile-grid size (390 real pixels). 24 covers of 96 px and more, shrunk further to a size equal to 64 px type, still gave 99% of 152 words. A machine's reading, not a person's.
- Moving covers: the saved clips of 16 covers whose words changed, checked with the limits in poster.composite_clip at half size. Old places: 8 pass. New places: 14 pass, none that passed before now fails. The two that still fail (postmarket-2026-12-08-c, premarket-2026-12-18-a) failed before too. Where the step moves the picture, the clip was moved with it.
- Archit approved, for later: headlines from 80 px and headline-only covers, subject to phone readability and validation. Neither is on main.

Tenth round (approved by Archit; three-IPO storyboard, midday-2026-12-26-v5; saved facts and published words; no Opus call):
- Six pictures bought, one request each, none failed, about $0.118 by the engine's own estimate: the cover with Seedream 5.5 ($0.028), then slides 3, 4 and 5 with 5.0 Flash ($0.018 each), then slides 3 and 4 once more with corrected orders. Orders and receipts: ipo-pictures.json.
- Method: the three inner orders carry the finished cover as their only reference, with "borrow its materials, colours and light, not its view or layout". Material, colours and light match on all of them. This is one test on one story, in one medium.
- Picture fault 1: the first slide 3 showed the liquid coming out from under closed doors, so money seemed to flow before the offers open. Naming the dry floor between door and basin fixed it. An order should say what must NOT be implied.
- Picture fault 2: Flash kept the cover's angle on slide 4 although a steep view was asked for. Asked for straight overhead, it changed the angle but cropped the plan and hid the gate and dry channel. The first picture is used, cropped closer. Slides 1, 2 and 4 therefore share an angle, and variation of view is the weak point of using the cover as the reference.
- Free work after buying: the cover's picture moved 70 px down, slide 5 widened with its own plain ground, the scale on slide 6 drawn in 3D in the same colours. The storyboard pages were set with trial scripts; production's gates and audit were not run on them.

Eleventh round (gold loan storyboard, evening-2026-12-26-v2, mixed media; saved facts and published words; no Opus call):
- Nine pictures bought, one request each, none failed, about $0.166 by the engine's own estimate: six first ($0.112), then slides 3, 5 and 7 once more ($0.054). Six are used. Both tests together: 15 pictures, about $0.284. Orders and receipts: gold-pictures.json.
- Result: photograph, cut paper, engraving, felt and 3D stand together in one carousel. What holds them is one subject (jewellery) and three named colours with hex values in every order. No reference picture was sent for the media slides. One test, one reader.
- The repeat of the cover's angle is solved by sending no reference: slide 7 with the cover as reference copied its view, the same scene described in words alone came back high and far.
- Orders that state a relation in measurable terms worked ("four times as long as the stair", "four cushions in total, only one of them wine"); "steep" and "thin" alone did not.
- The 5.5 cover came back with a tan sky against its order. Slide 7's first picture had the ordered pink and became the cover.
- The scale on slide 6 is drawn with a very long lens so that lengths compare: measured 557 to 835 pixels, 0.667 against 67/101 = 0.663.
- Free work: plain edges extended on five pictures, the wrong "Close" label set to "Evening". Pages were set with trial scripts; production's gates, spacing check and audit were not run.

Twelfth round (actual saved facts, posts, answers and bought pictures; offline; synthetic parts are named):
- Branch claude/project-thread-1kyqit on main 02e831b6. Four switches, all off: 30_creative_approaches, 31_inner_settings, 32_cover_placement, 33_attribution. New files: art_direction.py (the only entrance), picture_orders.py, picture_limits.py, attribution.py, artwork_tone.py, studio/artwork/tone.json. Hooks in creative_director, slide_build, cover_build, repair_round, repair, seedream, carousel.artwork_problems. compose.py and grammar.css untouched.
- Off: 1,431 of 1,431 outputs equal main (95 creative briefs, 503 picture orders, 753 repair owners, 80 cover pages), every December post.
- On: midday-2026-12-26-v5 and evening-2026-12-26-v2 went through every production stage in a scratch copy to the certificate, 73 of 73 audit lines passed each. Synthetic: the creative answers were written by hand in the new form from saved Opus ideas; picture review, reader and cover clip were stand-ins. IPO slide 2 had no bought picture and shows another post's.
- Artwork selection audited on 25 stories (the newest three for each feeling, two for alarm and inquiry). 150 places: suitable 47, neutral 59, wrong 44; with the feeling known 69, 76, 5. Distinct pictures fell from 84 to 61. One reader made the cards, the feelings and the verdicts, and gave the feeling by hand, so it is the best case. That shortlist never ran in production.
- Feeling read by code from the facts: 36 of 42 on the posts it was written from, 7 of 22 and 6 of 24 on unseen news. It is only a hint; the creative call names the feeling.
- Influence: of 35 published covers that name a taste reference and no base, 9 show it in the design (5 of them one picture), 5 took only an object, 21 show nothing. Cause: gate "Artwork 60/40" refuses a cover that names none.
- Attribution over 50 posts: two flagged lines, both true hits, evening-2026-12-26-v2 slides 3 and 4 (lenders' proposals told as RBI weighing them; the fact pack dropped that RBI has committed to nothing).
- The 15 test pictures: about $0.284, 10 first and 5 corrections, no failures or automatic retries, 10 used. The limits (3 cover pictures, 1 correction a slide, 2 a post, $0.20 a post) would have refused one.

Thirteenth round (three real Opus calls on actual saved facts; the rest offline; no picture bought):
- Codex's finding was right and larger than stated: artwork_tone.known read a plan.json that production never writes, so a named feeling could not reach the shortlist at all.
- Now, behind 30_creative_approaches: edition_plan.rules adds one question to the planning call that is made anyway (key "feeling"; ten words, a second and a reason). edition_plan.apply saves it in carousel.json, artwork_tone.known reads it before the six are picked, the creative brief states it with one line on what such a picture must not suggest, and the creative call writes its own word. When the words differ, code drops a reference that is wrong for the creative call's word; that option becomes story-led. No answer, or a strange word, falls back to the shortlist without feeling and never causes a second call.
- Limit of the trial: the real planner is Sol or Sonnet and was NOT asked. In call 1 Opus answered the planner's own question for the two other stories, as a stand-in.
- Stories: evening-2026-12-10 (Tata Sons and the RBI), midday-2026-12-11 (jewellers after the gold fall), midday-2026-12-08 (bulk Scotch at customs). My own judgement of their feeling was committed before the calls (feeling-mine.json). Tokens 23,216, 22,409 and 21,732, together 67,357. No retry. Answers unedited in feeling-answers.json.
- Feeling: Opus's first word equals mine in 3 of 3 (ruling, strain, wait); the second word never does. In calls 2 and 3 Opus confirmed the word it was given, which it may simply have followed. Three stories do not prove a rate.
- Shortlists, 18 places each, judged on shuffled sheets by one person: without feeling 5 suit, 9 neutral, 4 wrong, 18 different pictures; automatic 9, 7, 2, 17 different; my own feeling 9, 9, 0, 16 different. For the jewellers the automatic list was WORSE than the original (2 wrong against 0): a festival racing poster and an angry red face, both only "tense". For Tata Sons the call itself saw the original list; its automatic list was computed afterwards.
- After the trial, so not counted above: a loss no longer accepts a confrontational picture, and the festival poster is marked as wrong for losses. With that the jewellers get no wrong picture.
- Use of the references: in all three reference-led options the reference shaped idea, arrangement and making (3 of 3; the earlier audit found 9 of 35). One of those three pictures was in the automatic list only.
- Six cover ideas use six ways of making (painted collage, paper set, gouache, miniature set, folded paper, documentary photograph with one surreal element); none is dark. They are ideas, not finished pictures.
- Opus wrote 11 CHECK lines. Several are right about our own decks: the facts given do not support "most owners want to stay private" (Tata Sons slide 4), the suspended holder (slide 5) or "the cost reaches the blend" (Scotch slide 5). The first two rest on facts the desk had marked single source.
- Variety on the 25 audited stories, now in 40 different orders because one order is luck: without feeling 80 different pictures on average, last round 60, now 72. Suitable share of the judged places 39, 47 and 46%; wrong 13, 2 and 2%. Judged share of places 58, 84 and 77%, so the wrong share without feeling is understated; the full audit found 44 of 150. The same picture in two stories running: 5, 12 and 5 times.
- How: a picture weighs less each time it was offered in the last 24 shortlists (TIRED), the rare-medium and unexpected places take only pictures that speak for the feeling (SPEAKS), and the unexpected place takes an arrangement none of the others has.
- First or corrected picture: engine/art_direction.py remember, ask_choice, choose. The second look that is bought anyway sees both pictures and may keep the first. Code then puts it back, renders and audits again before the review is saved, or returns to the new one if a check fails. A picture refused as a repeat never returns. When most slides changed, the full review runs instead and the newest picture stays. Tested with a stand-in reviewer only.
- Unrelated fallback: when the creative call orders nothing for a slide and the plan's picture is a trading screen, office, skyline or an exchange building on a story that is not about the exchange, the slide is set in type, at most three a post. 95 of 526 planned pictures in December match a wider word search for such scenes. From the fourth on the picture is still bought, with a printed warning. In the IPO rehearsal the exchange building on slide 2 is gone. The other post's picture seen there in round twelve came from the rehearsal tool, not from production.

Fifteenth round (29 December 2026; the same real, unpublished production post, evening-2026-12-29-v2, six switches on for it alone; actual inputs, no stand-ins, nobody touched the output; file round-15-answers-and-costs.json):
- Result: every blocking audit check, the fresh reader (5 of 5) and the desk review pass after three review rounds. The scorecard says needs-repair only because the cover is still.
- Lifetime cost: 92,751 model tokens (DeepSeek 11,658, Sol 11,277, Opus 25,761, Sonnet 44,055) in 9 answered calls; 8 pictures $0.158; 1 cover film $0.0446, refused; $0.2046 in all. Three runs. Not billed: two DeepSeek HTTP 500, one Claude request refused by a limited account. Avoidable: 17,830 tokens on two rechecks of slide 5, and the film. Picture prices are estimates.
- References: one of six lent something (20261128-191440-shots-18: two-handed grip, tilt, hard sun, one saturated cloth, on cover a). Opus chose cover c, a price tag as a sail, and said none of the six helped it.
- Fault 1, cover: the headline box hides the tag's eyelet, string and clipped corners. art_direction.empty_side() returned None when words stand above and below, so the order asked for no empty room; 27 of 80 saved cover options do that. The film failed for the same overlap (type_over_motion 0.431). Fixed in E-618: 13 of the 27 now reserve both ends, 14 leave too little room and the build says so.
- Fault 2, slide 6: the bar comparison was refused, because inner_slides.stands() took "in previous fiscal" but not "in the previous fiscal". Fixed in E-618. A refused drawing still falls back on the slide writer's own picture line: an ordinary warehouse.
- Fault 3, not fixed: nothing compares a bought picture with its order. Slide 3 has no channel, slide 5 shows eleven bowls for twelve, slide 7's sail is not shortened. picture_orders.reviewer() already writes the checklist; no reviewer is given it.
- Fault 4, not fixed: Opus's CHECK lines (slide 3: Hormuz is not in the fact list) reach nobody. The article does support that line.
- Accuracy: all printed figures, periods and attributions agree with the article; six figures also with a second outlet carrying the same release. Two confirmed risks were left out: paddy prices up 15% to 18%, working capital up 15% to 20% on late payments.
- E-616 (sentences-ties-surprise.patch): 14 of 76 historical long lines fixed by code with period, hedge, basis and source kept; a false West Asia line on slide 2 replaced by the plan's own; 3 flags on 46 saved posts, 1 right and 2 arguable. The planner's surprise and visual subjects (switch 36) are unproven: off here, so that the saved plan was not bought again.
- E-617 (login-looks-after-itself.patch, rm-inbox-login-state.patch): the usage job renews the Codex login early and only when it can save it; saved with three tries and read back; health states apart from limits and outages. Offline tests and the real CLI against a mock server. NOT SEEN in production: no renewal was due in this run ("Codex login unchanged"). OpenAI's guidance advises against such a login for public repositories.

Fourteenth round (29 December 2026; one real, unpublished production build with the four switches on for that post only; actual inputs, no stand-ins):
- Story chosen from the day's feeds: basmati export revenue seen up 18-20% on about the same tonnes (Crisil Ratings). Post evening-2026-12-29-v2, request build-20261229-180000. Run from the test branch with build-now.yml's own build step; nothing was saved to main, published or scheduled. Engine code frozen at dd9965fc plus the trial's own carrier files.
- Result: FAILED at stage "slides". Readiness, market, selection, facts and plan passed. Opus, pictures, layout, render and Sonnet review were never reached, so there are no covers, no references sent, no corrected pictures and no certification. The creative switches are still unproven in production.
- Sequence: 16:54 IST DeepSeek answered the first request with HTTP 500, the engine parked the request, and the same request was continued at 17:21 (a second machine). Facts and plan done. Slide words: first answer refused, second refused, third request HTTP 500, parked, continued 17:33 with the saved answers; fourth answer refused, stop at 17:34.
- Cause of the stop: slide 5 (operating margins). The planner (Sol) wrote a second line of 18 words against its own limit of 16 a sentence, and the plan was accepted with a "reword" mark. DeepSeek then had to fit the group's name, the term explained, the size and the period into 16 words, and answered with 20, 20 and 24. The controller has no repair at this stage.
- Offline, no call: the planner's own line without its last two words ("this fiscal") is 16 words; with the second paid answer's body it passes check_all and clear_copy. With the third answer's body clear_copy still asks for the cause. So one free cut would have let the build go on.
- The switches did not cause the stop: slide_build's limits are those of main, and the creative call comes later. The plan's extra key "feeling" was answered correctly by the real planner for the first time: gain, second strain, "Exporters could earn more even as shipments take longer."
- Planner's angle, judged: safe but flat. The cover question is "Why does Crisil Ratings expect basmati revenue growth?", which makes the rating firm the subject. The surprise, more money from about the same rice, stands in the planner's own caption and on slide 4.
- Shortlist computed afterwards by the frozen code (free; NEVER sent to Opus): weak. No subject matched; "exports" is read as a deal, and rice, grain, sacks and ships are not in the subject words. Six places: 20261130-173110-shots-39, -13, -42, 20261207-172447-shots-11, 20261126-214040-shots, 20261130-173110-shots-12.
- Money facts: all six planned figures agree with a second outlet (both report the same Crisil release, so it is one origin). Two sentences by DeepSeek were wrong: slide 3 said transit times rose "from the earlier 80-90 days" (replaced in the next answer), and slide 2 said buyers in West Asia pay more "a full year after volumes held flat" (the source names no region and says volumes are flat THIS year). No check caught slide 2; it would have gone on to the review.
- Totals: 22,935 tokens (Sol 11,277 in one call; DeepSeek 11,658 in four answered calls), two further DeepSeek requests ended in HTTP 500, Opus 0, Sonnet 0, pictures 0, about $0.002. One request, three runs.
- Metering gap: a request that ends in HTTP 500 is not written to the relay's usage file (deepseek_proxy writes only after an answer), so the engine's receipts show four DeepSeek requests, not six.
- Side effect outside the post: Codex refreshed its login during the plan call. RM_SECRETS_TOKEN is not set in the repository, so the new login could not be saved (codex_auth.sh warned) and the stored one may be refused at the next Sol call. In the 40 build-now runs read before this, the login had not changed once.

## Reproduction
Thirteenth round: on the branch, `python3 studio/benchmarks/creative-trial/feeling.py prepare WORK` makes the first brief (commit of feeling-start.txt; the code has moved on since, so its fingerprints refuse newer code). The patch feeling-from-the-plan.patch is the round's change against the twelfth round.
Sixth round: trial-answers.json holds the three answers. Pass each through creative_director.extract, offered_ids, normalize and problems, and its strategy through inner_slides.plan.

Fifth round: apply the three patches, then `python3 engine/inner_slides.py <post folder>` says what each SLIDE line would do and how many pictures need not be bought; `python3 engine/cover_layouts.py spec.json color.json facts.json out/` checks a cover spec and writes its page. slide-lines.json holds the four stories' lines and covers.json the four cover specs.

Fourth round: apply the patches, then `python3 engine/artwork_brief.py compare evening-2026-12-27-v2 --out /tmp/x`. It writes both briefs and the sheet and calls no model. pages-round-three.json gives every page of the third round as measured: words, sizes, boxes, colours and the public source of each picture.

Open the slides of the posts in cover-and-slide-labels.csv beside its labels (S screens, B buildings, I industry, P product, D desk, H people, L leader, C cover repeat). Read RULES and worked_motions() in creative_director.py, the SYSTEM text and briefs() in slide_build.py, COMPOSITION in compose.py and picture_problem in grammar.py.

## Root cause
1. The motion advice names cloth, ribbons and two hands tilting, and feeds back motions that passed. All 30 covers sway, swell, tilt or pour.
2. Two saved pictures (bookmark IDs 20261128-191440-shots-42 and -43) each guided 9 covers. 74 of 126 were never used.
3. DeepSeek orders the inner pictures before Opus runs. Opus then writes a direction for each slide in cover-strategy.md and no code reads it.
4. Rules require a picture on every slide, ban type-only slides, and want a market picture on market slides.
5. 18 layout names collapse into a few; 8 of them are "picture on top".
6. Only 47 of 251 saved palettes were offered over 30 posts. Memory is five posts, and builds of the same day can't see each other.

## Recommendation
Principle: show the thing that changed, not a mood about it. For each story name the subject, one verb, and how the subject itself performs it. Seven visual languages: object as evidence, drawn by the data, document or archive, type as the picture, map or diagram, real credited photograph, illustration. One lead and one support per post. Preferences, never new gates.

Directions, preferred first:
- Stylam: one board cut in five strips, grain unbroken; a sample catalogue; five layers from the edge.
- US-China: the real NYSE with its Christmas lights; two containers meeting; the Shanghai to Los Angeles lane.
- Patanjali: colour stopping at 311.40 rupees under a 400 cap line, to scale; an order slip marked on hold; a portrait seen through two pause bars (not advised, his role is not in the facts).
- RBI: 600 boxes with one fallen out (1.17 of 700.87 billion dollars); the 1835 double mohur behind RBI's emblem; figures sized by value. The published tiger cover may still be the best cover.
- SpiceJet: a departures board; the real red tail; a spice box with one empty bowl (an edited photo, tone risk).

Eight-slide storyboards exist for Stylam, RBI and SpiceJet. Their words, scale and layout are in sample_pages.py, their colours in sample-palettes.json.

Second round, Archit's answers: metaphors allowed when they carry the story; no fixed illustration share; up to three type-only slides; black allowed; no slide 3 repeat; leaders' faces only when relevant; still covers; saved artwork as inspiration unless rights permit; no misleading photorealistic picture of a real place or aircraft, clearly illustrated ones allowed.
- The existing two cover options become one story-led and one artwork-led. Same call, same count.
- Made offline for the five stories: ten covers in five languages (craft bench, torn-paper collage, packaging, stamp and Indian painting, one colour in a grey photograph) and three full carousels (Stylam, US-China, RBI). Preferred: Stylam boards, a 1790 Chinese export plate with an American eagle, a sealed tin marked on hold, the published tiger with one coin slipped out, SpiceJet's real red tail.
- First small step proposed, not approved: (1) the catalogue as data; (2) Python replaces the 126-picture taste sheet with six readable pictures and their notes, matched on confirmed facts, at most two of a kind, one place kept for an unused picture; (3) an advisory check that parts add up to a total, which also asks why a part was dropped. All off by default.

Third to fifth round, three separate patches, new files only, no existing file touched and no caller. Codex's findings:
1. Totals: figures are compared only with the same owner, currency and written period, and when the facts say one is part of the other (or it is a named slice of a total of the same measure; never net of gross). Nine cases of numbers that fit by chance now give nothing. It stays silent when a fact doesn't name its period or owner.
2. Subject: the association table is gone. A subject match needs the thing itself (gold, train, food), named in the first fact or in two. Airline, China and oil match nothing. Each picture says `shows gold` or `suits fall, policy`.
3. Relevance first: a recent picture steps back only for a rested one that fits at least 0.6 as well, and says why it came back.
4. Only facts marked OK are read. DROPPED, HOLD, unmarked facts, headlines and the facts' own background lines have no influence. With no confirmed fact there is no shortlist, and today's call stands. Until now HOLD facts did count, which was a real fault.
5. Learning from Loved, Fine and Wrong: design only, described below.
- artwork-shortlist.patch also holds engine/artwork_brief.py, which rewrites today's brief in four places and calls no model. If today's wording changes it stops with an error.

What I did by hand in the third round, and how the engine could do it:
| By hand | Today's engine | Needed |
|---|---|---|
| The idea for each cover | Opus's creative call | Nothing new; only a paid test shows whether it reaches this level |
| What to borrow from a reference | the same call, from thumbnails | the six-picture sheet |
| Finding archive pictures (7 of 10 covers) | library.py searches the Library of Congress and Chicago; no builder step calls it | search words in the same answer, Cleveland as a source, code takes a clear match or falls back to Seedream |
| Picture plus headline, line and date (Nifty, chip bill, bonds, UP) | three text boxes over one picture | can be set today |
| Tilted labels, signs (dividends, Nvidia) | not possible in part | tags on points Opus names: built in round five, tested by rule only, not looked at on these two covers |
| Type as the picture, words inside a scene (gold, TDS, gold 2027, Sundaram-Clayton) | not possible | built in round five: cover_layouts.py |
| Inner slides that use the cover's object as chart, scale or page | the planner sets pictures before Opus; only slide 3 is changed afterwards (slide_fields.cover_echo) | built in round five: inner_slides.py draws them; calling it before pictures are bought is integration and waits |
| Fixing overlaps | fit_type and the contrast checks | nothing |
- Permanent principle from Archit: the artwork decides how a story is shown, the news decides what is shown.
- Archit's covers: Stylam cutting mat (redrawn as a real cut with rule, knife and offcuts), US-China containers, Patanjali stamped order, RBI tiger (gold $2.089 billion now told apart from all reserves $1.17 billion), SpiceJet red tail.

Engineering, with no added AI call, shell command, bought picture or review:
- Opus's existing creative call returns short fields per slide (language, subject, treatment, and none, data, type, archive, real or generated) in place of the unread strategy text. Python reads them at the picture-buying step, so the stage order, saved words, caching and targeted repairs stay valid.
- Python: one sheet of the last 12 covers, a count of recent references and motifs, rotating palette offers, templates for type and data slides, a list of real photos for named places, and a look in the free archives first.
- Keep: facts, contrast, header band, no invented lettering, colour stage, budgets, retries, payment safeguards, 110,000 token target.
- Change: picture on every slide, market picture on market slides, slide 3 repeat, near-black ban, bought clip. Remove: ban on type-only slides, cloth and hands examples, labels that don't match the pixels.
- Add: never generate a real named building, aircraft or person as if photographed.
- Six switches, off by default, each reversible alone.

What integration would have to change (none of it done): cover_build.problems asks every option for a picture, so type-only covers fail there; grammar.picture_problem wants a picture plan on every slide; "Artwork 60/40" wants a saved picture as the base; the cover's loop needs a motion for a cover without art; the picture buyer must read inner_slides.plan before it buys.

Questions for Codex: is the rule that ties a figure to its label strict enough, and should the unquoted class be repaired? Is 0.6 the right line between relevance and novelty? Archit wants saved artwork used as inspiration unless rights permit, and no rights are recorded, so the new brief sets `chose` to null; the check "Artwork 60/40" in carousel.py still asks for a saved picture as the cover's base in 60% of posts. Recent covers already do without. Should that check count a named reference instead?

Next, waiting for Archit: judgement of the two finished carousels, and whether to prepare the production change behind a switch that is off. Questions for Codex on the ninth round: should a paragraph slide be allowed a picture at its side, and should code set the edition label? Questions for Codex on the sixth round: is the pledges patch narrow enough, and should agrees and promises follow, and should the unused cover layouts be dropped rather than merged?

### How Loved, Fine and Wrong would teach the selection (design only, nothing built)

Where the verdict comes from: the existing rating (studio/ratings.json, /rate, the app's one tap). Nothing new is asked. A post published without a word counts as Fine, as the colour shelf already does.

What is remembered: at the final render code writes one row for the post from answers that already exist: story types, layout, medium, the reference by ID, what it lent, literal or metaphor, and what the inner pictures did (chart, scale, page, type only, scene). No model describes anything.

How a verdict is spread
- Words from Archit that name a part ("wrong headline", "loved the tiger") touch that part alone. The rating step already reads the notes; code only stores the parts it names.
- A one-tap Loved or Wrong adds a quarter point to each trait, because it doesn't say which one earned it. Fine adds nothing.
- Wrong is kept to that reference with that treatment, as the colour shelf keeps it to that artwork. It becomes general only when Archit says so.

How it is used
- A trait counts from three verdicts on. Its score is (loved - wrong) / (verdicts + 4), so few verdicts move little.
- It changes the idea score by at most a quarter, after relevance and before novelty. A direct subject match, the unexpected place and the story-led cover are not touched, so taste can still change.
- Only the last 60 rated posts count. Every shortlist says when taste moved a picture up or down, and one switch turns it off.

What stands in the way: 19 ratings exist. Seven carry a colour verdict (six Loved, one Wrong) and none is newer than 8 December. Several Loved ones have no comment. On that base any score would be noise. It is worth building once about 30 carousels have a verdict, which needs one tap a post.

Offline test before use: hide the newest third of the ratings, learn from the rest, and check that Loved covers score above Wrong ones. If they don't, it stays off.

Fifteenth round, recommendations (none built, waiting for approval):
- Give the one existing slide review each picture's short checklist (picture_orders.reviewer) and the cover's "visible" list. No extra call; a wrong count or a hidden detail then uses the correction already allowed.
- Don't buy a cover film while a box stands over the moving object. One boxed case only, so measure first.
- Keep at least one confirmed counterweight when the report holds one. Put the caption's surprise on the cover.
- Then one new story, as the next proof.

Fourteenth round, recommendations (the first four are now built in E-616):
- Plan and slide words: where a planned sentence is over by one or two words and ends in a period the headline or fact already carries ("this fiscal", "this year"), cut it by code before anything is asked; keep the cut only when every check passes. Same place as shorten().
- Refuse nothing new, but tell the writer the free words left: "16 words, of which the group's name takes 3 and the term 5".
- Shortlist: "exports" alone is not a deal; add rice, grain, crop, cargo and ship to the subjects.
- Cover line: ask the planner for the surprise the story holds, not for the source's opinion; the caption had it.
- Relay: count a request when it is sent, also when it ends in an error.
- Set RM_SECRETS_TOKEN, or a refreshed Codex login is lost each time.

## Expected improvement
Measured in the trial: creative tokens 2% lower, inside normal variation, and one inner picture in 18 saved, under $0.01 a post. The earlier estimate of $0.05 is withdrawn. Tokens level for the creative call, slightly lower for DeepSeek. The fourth round's 3% smaller input is an estimate from a fit, not a measured call.

## Risks
Thirteenth round: the real planner has never been asked for a feeling; a wrong one steers all six references, and the creative call can only drop a reference, not see others. Opus may follow the word it is given. All suitability figures are one person's.
Twelfth round: a story-led cover may name no saved picture when switch 30 is on, which loosens gate "Artwork 60/40" for that case; only correct tone cards help; variety falls; about 850 more input tokens in the creative call. Opus has never been asked in the new form.
New templates may cause more layout repairs at first. Data-led posts can become a habit of their own and are cooler than the illustrated covers. Labels are one reader's judgement. Sample photos need licence and credit confirmed before any published use.

## Tests
Fifteenth round: full suite 2,834 pass, 1 fails (test_lean_roles.py::test_switch_is_one_post, on main too), code of the branch's last commit. New: test_sentence_and_ties.py, test_codex_login.py, test_cover_room.py.
Thirteenth round: 26 new tests in engine/test_plan_feeling.py. Full suite 2,784 pass, 1 fails (test_lean_roles.py::test_switch_is_one_post, on main too); rules_check passes. Both carousels pass every stage in engine/rehearse.py with the switches on, 73 of 73 audit rows each (hand-written creative answers, stand-in review, no purchase). Switches off: 1,431 of 1,431 outputs over the December posts equal main's.
Twelfth round: On the final code 2,758 tests pass and one fails, test_lean_roles.py::test_switch_is_one_post, which fails on main too. carousel_replay.py cases 327 of 327, faults 17 of 17, sessions 10 pass and 1 fails (postmarket-2026-12-21-v2 slide 6), word for word as on main. rules_check passes.
Ninth round: 137 tests of the brief, shortlist, looks, concept check, placement, forms, layouts, inner slides, totals and false refusals pass, two of them new for the drawings. All five patches apply together on main. The full suite was not run.
Sixth round: 90 tests of the brief, the shortlist, the layouts and the inner slides pass after the corrections, two of them new. Fifth round: 92 new tests pass (39 for the shortlist and totals, 8 for the brief, 45 for the layouts and inner slides), and the existing cover_build tests with them. The earlier modules are also checked for having no caller and that no call is made. The full suite was not run: only new files were added. The samples of the first two rounds were rendered offline and checked by eye. Proposed: replay ten saved stories with all switches off (output must be identical), then one switch at a time on saved answers, then five stories old and new, which is paid (about $1.10) and needs Archit's approval.

## Related
The pictures themselves can't be stored here, because this area takes text files only. The published slides are in the repository.
