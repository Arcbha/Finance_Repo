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
