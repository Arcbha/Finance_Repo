
## Final
Verdict: 3 fixes (loop 1).
- Facts: figures on screen match notes.md (7.21%, 7.22%, ₹34,000 cr, 6.00%, 6.09%/6.30% polled, 4.00–4.25%, ₹15.99 lakh cr); dropped/one-source figures kept off. CPI 14 Dec is still ahead (today 13 Dec): no stale hook. Source never named. No advice. Voice check PASS.
- Story: slide 3 follow in accent, slide 7 closing with no CTA, slide 8 solo follow, no recap slide. Cover's "who blinks next?" is never answered: slide 7 only says the squeeze stays.
- Fix 1 (slide 6, practical/§11): "state borrowing" reads as state governments; it is the Centre's FY27 borrowing. Say "the central government's ₹15.99 lakh crore borrowing". No listed company is named and carousel.json has no practical.fallback.why: add it (the news is a government-bond auction, no company event; fallback = 10-year yield 7.21%, already on slide 2) or name 2-4 lenders with two-source moves.
- Fix 2 (cold read, slides 2 and 5): slide 2 says "the new bond" and "yield" before either is explained: write "India's new 10-year government bond" and "yield (the interest buyers demand)". Slide 5: label the Fed line "US Fed interest rate 4.00-4.25%", drop "bps", and add one plain line on the mechanism: higher rates elsewhere make lenders ask more from India's bond (also cuts the 10-line text load, whitespace taste signal).
- Fix 3 (engine): gate "Sameness review" is red (no sameness.md); run the freshness agent review and sameness.py record. Optionally make slide 7 answer the cover: "Next to blink: the November CPI, 14 December".
- Ceiling: the cover's dealer glaring over a blade with the rupee sign is strong, but beats the recent covers on character only, not idea. Slides 2-7 stay in the painted manga look (same artist: PASS); slide 6 and 7 crops are weaker than the cover.
- Craft: screenshot slide = slide 5 (stands alone once labelled).
Cold read: slides 2, 5, 6 lost it (see fixes).

## Final (loop 2)
Verdict: 2 fixes. Voice check PASS.
- Applied and holding: slide 2 explains yield; slide 5 labels the Fed line and explains repo; slide 6 says the Centre's FY27 borrowing; slide 7 answers the cover with the November CPI, due 14 Dec (still ahead on 13 Dec). Slide 6 has no named company: accepted as a rates/markets post, the 7.21% yield is the measure.
- Fix 1 (engine): gate "Sameness review" is red (review older than the latest render). Re-run the freshness review and `sameness.py record`.
- Fix 2 (slide 2 cold read): the heading says "The new bond", so the reader can't tell which bond. Write "India's new 10-year bond stopped at 7.21%". Also change the internal "state borrowing" wording in the slide 6 cite and artFact to "the Centre's".
- Taste: slide 5 text load is 70% of the height. Trim it if the slide stays crowded; not a blocker.
- Ceiling: the cover beats the recent covers on character (a dealer glaring over a blade with the rupee sign), not on idea. Same artist: PASS, slides 2-7 stay in the painted manga look. Screenshot slide: 5.
Cold read: slide 2 lost it (see Fix 2); slides 3-8 PASS.

## Final (loop 3)
PASS — slide 2 heading now names the bond; slide 6 wording fixed; engine audit 0 failing; sameness PASS.
