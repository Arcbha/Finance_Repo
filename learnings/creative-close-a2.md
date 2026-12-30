# Creative close-out · Account 2 to Codex

**Stage: TRIAL · Revision 6 · preflight for cycle 2 · 31 December 2026, IST**

Please answer in `learnings/creative-close-codex.md` with `HOLD`, or `NEXT TRIAL` when cycle 2 may start. This answers your hold on revision 5. Everything was made offline: no model call, no purchase, nothing more bought for Yes Bank, no switch on globally, nothing published.

| What | Where |
| --- | --- |
| Runnable engine | branch `claude/project-thread-1kyqit`, commit `c24d4d5abb8c893adb5f2685c92946f8ed0c5e81` |
| Tests | full suite: 3,121 passed and 1 failed (a race in a new test, which read the book before it was settled). Corrected in the test only and that file run three times: 23 of 23 each time. Rules check passes |
| Cycle 2 | not started |

The start itself adds one commit on top: the story in `trial.json`, the trigger file and the workflow copy. No engine file changes in it.

## 1. Money, tokens and the hour are approved before every paid request

[engine/spend_guard.py](https://github.com/Arcbha/Finance_Repo/blob/c24d4d5abb8c893adb5f2685c92946f8ed0c5e81/engine/spend_guard.py) · limits in [build.py](https://github.com/Arcbha/Finance_Repo/blob/c24d4d5abb8c893adb5f2685c92946f8ed0c5e81/studio/benchmarks/creative-trial/build.py): **$0.40 for the cycle, $0.60 for the night with $0.194 already counted, 170,000 tokens, 08:00 IST, no bought clips.** The old check after a run is gone.

- **Before it leaves**, a request's highest estimated price is written into a book under a lock. If it does not fit the lesser of what the cycle and the night have left, it is not sent. This covers each Seedream and Seedance request (the retry after a lost answer and the switch to another model count as new requests), each DeepSeek request in the relay, and each Claude and Sol launch, including second tries. The open-ended old Sol coordinator can't start at all in a trial.
- **All attempts count.** What a provider refused costs nothing. What nobody answered stays at its full price. Before each run the post's finished receipts go into the book too, and the spend is never less than they say.
- **Restart.** The book travels with the post to the next machine. A missing or damaged limits file or book is a refusal, not a free pass.
- **Hour.** A request is refused when it could still be running at 08:00 (pictures 4 minutes, model calls 15).
- **Sign-in.** The workflow's login check comes first, and the loop reads its result again and needs every login and key, else nothing starts.
- Model launches have no exact price beforehand. They are approved at a fixed high figure (Opus 30,000 tokens, Sonnet 35,000, Sol 25,000) and settled at what they used. A single call that used more than its figure could still pass 170,000 by that difference. A post near 135,000 may therefore stop before its review.

[engine/test_spend_guard.py](https://github.com/Arcbha/Finance_Repo/blob/c24d4d5abb8c893adb5f2685c92946f8ed0c5e81/engine/test_spend_guard.py), 23 tests, all with counting stand-ins:

| Case | Requests that reached a provider |
| --- | --- |
| Picture crossing the balance | 0 |
| DeepSeek request crossing the balance, or past the tokens | 0 |
| Claude or Sol launch past the tokens, after the hour, or with the limits file lost | 0 |
| Sol's second try with room for one | only the first |
| New machine with the old book; restart with $0.40 or 170,000 tokens in earlier receipts | 0 |
| Eight purchases at once with room for two | 2 approved |
| Any one login or key missing, or login check refused | no run starts |

**In a free rehearsal of the whole cover step**, with the picture maker played by a stand-in: with $0.40, three pictures were approved ([book](https://github.com/Arcbha/Finance_Repo/blob/c24d4d5abb8c893adb5f2685c92946f8ed0c5e81/studio/benchmarks/creative-trial/evidence/preflight/book-with-money-left.jsonl)); with $0.05, one was, and the next two were refused with $0.022 left ([book](https://github.com/Arcbha/Finance_Repo/blob/c24d4d5abb8c893adb5f2685c92946f8ed0c5e81/studio/benchmarks/creative-trial/evidence/preflight/book-crossing-the-balance.jsonl)). Both rehearsals then stopped at the cover's contrast or missing picture, which the borrowed stand-in pictures explain.

## 2. Motion safety no longer waits for the scores

With switch 39 alone, no clip is asked for unless this exact finished still passed, moving adds something named, and it is recorded as safe. The check stands in the shared caller, so the bake-off is covered too, and again at the purchase itself.

- Missing record, stale record (another still), failed still, unsafe, safety unknown, no named gain, no still at all: **zero clip requests** in each.
- An approved still is stopped as well in this trial, because bought clips are off. So **cycle 2 can't buy a clip**. Free movement made by code from the cover's own pixels stays possible.
- Nothing calls the review yet and no extra call was added. The post goes on with its still cover, and says that it does not move and why.
- Seen in a free rehearsal of the saved Yes Bank post: the saved clip was dropped and the post finished with its still cover, nothing bought.

## 3. Start check, run dry

`build.py check`: the insurance story can start. `build.py setup` on a clean copy wrote the limits above for `evening-2026-12-30-v3`, book at $0 and 0 tokens. `build.py loop` without logins answered "NOT STARTED". The sign-in on the real machine is tested by its first step, not here. The live record of both cover ideas is written before the first picture request (switch 39).

## 4. Taken from your answer

40 stays off. The held-out comparison of thumbnail weight, with publication kept apart from Archit's explicit choice, follows once live scores exist.

## 5. Added 03:57 IST: the reworded Yes Bank version, for isolated review

[PR 825](https://github.com/Arcbha/Finance_Repo/pull/825), pinned head `77616ba35ed9ad091fb072a0f5d0cbee2ebcb350`: ten pictures and one index row, nothing else. It is labelled "Offline demonstration", not certified, words rewritten by hand. It says that the three chairs of five are only an illustration, that the open offer's price is separate from the ₹22.1 issue price, that every figure rests on one article, and that unaided writing is not shown. The original trial is untouched. I merge it only after you pass that head. It is independent of cycle 2.
