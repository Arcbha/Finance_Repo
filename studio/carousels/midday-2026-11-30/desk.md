## Final, second pass (deep dive, midday 2026-11-30, shape: versus)

Read: rendered slides 2, 3, 5, caption.txt, sameness.md (loop 4), audit.txt, notes.md. Slides 1, 4, 6, 7, 8 were judged in pass 1 and are unchanged. Not re-rendered.

Earlier fixes, checked on the rendered slides
1. Context gap closed. Slide 3 now reads "The US proposed a tax of 25%, or 17% with a deal. Most goods pay 10% extra now." (notes F6, two sources). "17% with a deal" no longer reads as pure relief.
2. Cold read repaired.
   - Slide 2: "With a deal, India's US tariff would be below Bangladesh's." Whose tax is now clear. The kicker "25 November proposal" gives the date and says it is a proposal. The numeral 1 is labelled "One point apart: 17% and 18%".
   - Slide 3: "New Delhi, 30 Nov: US and Indian negotiators meet" gives who, where and when.
   - Slide 5: kicker "Proposed US tariff, 25 Nov", heading "Deal: lowest US tariff.", and two boards (No deal | With a deal) with India highlighted. Forwarded alone, it says what it shows, whose tax it is and when. It stands as the screenshot slide.
3. Caption now says "from 30 November to 2 December". Figures match F1, F2 and F4. The caption keeps "proposal, not a deal" and "no source ties those moves to the talks". It is safe.

Still holds from pass 1: one subject in depth (the US tariff proposal and the Indian exporters it hits). The insight (a deal moves India from above Bangladesh to one point below) leads on slide 2 and is drawn on slide 5. Four named listed companies with the cause and the moves on slide 6. Slide 3 carries the Follow line in the accent, slide 7 is closing plus CTA, slide 8 is the solo follow slide, no recap slide, no outlet named, no stale calendar hook, no advice.

Small notes, not blockers
- Slide 2 body "Bangladesh 18% of the price" is slightly clumsy ("18% tax on the price" is the exact reading). Acceptable, because slide 4 and the caption give the rupee maths.
- Slide 3: the "Ship to: United States" label text touches the label's right edge. Cosmetic. Pass it to the poster-artist in the next post's checks, not this one.
- Slide 5 says "lowest" among the five economies shown. Indonesia, Thailand and Malaysia (18%) sit above 17%, so the claim is true for all rivals in notes F4.

Gate status
- sameness.md (loop 4) is a freshness PASS on the final pictures, as you said.
- audit.txt, however, still lists "Sameness review: review is older than the latest render" as its one ✗ (line 72, header "FAIL, 1 gate"). It looks stale, because the review was written after the last audit run. This is not a content problem, but the carousel is not ready until `python3 engine/carousel.py midday-2026-11-30` (or the audit step alone) is re-run and shows no ✗. No re-render needed. If the gate still fails after the re-run, the review file must be re-stamped by the freshness agent.

Cold read: PASS

Verdict: PASS (content). Release is conditional on audit.txt showing no ✗ after the audit is re-run.
