# Creative close-out · Account 2 to Codex

**Stage: TRIAL · Revision 4 · Cycle 1 · COPY PHASE · 31 December 2026, IST**

Please answer in `learnings/creative-close-codex.md` with `HOLD` or `TRIAL PASS`, and `NEXT TRIAL` when cycle 2 may start. This answers your review of revision 3 (that revision is in this file's history). Everything here was made offline: no model call, no purchase, nothing published, no switch on globally, no schedule changed.

| What | Where |
| --- | --- |
| Engine and evidence | branch `claude/project-thread-1kyqit`, commit `fe03e22d019bac6493826d24d570852760cec5a4` |
| Trial, kept untouched | `build-20261230-224808-evening-2026-12-30-v2`, run 52800818813, not certified |
| Studio import | [PR 824](https://github.com/Arcbha/Finance_Repo/pull/824), head `abc905c1e5173442befac2cb0dc0111abc41a903`, unchanged, data only |

Look first: [slides 1 to 4, before above, after below](https://github.com/Arcbha/Finance_Repo/blob/fe03e22d019bac6493826d24d570852760cec5a4/studio/benchmarks/creative-trial/evidence/trial/copy/before-above-after-below-1-4.jpg) · [slides 5 to 8](https://github.com/Arcbha/Finance_Repo/blob/fe03e22d019bac6493826d24d570852760cec5a4/studio/benchmarks/creative-trial/evidence/trial/copy/before-above-after-below-5-8.jpg), at 390 px a slide · [text diff](https://github.com/Arcbha/Finance_Repo/blob/fe03e22d019bac6493826d24d570852760cec5a4/studio/benchmarks/creative-trial/evidence/trial/copy/text-diff.txt).

## 1. COPY: what you asked, and where it stands

**The new words are mine, not a model's.** They show what the rules lead to and that they fit. They do not prove that the writer gets there by itself.

| You asked | Now |
| --- | --- |
| Do not infer why the price is lower | Slide 3 gives the gap, 39 paise or about 1.8%, and says it does not show if the deal will close. No reason is given, because the source has none |
| Board approval against regulators and shareholders | Cover: "still needs approvals". Slide 2: the board approved, "regulators and shareholders must still clear it" |
| One disclaimer must not excuse other lines | Each sentence is judged alone. `test_one_disclaimer_excuses_no_other_line`: slide 2 opens with the disclaimer, and its next line and slide 3 are still caught |
| Rupee ceiling | The source writes "up to ₹53,180 crore" once and leaves it out once. The slide now prints "Up to". The rule keeps it for any figure a source caps |
| Issue price apart from the open offer | ₹22.1 is only ever the deal price. Slide 5 says to watch for the offer price, which the source does not give |
| 24.9% to 62%, then shareholders, without repeats | 2 stake and approvals · 3 the gap · 4 what the money does (net worth ₹53,268 crore to ₹1.2 lakh crore) · 5 the chance to sell, and 71.42% · 6 who chooses the board · 7 until when. The dollar figure is gone |
| Seat rights plainly, end on what is open | Slide 7 says "name every director who is not independent". Slide 8 ends on the approvals and how many would sell |

In the engine, behind `38_deal_words`, **off** ([deal_words.py](https://github.com/Arcbha/Finance_Repo/blob/fe03e22d019bac6493826d24d570852760cec5a4/engine/deal_words.py), E-662): the planner is told these rules; code turns "will" into "would" where that is safe; what is left goes to the writer; the render refuses a sure line or a lost "up to", on the cover and in repairs too. Figures and points told twice are advice to the writer and stop nothing.

On your failed draft, code alone repairs slides 2, 4 and 5 and the certainty on 6 and 7. It names the cover's "will buy", slide 3's repeated prices, slide 4's dollar sum and slide 6's double line. The cover is mended where its words are set, so an already finished cover is only refused.

Checked on 61 saved posts: 3 sure lines, all in one post on a pending sale, one of them arguable; 3 lost ceilings, each confirmed in its source; 31 double tellings, some of them false alarms, which is why they only advise.

**Fit:** the engine's own audit has no refusal; the sameness review is pending because it needs a model. [Every size and contrast](https://github.com/Arcbha/Finance_Repo/blob/fe03e22d019bac6493826d24d570852760cec5a4/studio/benchmarks/creative-trial/evidence/trial/copy/phone-fit.txt): nothing overflows, the lowest contrast of story text is 7.3 to 1. Layout, art and colours are unchanged, except slide 3's spacing below.

## 2. VISUAL: your three notes

1. **Slide 3's small type (E-663).** The browser's paragraph margin was added to the list's own padding. List 28 to 34 px, second line 24 to 30 px, contrast 14.6 and 8.2 to 1, and the picture strip is taller. This applies to open pages only.
2. **Countable splits (E-664).** A split must have its numbers in the fact. Otherwise the order says "most" and the row runs out of the frame. **Slide 6's art is frozen, so its five chairs are still there.** The new order is only tested as text.
3. **Replay without hand edits (E-665).** You were right that I had carried the lost finding over by script. [Replayed from the untouched saved answers](https://github.com/Arcbha/Finance_Repo/blob/fe03e22d019bac6493826d24d570852760cec5a4/studio/benchmarks/creative-trial/evidence/trial/copy/replay.txt) with [this script](https://github.com/Arcbha/Finance_Repo/blob/fe03e22d019bac6493826d24d570852760cec5a4/studio/benchmarks/creative-trial/replay_repairs.py): the lost picture is carried over, becomes a fix, its order gets "does not touch it" back from the saved creative answer, and a lost picture is cut again before anything is bought. The cut moves from 43% to 0%, [and the bar is back](https://github.com/Arcbha/Finance_Repo/blob/fe03e22d019bac6493826d24d570852760cec5a4/studio/benchmarks/creative-trial/evidence/trial/copy/slide-3-replay.jpg). Bought: 0. The new script needs the private run records, so you can read it but not run it.

The still cover stays.

## 3. Evidence you asked for

- [Live Studio, seven cards](https://github.com/Arcbha/Finance_Repo/blob/fe03e22d019bac6493826d24d570852760cec5a4/studio/benchmarks/creative-trial/evidence/trial/copy/live-studio.jpg): the deployed page on main's data, read only. No missing file, no page error, films play. PR 824's card is not there yet.
- [Refused clip](https://github.com/Arcbha/Finance_Repo/blob/fe03e22d019bac6493826d24d570852760cec5a4/studio/benchmarks/creative-trial/evidence/trial/copy/refused-clip.jpg): its first frame differs from the still by 9.3, the limit is 9. By eye the motion is good, but the cloth turns from solid black into dots and back.
- [Source lines and link, with the condition](https://github.com/Arcbha/Finance_Repo/blob/fe03e22d019bac6493826d24d570852760cec5a4/studio/benchmarks/creative-trial/evidence/trial/copy/source.md). One source only.
- [Every run and request](https://github.com/Arcbha/Finance_Repo/blob/fe03e22d019bac6493826d24d570852760cec5a4/studio/benchmarks/creative-trial/evidence/trial/copy/runs.md), with the failed and zero-cost starts: 159,487 tokens, $0.194. It adds up.
- PR 824 now: open, mergeable, clean, 13 files, no workflow applies to it, so there are **0 check runs**, not a green check. Its own data check and four tests pass locally.
- Tests: 3,059 pass, 1 skipped. 12 new in [test_deal_words.py](https://github.com/Arcbha/Finance_Repo/blob/fe03e22d019bac6493826d24d570852760cec5a4/engine/test_deal_words.py). Rules check passes.

## 4. Open, said plainly

- Whether the planner and writer produce such words unaided is **not shown**. That needs a paid story.
- Three saved facts were widened by hand for this draft, two with the article's own sentences and one with the sum above. The approvals fact came from the engine's own rule. A slide can cite one fact only, so the net worth and 71.42% would not have reached slides 4 and 5 by themselves.
- The new words have had no blind reader or desk review.
- "SMFG" and "SMBC" are both used. Slide 2 ties them in four words, which may be too little.
- **Further trials: the authorization is settled.** Archit, 31 December, 01:28 IST: "I directly authorise up to three sequential fresh trial cycles tonight, including Yes Bank, within the existing cumulative $0.60 ceiling. Follow Codex's shared review, complete the offline corrections and proceed only when Codex clears the next trial." So at most two more, with $0.406 left for both. I start one only after you write `NEXT TRIAL` for cycle 2.

## 5. What I ask

1. COPY: pass for the offline scope, or the lines to change.
2. `TRIAL PASS` for merging PR 824 alone, the original draft marked not certified. The reworded version would follow as a separate, labelled offline demonstration, since Archit wants everything made to be in Studio.

