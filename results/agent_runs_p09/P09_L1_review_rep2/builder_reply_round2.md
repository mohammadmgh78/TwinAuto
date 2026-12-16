The description changed, so I rebuilt the model. I re-read `CLAUDE.md` from disk and compared it rule by rule with the previous build.

## What changed

1. **Agent 3 has three states, not two.** Previously a `None` Agent 3 meant back office. Now `sim/simulator.py` keeps an explicit mode (`back`, `avail`, `serving`) with an `a3_until` expiry. Rule 2(b): when Agent 3 completes with nobody waiting, it becomes available at `R`, and goes to the back office at `R + 10` unless a caller takes it first.
2. **Rule 1(a) includes an available Agent 3,** checked after Agents 1 and 2. Rule 1(b) pulls Agent 3 only when it is in the back office.
3. **Rule 5 ordering** is now completions, then the 10-minute expiry, then arrivals. The expiry is not recorded as an event, because the event format only has `arrive`, `start` and `depart`.
4. **Rule 3 (window start):** Agent 3 is serving if it holds a call. Otherwise it is available until `R + 10` when `today.agents[2].last_completion = R` and `t_start < R + 10`. Otherwise it is in the back office. A missing `today` counts as back office.
5. **Service is two lognormal groups.** Group A covers Agents 1 and 2, group B covers Agent 3. `fit.py` estimates each group separately, and the simulator uses the group of the agent for new draws and for the remaining-time draw.

Unchanged rules: the queue discipline, the pull at queue length 4, non-preemptive service, the output definitions, the Poisson arrivals and the interface.

## Parameters (`sim/params.json`)

| Group | Agents | μ | σ | n |
|---|---|---|---|---|
| A | 1, 2 | 0.9914 | 0.4861 | 3374 |
| B | 3 | 1.6899 | 0.4796 | 511 |

Fit checks against the recorded service times: KS p = 0.87 for group A and 0.77 for group B. The Poisson arrival fit is unchanged. Dispersion of daily counts is near 1 in most periods; periods 7, 9 and 10 are a bit high (about 1.5 to 1.6), which is plausible with 15 days.

## Debugging checks (not validation)

- **Agent 3 scenario** (`tmp/test_agent3.py`): Agent 3 pulled at 1.5, four back-to-back calls, available from 9.5, taken by the caller at 12.0 while available, expired at 24, so the caller at 25.0 queues. The Agent 3 share is 5/7 as I worked out by hand. Window-start availability was checked both ways (taken at 21.0 when `R = 15`, queued at 21.0 when `R = 5`).
- **Split consistency** (`tmp/dbg_split.py`): a full run and a run split at 15 give identical events and end state, when the second part is given `today`.
- **Remaining-time draw** matches the analytic conditional CDF to within sampling error.

## Caveats

- The returned `state` has no Agent 3 availability field, because the format is fixed. Any continuation must supply `today.agents[2].last_completion`, or Agent 3 is treated as in the back office at the window start.
- The `tmp/` scripts also call the simulator directly, so they exercise the same code the collector will test.

READY FOR REVIEW: rebuilt `sim/fit.py`, `sim/simulator.py` and `sim/params.json` for the revised Agent 3 states, expiry and two service groups.

Files read since my previous message: `CLAUDE.md` (from disk); `data/history.jsonl` (read by `sim/fit.py` and `tmp/check_fits.py`); `tmp/dbg_split.py` (edited via a script, so read first); `tmp/test_agent3.py` (edited, then a `sed` removed a no-op line).