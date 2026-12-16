# Review of round 2

## Problems found

None.

## What I checked

- **Change from round 1.** Round 2 changes only the Server 2 overflow threshold, from 5 to 3, in `description/round2.md`, `sim/simulator.py` (`OVERFLOW_THRESHOLD = 3`) and the summary line in the description. The rest of the code and `fit.py` are unchanged from round 1 (diffed). The description now says the front customer counts toward the 3, which matches the data.
- **Threshold against the real log.** The real log in round 1 showed Server 2 starts with exactly 3 waiting (counting the front customer) 739 times, never with fewer, and never idle with 3 or more waiting after an instant. Threshold 3 matches this.
- **Simulator against the real help desk.** I copied the round-2 `simulator.py` and `params.json` to `tmp/sim_r2/` (the submission folder was not touched) and replayed all 240 recorded periods with the recorded arrivals, service requirements and start-of-period states. The event sequences of all 240 periods match `events.csv` exactly, and `y1`, `y2` and `n_balk` match the history in every period (0 balk mismatches, 0 errors in `y1` or `y2`).
- **Split-window interface.** Running each period as 0–15 min then 15–30 min, using the returned state at 15, reproduces the whole-period event sequence and balk count in all 240 periods.
- **Builder's log.** `model_log/round2.csv` has 13523 events, the same as the real log: 4472 arrivals, 4471 starts (1071 at Server 2), 4466 departures and 114 balks. Replaying the round-2 code on the recorded inputs gives the same event sequence as the log in every period.
- **`fit.py` and `params.json`.** Running `fit()` from round 2 on `data/` reproduces `submission/round2/sim/params.json` exactly.
- **Input models (unchanged from round 1, rechecked against the data).** Per-period Poisson rates are sensible (0.26 to 1.14 per minute), and the day-to-day dispersion index of counts is between 0.4 and 1.5 in every period. Service requirements are lognormal with mu = 0.3055 and sigma = 0.5523; the KS test gives p = 0.27 pooled, and Server 1 and Server 2 durations do not differ (two-sample KS p = 0.47). Service does not vary by period (Kruskal-Wallis p = 0.54). Capacity 8 and balking, the Server 1 rule, and the order of processing at an instant all match the real log.
- **Not checkable from the data.** The remaining-service draw for a customer in service at `t_start` with unknown total (`_draw_conditional_total`) is not exercised, because every state in the history gives the total. I checked it by reading the code against item 3 of the description: it draws `U` uniform on `[F(e), 1)` and returns `F^-1(U)`. I have not verified it against data.

Scratch files are in `tmp/` (`sim_r2/`, `compare_sim.py`, `split_test.py`, `fit_copy/`). Nothing was changed in `documents/`, `description/`, `data/`, `submission/` or `model_log/`.

VERDICT: NO PROBLEM FOUND
