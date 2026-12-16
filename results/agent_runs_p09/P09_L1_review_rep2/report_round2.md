# Review of round 2 model

Scope: real help desk data (15 days, 3,885 calls started) against the round-2 model (10 runs × 15 days, 38,755 calls started). Times are in minutes. "Period p" is minutes 30p to 30p+30. The documents in `documents/` are unchanged from round 1, so I judged round 2 against what the real data show, using the rules I derived in round 1.

## Problems found

None

## What I checked

- **Dispatch logic (replay of every event):** no violations of first-come, first-served order, of the lowest-numbered free agent rule, or of "a free phone agent never leaves a caller waiting". Every agent that finishes with callers waiting starts the next caller at the same timestamp (Agent 1: 9,859; Agent 2: 9,720; Agent 3: 3,131). **Correct.**
- **Agent 3 joins on 4 or more waiting:** 446 joins at queue length 4 after arrival over 10 runs, about 44.6 per 15 days per run. The real data have 44 in 15 days. **Correct.**
- **Agent 3 returns to the back office:** the model now keeps Agent 3 on the phones for about 10 minutes after a finish with nobody waiting. Within that window, an arrival that finds Agents 1 and 2 busy with nobody waiting goes to Agent 3 (1,450 cases over 10 runs, about 145 per 15 days per run; the real data have 133 in 15 days). After 10 minutes none do. The real data show all of these joins within 9.72 minutes, with none from 10.0 minutes on; the model's cutoff falls in the same place (joins through the 9.5–10.0 bin, none from 10.0). **Correct.** The window is an estimate from the data, so the exact cutoff is only known to within about 0.3 minutes.
- **Agent 3 share of calls:** 13.0% of model calls (5,027 of 38,755) against 13.2% in the real data (511 of 3,885). Agent 3 continuing a call while callers wait: about 313 per 15 days per run against 334 real. **Correct.**
- **Service times:** each agent now has its own lognormal. Agents 1 and 2: log-mean 0.993 and 0.986, log-sd 0.484 and 0.486, against real 0.992/0.989 and 0.486/0.487. Agent 3: log-mean 1.695, log-sd 0.485, against real 1.690 and 0.481 (mean 6.12 against 6.09). **Correct.**
- **Arrival rates:** calls per period match the real data (total 258.8 per run-day against 259.2 real; per-period means within about 1.2 calls, and variances of the same order). **Correct.**
- **Outputs (recomputed from the events; my recomputation matches `model_results/round2/outputs.csv` to within 1e-6):**
  - Overall: y1 1.68 (real 1.73), y2 0.109 (0.108), y3 0.288 (0.294), y4 1.13 (1.20).
  - Per period, the largest gaps are in periods 12 and 13 (y1 4.02 vs 3.14, and 3.54 vs 2.61), and in period 10 (1.81 vs 2.25). I tested each period against the model's per-run-day values. None is significant (Welch p between 0.16 and 0.998; the day-to-day spread of real y1 is about 3–4 minutes in these periods, so 15 real days cannot resolve differences of this size). **Consistent with the data.**

VERDICT: NO PROBLEM FOUND
