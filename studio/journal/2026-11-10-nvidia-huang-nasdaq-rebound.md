# nvidia-huang-nasdaq-rebound · 2026-11-10 · published: no · rating: "Incorporate all these learnings so that next video it's better. Now we will work on the opening visual hook and the second frames that will come after it. This will make it Netflix type. Don't render the whole videos."
## Techniques chosen (and why)
- Brief: ANGLE contrast (one stock down, its market up); last line loops to line 1 (T20). First 10 s only (section previews, no voice: estimated timings).
- v1 first 10 s: WallPoster tile + price-chart panel, every shot flagged `props.kinetic` (T28/T34); red Nvidia tile falling through green Nasdaq tiles (T40 BOLD); company named at 0.5 s (T41, hook.json company_on_screen_s 0.5), texts declared with purposes (T42).
- v2: split-flap kinetic opening (rejected). v3: SplatHook built from ig-DfEBI1SFOQS motion/spec.md (T30): comet, letter-built NVIDIA, squash, MONDAY, -8.8% splat, 3.8x slam + flash, green burst.
## Audit
Hook audit PASS (company 0.5 s, window 3.49 s, 8 declared texts with purposes). Full style audit not run (section previews, no whole-reel render). Kinetic coverage was passing on flags only; fixed after verdict 1 to measure >= 0.8 asset swaps/s on screen (error-log E-026). audit_pass: false (no full audit).
## Critic loops
Not recorded in critic files for this reel; counted 3 editor-driven passes (v1 infographic, v2 split-flap, v3 SplatHook). Fixes: audit measures real asset swaps; hook rebuilt from reference spec.
## Editor's notes
1. (first 10 s, WallPoster + price chart) "This is again B-roll animations. We had decided to have A-roll kinetic visuals — where is that?"
2. "Go ahead with the kinetic. Make a fresh one — the kinetic one I had shared earlier [x-sol-launch-1m] is only a reference for inspiration and not copy-paste. Make aesthetic cool kinetic motion for this story and then pull the tiles graphics in."
3. (split-flap opening) "No, it's not good creative. I have given a reference reel [ig-DfEBI1SFOQS]. Make it something like that — I want that level of visual hook in the beginning. What we are making is something that should come after that."
4. "I want the visual hook in this league, because traditional finance channels don't make graphics like this, but I want to make it like that. This is for inspiration and not for copy-pasting in every reel from now on. How do we make 5–10–50 similar designs at this league — not copy-paste of this?"
5. (SplatHook) "Incorporate all these learnings so that next video it's better. Now we will work on the opening visual hook and the second frames that will come after it. This will make it Netflix type. Don't render the whole videos."
## Evidence
- T28 −1: kinetic beat shipped as flagged tiles/chart panel; editor "again B-roll animations".
- T34 −1: coverage passed on `props.kinetic` flags alone; real on-screen swaps were not kinetic (audit now measures it, E-026).
- T40 −1 (for the hook): poster/tile/split-flap openings not "this league"; T43 replaces it for the first 3.5 s.
- T26 note: "not good creative" again on frame-0 idea; T43 raises the bar.
- T30 +1: SplatHook built from spec.md numbers, direction accepted.
- T41 +1: NVIDIA on screen at 0.5 s in both v1 and v3 hooks; not criticised.
- T43, T44, T45, T46 new (editor asks, verdicts 2-5).
