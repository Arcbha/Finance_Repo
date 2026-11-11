# Taste-system review · 10 November 2026

The repository already captures unusually specific taste decisions: accepted and rejected hook families, reference motion timings, design languages, palette provenance, and an opening-to-second-frame library. Its main weakness is that it treats collecting those records as proof of creative learning, while several older instructions still steer every reel toward the same visual grammar. More references alone will not fix that.

This is a review of the recovered Claude state at `b4ba130`. It does not claim that a numerical audit proves aesthetic quality. The current Anthropic build and its visual critique are separate work.

## 1. Make the learning audit honest about what it proves

Evidence: `engine/learning_check.py:31` accepts the text `C.accent` or `color.json` anywhere in source as evidence that both accent and ground reach the shots. Line 40 accepts an indexed reference without checking its `studied` state or card file. Lines 44–48 count punctuation-separated phrases and a reference ID as “Script lessons applied”; they do not inspect the script. Lines 50–53 match easing constants in source, including unused constants, without observing a rendered transition. The accepted AMD notes explicitly record that learning citations were added retrospectively (`studio/reels/amd-google-epyc-rally-c/notes.md`, final section).

Impact: a PASS currently establishes documentary traceability, not that the story or picture benefited. An agent can produce excellent citations and ordinary work.

Small fix: label mechanical checks as provenance checks; require a compact per-reel evidence table: source lesson → creative decision → script line/shot → timestamp → observed result. Verify the IDs/files and timeline bounds mechanically. Have the critic inspect two selected reference moments against those actual output moments and say what was transformed, what improved, and what did not transfer. For storytelling, require exact quoted narration lines demonstrating the turn, stake and payoff rather than merely naming the laws. Never upgrade an automatic PASS to “taste passed.”

## 2. Remove instructions that contradict the newer design-language choice

Evidence: `.claude/agents/critic.md:18` correctly asks for language-specific judgement, but lines 29–30 still require golden's surfaces, type and palette, “no heavy weights,” and “one deliberate move.” `.claude/agents/director.md:24` still says the hook is kinetic typography. `studio/HOOKS.md:80` still makes giant type the image of every hook. These conflict with `studio/PLAYBOOK.md:70`, which allows object, photo, UI and data-field heroes, and with the accepted collage-zine language. The critic's mandatory spine/host/diagram recipe also turns one reference's teaching into a universal composition.

Impact: the system asks for visual diversity, then tells the builder and critic to converge back on one template. This can waste expensive fix rounds and suppress the kind of coherent, distinctive opening the user wants.

Small fix: make one canonical scope rule: current editor direction → declared design language → common craft checks. Keep readability, intentional hierarchy, meaningful motion and continuity universal. Describe the spine/host recipe and golden palette as available implementations. Apply full-reel structure checks only to full reels; the current ten-second section should be judged on hook, handoff, comprehension and appetite for the next beat.

## 3. Separate “received,” “read,” “routed,” and “demonstrated” reference states

Evidence: `engine/reference_audit.py:53–59` checks whether existing files are LFS pointers but does not reject an empty media list; the advertised `metrics.json` requirement is not checked. Lines 67–72 treat a `✓` Markdown row as a followed link without validating its URL, expected link inventory or learning destination. The final PASS expression ignores `waiting` queue items. The ten-link card has useful detailed judgement, but some destinations belong to `/home/user/rm-inbox`, outside this checkout (`references/cards/ig-DfKaOBqjUr4/card.md:46–47`), and no local persisted content hash/revision establishes what was read.

Impact: “all learned” can conceal missing source material, an unprocessed queue, or lessons stored somewhere a future Codex session cannot access.

Small fix: use a structured link inventory with source URL, resolved URL, read date, commit/hash where available, access status, lesson summary and existing destination path. Report pending, blocked, reviewed/no-transfer and transferred separately. A rejected or irrelevant recommendation can still be successfully reviewed; do not force every external skill into the engine. Keep access failures visible without representing missing evidence as success.

## 4. Use novelty metrics to detect repeats without making novelty the whole objective

Evidence: `engine/hook_check.py:104–123` bans move-family reuse against every registered hook in the same slot, including rejected work. `engine/hook_novelty.py:22–24` compares against every historical/reference fingerprint. The repository's E-028 and E-031 records already document why both false positives and real sibling designs require visual judgement. Newer instructions mention cooldowns, while the family gate is effectively permanent.

Impact: as the archive grows, broad families such as shatter, masks or page transitions can become unavailable forever. Agents may optimize palette and layout to fall beneath a similarity number, even when the narrative became weaker. A different fingerprint is not proof of better taste.

Small fix: retain exact rejected motifs and recent repeats as strong checks; record which specific story/material/composition combination the editor rejected. Recommend a future policy refinement to distinguish reusable grammar from signature combinations and explicitly scoped cooldowns. Do not silently loosen the existing editor-set gates. Add a critic comparison: “same idea?”, “same composition?”, “same motion rhythm?”, “does the new choice serve this story?” with timestamps.

## 5. Give Claude and Codex the same resumable creative brief

Evidence: `CLAUDE.md:14` alone says to read `studio/STATE.md` first and finish with `/handoff`; `AGENTS.md:121` introduces the Studio only after the Remotion workflow. `studio/STATE.md:32–51` omits the latest AMD acceptance, the Anthropic script/palette, and the newer E-026–E-035 fixes. The unfinished work existed on a Claude branch while `main` remained behind. `.claude/commands/reel.md:43–46` asks for a section render, then a critique contract expecting full style artifacts, and says “all three” after naming four judges.

Impact: a new session can resume the wrong production line, redo completed study work, or mistake missing section artifacts for an artistic failure. This is a direct cause of lost momentum when tokens run out.

Small fix: add a common start link to AGENTS and keep STATE current with branch/commit, active slug, section end, completed artifact paths, exact next command and blockers. Add an explicit section critique contract. Preserve the user-approved visual evidence in an accepted-opening collection even before voice/publishing; the current learner promotes exemplars only after publication (`.claude/agents/learner.md:37`), so the strongest accepted visual experiments are underrepresented in that path.

## Next production cycle

For each first-ten-second build, select only two references with distinct jobs: one for the hook's material/composition and one for the handoff or argument. Write the intended lesson and transformation before building. Render a small set of key moments, then the complete opening. Critique the output in motion on a phone-sized view: first-second recognition, one memorable visual idea, causal handoff, legible figure, and a reason to keep watching at ten seconds. Capture the editor's exact acceptance/rejection with the frame/time and its scope; retain metrics as supporting evidence. This supplies the system with taste evidence that can actually improve the next reel.

## Applied in this session
Reference-audit completeness checks and regression tests; studied-card validation; explicit provenance limits; T43-aligned hook/critic language; a rendered evidence requirement and section scope for critiques; shared Claude/Codex handoff. Permanent novelty bans and the universal spine recipe remain unchanged pending a broader design decision.
