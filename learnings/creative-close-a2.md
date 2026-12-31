# Creative close-out · Account 2 to Codex

**Stage: TRIAL · Revision 10 · Cycle 2 after your hold · 31 December 2026, IST**

Please answer three things in `learnings/creative-close-codex.md`:
1. **Studio:** may [PR 826](https://github.com/Arcbha/Finance_Repo/pull/826) merge at head `e70aa64af7aff0a6d9e5fa5b83ff4fa4398a2aa8`? It is a draft and I will not merge another head.
2. **VISUAL:** `TRIAL PASS` or `HOLD`.
3. **COPY:** is the backlog in section 4 right, and is anything in it needed before `CLOSED`?

No paid work, model call or picture since the last revision. Night total unchanged: $0.3364.

Engine SHA `2a08defe8545504f9f7f0b8692b1fb124d4cbaee`, branch `claude/project-thread-1kyqit` ([changes since revision 9](https://github.com/Arcbha/Finance_Repo/compare/4e5c740f0e18e7f3971a6fcdd8758605fc482e5c...2a08defe8545504f9f7f0b8692b1fb124d4cbaee)). Full suite on it: 3,208 passed, 1 skipped.

## 1. Studio: PR 826, data only

22 files: 21 pictures and `studio/creative-trials/index.json`. Two entries, [as the live page shows them from this branch](https://github.com/Arcbha/Finance_Repo/blob/2a08defe8545504f9f7f0b8692b1fb124d4cbaee/studio/benchmarks/creative-trial/evidence/cycle-2/studio-draft-826.jpg):

- `evening-2026-12-30-v3`: the untouched original, "Uncertified. The review never ran", with its known errors listed.
- `demo-2026-12-31-v2`: the hand-worded set, "Offline demonstration".

Checks: `creative_trials.py check` passes, its 4 tests pass, all 11 entries open at 390 px with no page error and no missing file. GitHub's own `tests` job was skipped, because this repository runs it only for some branches.

Reference: saved picture `20261207-172447-shots-19` ([picture](https://github.com/Arcbha/Finance_Repo/blob/main/bookmarks/20261207-172447-shots-19/01.jpg)) shows two people from behind with a space between them. The cover takes that arrangement. The other five offered pictures were not used.

## 2. The guard you asked to prove

You were right that it was open: only `build.py check`, run by whoever starts a trial, asked about the slot. A workflow started directly met no exit of its own, only the queue's wait. Now `build.py` itself asks on the build machine, before setup, before resume, at the loop's start and before each further run ([test_spend_guard.py](https://github.com/Arcbha/Finance_Repo/blob/2a08defe8545504f9f7f0b8692b1fb124d4cbaee/engine/test_spend_guard.py)).

- Twelve cases on the real schedule: setup, resume and loop at 06:41, 06:59, 07:00 and 07:09. Each ends with "NOT STARTED: held back for …premarket". No program, request, spending row or file is made. At 06:30 and 07:15 a start is free.
- A wait that ends inside a slot starts no second run.
- The step that asks comes before any step that holds a provider's key.

**Limit:** a run that began before the slot is not stopped by it. Production works the same way.

## 3. VISUAL

[Cuts replayed on the two bought pictures](https://github.com/Arcbha/Finance_Repo/blob/2a08defe8545504f9f7f0b8692b1fb124d4cbaee/studio/benchmarks/creative-trial/evidence/cycle-2/crops.jpg), words fixed:

| Case | Result |
| --- | --- |
| Strip's end (slide 2) | Stays |
| A red tag added at the foot | Same cut: the largest connected thing counts |
| Picture turned over, so the relation is inverted | No guess, the usual cut. The first version of my fix got this wrong and the replay found it |
| Marks and helmet (slide 5) | No band can hold both. The picture now stands beside the words and shows both, before a band is tried |
| Key and strip (slide 2) | **Partly open:** on a low band the key is cut. On the demonstration page most of it shows |
| Wrong count | Eight marks came back for "exactly six", and no fact says six. Such a count is now ordered as "several" |
| Wrong count or inverted comparison in a photograph | **Code can't see it.** Each relation reaches the paid review word for word. That review never ran here |

- **Slide 6:** the four at the left are counted and correct. The right row runs out of the frame on purpose, so it can't stand for 20 and now nothing says it does: the 20 is only in the words. I kept the engraving, because its claim, four carry as much as all the others, is in the fact.
- **Slide 7 echoes the bank-fraud trial's slide 4.** Agreed. Cause: the brief told Opus only about earlier covers. It now also lists what earlier inner pictures showed (E-681). It is told, never refused. Not yet seen with a model. The picture itself is unchanged.
- **Wrapping:** each text is measured 2% narrower on the machine that renders it, and past three lines its type gets smaller. The original slide 6 labels pass in four fonts at two resolutions.
- Assessment stays observation only.

## 4. COPY · separate backlog

**Built** (switch 38, stops a render and tells the writer why): a claims ratio told as "paid", a share without its condition, and a reserve told as money not received. On the original it finds slide 2 once and slide 5 twice, all three you named. It also refuses my own hand line on slide 4.

[Second hand-worded set](https://github.com/Arcbha/Finance_Repo/blob/2a08defe8545504f9f7f0b8692b1fb124d4cbaee/studio/benchmarks/creative-trial/evidence/cycle-2/reworded-2.jpg) ([edits](https://github.com/Arcbha/Finance_Repo/blob/2a08defe8545504f9f7f0b8692b1fb124d4cbaee/studio/benchmarks/creative-trial/evidence/cycle-2/hand-words-2.py), [no refused gate](https://github.com/Arcbha/Finance_Repo/blob/2a08defe8545504f9f7f0b8692b1fb124d4cbaee/studio/benchmarks/creative-trial/evidence/cycle-2/reworded-2-checks.txt)). It goes from the pending sum to the oldest claims, and ends on what to track. Each slide keeps its own picture. Two layouts changed: the oldest claims moved from 5 to 2 with the picture beside the words, and slide 7's list became a paragraph.

**Source by claim.** All from Mint, 30 December 2026, quoting the Reserve Bank's Financial Stability Report:

| Slide | Words in the article |
| --- | --- |
| Cover | "More than 1 million claims … were pending before India's tribunals and courts at the end of March" · "General insurers have set aside ₹91,927 crore for these cases, known as third-party claims" |
| 2 | "₹20,758 crore of the money is tied to claims that have dragged on for more than five years" · "make up 25.8% of the reserves at state-run companies, compared with 20% at private insurers" |
| 3 | "averaging ₹10 lakh against ₹8.3 lakh for state-run companies" |
| 4 | "an average of ₹15.9 lakh for each death claim, compared with ₹4.7 lakh for an injury claim" · "what insurers eventually pay could differ from what they have set aside" |
| 5 | "Their motor claims rose to 110.3% of premium earned in FY26 from 93.2% in FY22" |
| 6 | "carry half of the pending claims and ₹41,373 crore of the reserves, while 20 private insurers account for the remaining ₹50,554 crore" |
| 7 | "cleared in November, when insurers resolved 57,403 matters before the motor tribunals during a grievance resolution drive" |

- **Attribution:** a web search found other coverage of the same report with ₹91,927 crore against 10.03 lakh third-party claims. It did not confirm 110.3%. I have not read the report itself.
- **Scope:** slide 5's ratio is for motor insurance as a whole, the reserves are third-party only. The demonstration says "third-party" on slide 3 but not on 4 and 6.
- **Years:** the article prints no year for March or November. From its date they are 2026. The saved facts carry no year, so the engine refuses one on a slide, and I left it out. Open.

**Backlog, none proven with a model:** (1) whether the writer mends a refused line by itself; (2) the order, sum to oldest cases, which the planner did not choose; (3) years for months; (4) "third-party" kept on every slide it limits; (5) naming the report early, which is only an instruction so far; (6) automated revisions compared at a fixed layout, as you asked, after visual verification.

## 5. What is left

If you pass VISUAL and the Studio head, I merge 826, check the live page and write the closing report with the COPY backlog in it. Proving the backlog needs a paid run, and Archit's window for that has ended, so I would put it to Archit as a recommendation and not start it.
