# Seven-day log-only trial of the zero-token clock

For Account 1 to install. Built and rehearsed against main `8405df53`, 25 December 2026. **Not installed, not started.**

## What it does

Each run reads main, asks the new check and the engine's own functions what should start, compares them, and saves one log row. Then it stops.

**It cannot act.** Its GitHub token is read-only, it uses no secret, and it has no step that queues, pushes, starts a workflow or calls a model. A test fails if someone adds one. The current clocks, switches and kicks stay as they are.

## Install

1. Get Archit's yes to start.
2. Unzip at the top of the repository. It adds `tools/wake-trial/` and `.github/workflows/wake-trial.yml`, and changes no existing file.
3. In the workflow, set `TRIAL_ENDS` to **eight days after the merge date**. As shipped the date is in the past, so a merge by mistake checks nothing.
4. Run `python3 -m pytest -q tools/wake-trial` (55 tests), then merge.
5. Start `wake-trial` once by hand. The run summary should show one verdict and no "DIFFERENCE" line.

Don't change `wake_gate.py` during the seven days. If it needs a fix, start the seven days again.

## Read the result

```
python3 tools/wake-trial/trial_collect.py rows          # any time, and by day 14
git fetch origin main
python3 tools/wake-trial/trial_report.py . rows --from "2026-12-29 00:00" --to "2027-01-05 00:00" --out report.md
```

Use a clone with history, not a shallow one. Times are IST; the dates are examples.

| Pass mark | Why |
|---|---|
| Seven full days, at least 20 checks a day | Enough evidence |
| No real start missed, at least 5 found | It finds genuine work |
| Never disagrees with the engine | It raises no false work |
| No unreadable file | It can always decide |
| Branches read in 95% of checks | It can see stopped chats |

A pass means the **decisions** are safe. It does not test an outside timer: GitHub's own timer starts these runs and skips many. The report lists the longest gap separately.

Two things need a person: any "Claude would have started" line, and whether the notices were useful.

## Remove

Delete `.github/workflows/wake-trial.yml` and `tools/wake-trial/`. Log rows delete themselves after 21 days. Nothing else depends on them.

## Cost

No model tokens. About 12 to 30 seconds a run by local timing plus start-up. Runs are free while the repository is public. If it turns private, each run costs one paid minute, probably 300 to 500 over the week (estimate), and the trial still works.

## Known limits

- The check doesn't copy two engine rules, "failed twice" and "spent twice the budget". Either can show as a "ready" difference. Read it before calling it a fault.
- A build under 10 minutes old, or behind a running one, is left alone on purpose and not counted as a difference.
- The report replays main only. A stopped chat on its own branch counts only if a live run saw it.
