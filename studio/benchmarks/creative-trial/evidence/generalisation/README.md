# Do the word rules hold on stories they were not made for?

All pairs were written by hand from real saved articles outside the 50 tuning posts: one line that is true, one damaged. `frozen.txt` holds the fingerprints of both files, taken before the
rules (first set) and before any correction to them (second set). No writer made these lines, so this measures the checks, never a live writer.

| | damaged lines held | true lines held by mistake or for another fault |
|---|---|---|
| first set, before the new rules (`run-0-before.txt`) | 2 of 19 | 2 of 19 |
| first set, first version of the rules (`run-1-first.txt`) | 16 of 19 | 4 of 19 |
| first set, now (`run-after.txt`) | 19 of 19 | 1 of 19 |
| second set, first sight (`run-3-second-set-first.txt`) | 9 of 13 | 2 of 13 |
| second set, now (`run2-after.txt`) | 12 of 13 | 1 of 13 |

The honest figure for a new story is the first sight of the second set. The two true lines still held give a figure without its year, which the rules hold on purpose. Still missed: a forecast
told as fact in `menutmp-jio`. `trace.txt` takes the bank fraud story through a new order, refused answers and the fallback. `endings-saved-posts.txt`: saved single-story posts whose last story slide says nothing of what comes next.

## Revision 15: one amount told as two things

| | damaged lines held | true lines held |
|---|---|---|
| third set (`cases3.py`), before the new rule (`run3-0-before.txt`) | 2 of 9 | 0 of 9 |
| third set, first version of the rule (`run3-1-first.txt`) | 8 of 9 | 0 of 9 |
| third set, now (`run3-after-15.txt`) | 9 of 9 | 0 of 9 |
| first set, now (`run-after-15.txt`) | 19 of 19 | 1 of 19 |
| second set, now (`run2-after-15.txt`) | 13 of 13 | 1 of 13 |

`cases3.py` also holds the two lines that were held for a missing year, with the year: both pass, their damaged twins are held. The first version of the rule also held true lines on nine saved posts; it was
corrected on those, so the saved posts no longer count as unseen. `scale-15.txt`: every saved article's own sentences, and its planned acts put into the past by code. `trace-repeated-amount.txt`: the Jio line
through retry and fallback. `ratio-years.txt`: fourteen cases of whose year it is.

## Revision 16: the money it was done with, the exact period, the right group

| | damaged lines held | true lines held |
|---|---|---|
| fourth set (`cases4.py`, frozen first), before the rules (`run4-0-before.txt`) | 2 of 8 | 0 of 8 |
| fourth set, first version of the rules (`run4-1-first.txt`) | 8 of 8 | 0 of 8 |
| fourth set, now (`run4-after-16.txt`) | 8 of 8 | 0 of 8 |

First, second and third set: unchanged (`run*-after-16.txt`). `funding.txt`: the repayment and the money behind it, in both orders of the article. `groups.txt`: state-run and private insurers against premium, in
both orders. `trace-funding-and-groups.txt`: both through retry and fallback, with Urban Company as the unrelated story. The first version held one true line on a saved post ("this calendar year" beside another
year); it was corrected on that, so the saved posts are not unseen.

## Revision 17: a source of money said of that act, a quarter beside a relative year

`pairs17.py`, 45 pairs, frozen before the rules: 2 of 20 unsupported lines held before (`pairs17-0-before.txt`), 19 with the first version (`pairs17-1-first.txt`), 20 now (`pairs17-now.txt`); no supported line
wrongly held at any time. `trace-17.txt`: both through retry and fallback, with Tata Power as the unrelated story. The Alpha Mills articles and the Tata Power, IndiGo and Beta Yarn ones are made up for the test.
The first version held one true line on a saved post ("the previous year's"); it was corrected.

## Revision 18: the finished slide, headline and second line included

`slides18.py`, 28 whole slides, frozen before the rules: 0 of 15 unsupported ones held before and 1 of 13 supported ones wrongly held (`slides18-0-before.txt`); 12 of 15 and none with the first version
(`slides18-1-first.txt`); 15 of 15 and none now (`slides18-now.txt`). The first version also raised about fifteen alarms on true lines of saved posts ("Owners get more shares"); it was corrected on those, so the
54 saved posts are not unseen. `trace-18.txt`: ten scripted runs with the full final slide, its locked fields, fact and source. `draw18.sh` draws five of them on the trial's saved pictures:
`../cycle-2/final-slides-18.jpg`. `../cycle-2/combined-18.jpg`: the accident-claims post drawn again under these rules, its words unchanged.

## Revision 19: who confirmed a payment against who got it

Correction: `slides18.py` had one wrong label. "Its bankers have confirmed the payment" does not say that the banks got the money; the slide is unsupported. With the label put right alone, revision 18 held 15 of 16
unsupported slides and wrongly held none of 12. The old outputs keep the old label; `slides18-now.txt` has the new one: 16 of 16 and none.
`slides19.py`, 30 whole slides, frozen before the rule: 2 of 17 unsupported ones held before (`slides19-0-before.txt`), 17 with the first version (`slides19-1-first.txt`) and now (`slides19-now.txt`); none of 13
supported ones wrongly held at any time. The first version held three true lines on saved posts and one of the fourth set in between; both were corrected. `trace-19.txt`: seven scripted runs; `draw19.sh` and
`../cycle-2/final-slides-19.jpg`: five of them drawn.

## Revision 20: what was handed over, bound to who got it

`slides20.py`, 28 whole slides with the sum in every line, frozen before the rule: 9 of 16 unsupported ones held before and 6 of 12 supported ones wrongly held (`slides20-0-before.txt`); 16 of 16 and 2 of 12 with
the first version (`slides20-1-first.txt`); 16 of 16 and none now (`slides20-now.txt`). `pairs20.txt`: twenty harder lines, written after the rule and therefore not unseen; three were wrong at first and were
corrected. `trace-20.txt`: the validator alone on twelve lines about Urban Company, then five scripted runs through retry and fallback, ₹2,500 crore in every line. `draw20.sh` and `../cycle-2/final-slides-20.jpg`:
the four accepted ones drawn.
