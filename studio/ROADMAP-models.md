# Roadmap — same taste, cheaper models

Goal: reach the Opus level (spacex-earnings / eternal-q2) on each part of a reel, write down *why* it works, then hand
that part to cheaper agents and models and prove they hold the level. One area at a time, in this order:
**1 Visuals → 2 Script → 3 VO → 4 SFX.** Numbers come from `studio/TOKENS.md` (`python3 engine/tokens.py`).

## Where the tokens go today (Opus everywhere, visuals only)
| reel | weighted | director | main chat | critic |
|---|---|---|---|---|
| spacex-earnings | 5.3M | 2.7M (139 turns) | 2.3M | 0.3M |
| eternal-q2 | 4.8M | 2.7M (121 turns) | 1.8M | 0.3M |
| bajaj-ireda-jfs-q2 | 3.4M+ | 3.2M (115 turns) | 0.1M | in progress |
- ~85% of the weight is **cache reads**: every turn re-reads the whole conversation so far. Cost ≈ turns × context length.
  The levers are fewer turns and shorter contexts, not shorter replies.
- The director spends most of its turns on mechanics (compile → still → fix → render → audit), not on ideas.
- Main chat costs most when it's long: the same reel step costs 10–20× more late in a long chat than in a fresh one.
- One-time engine work (37M so far, `(system)`) is paid once; every later reel reuses it.

## Step 0 — cuts that keep Opus taste (start with the next reel)
1. **One reel per chat.** A fresh chat reads `studio/STATE.md` (≈2k tokens) instead of carrying 500k of history. Run `/handoff` at the end.
2. **Split the director.** Opus writes the idea, script, shotlist and the reel's own shots (`shots/*.js`) and stops.
   The builder (Sonnet) runs the compile → stills → render → audit loop and fixes mechanical failures (gaps, sizes, anchors).
   Opus returns only for the critic's taste fixes. Target: director ≤ 50 turns.
3. **Digest, don't re-read.** A one-page `studio/BRIEF.md` (PLAYBOOK essentials, the latest novelty list, MOTION-KIT
   contract) replaces full reads of the three long files every reel.
4. **Critic gives a score.** It adds a 1–10 taste score per category (idea, motion, captions, B-roll, novelty) so a
   cheaper model's reel can be compared with an Opus reel by number, not by feel.
Target after step 0: ≤ 2.5M weighted per visual reel at the same critic score.

## Then — one area at a time (repeat the loop for each)
| phase | what happens | done when |
|---|---|---|
| A. Opus sets the bar | 2–3 reels with Opus doing the area; editor verdicts recorded as T-rules | editor says "this level" twice |
| B. Write the system | the why goes into the repo: PLAYBOOK rules, exemplars (`studio/exemplars/`), shot and device library, audit gates for what can be measured, critic rubric for what can't | a new chat can do the area from the files alone |
| C. Shadow run | the same story is made by Opus and by the cheaper setup; the critic (Opus) scores both blind; the editor picks blind | cheaper setup scores ≥ 90% of Opus and the editor can't reliably pick |
| D. Hand over | the cheaper model becomes the default for that area; Opus stays as critic and for one "signature" shot per reel | 3 reels in a row hold the score |
| E. Watch | TOKENS.md and critic scores per reel; a drop of 2 points sends that area back to C | — |

**Order and first candidates**
1. **Visuals (now).** Reels 3–5 (this one plus the next two) are phase A/B. First handover: builder → Sonnet (mechanics),
   then the shotlist from a Sonnet director with an Opus-written idea, then the full director. Opus keeps the signature shot.
2. **Script.** Story angle, hook, numbers and fact checks. Fact checks (two sources) can go to Sonnet early; the hook and
   angle stay with Opus longest.
3. **VO.** Mostly mechanical once the voice settings, break rules and pronunciation aliases are fixed. Haiku/Sonnet
   after 2 voiced reels. Paid ElevenLabs calls are always confirmed with the editor.
4. **SFX.** Cue sheet from the motion settle points, family rotation, mix targets. Rule-driven, so a cheap model once
   2–3 reels set the taste.

## After 2–3 more Opus reels (decision point)
- Compare per-reel weighted tokens before and after step 0, and the critic scores.
- Pick the visual roles to move first (builder → Sonnet is the safest), run one shadow reel, and record the result in `studio/TOKENS.md` and here.
