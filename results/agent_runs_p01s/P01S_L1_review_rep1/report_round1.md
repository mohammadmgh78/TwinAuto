# Validation report, round 1

Scope: `description/round1.md`, `submission/round1/sim/` (`simulator.py`, `fit.py`, `params.json`), `model_log/round1.csv`, checked against `data/` (days 1–15). Scratch scripts are in `tmp/`.

## Problems found

### 1. Server 2 overflow threshold is 3 waiting customers, not 5

- **What the simulator does.** `simulator.py` starts a customer on Server 2 only if `len(queue) >= OVERFLOW_THRESHOLD` with `OVERFLOW_THRESHOLD = 5`. The description (*Server rules*) says "at least 5 customers are waiting", which is what the builder implemented.
- **What the real system does.** Server 2 starts when at least **3** customers are waiting at the check, counting the arriving customer at a join. Only customers still in the queue count; those in service do not.
- **Evidence.**
  - Replaying `data/events.csv` (1,071 Server 2 starts in total), the number waiting just before the start is 3 in 739 cases, 4 in 153, 5 in 98 and 6 in 81. No Server 2 start happens with 0–2 waiting.
  - Every check with Server 2 idle and at least 3 waiting produced a start at the same instant: 554 of 554 Server 2 completions and 517 of 517 joins. No instant in the real log has Server 2 idle with 3 or more waiting after all events at that instant. When Server 2 is idle, the queue is always 0, 1 or 2 (5,354 instants: 2,574 with 0 waiting, 1,665 with 1, 1,115 with 2).
  - Example: day 1, period 3, t = 3.419 min. The arrival (queue 2 → 3 waiting, Server 1 busy, Server 2 idle) starts on Server 2 at once. The model log has the first Server 2 start in that period at 4.527 min, and the real log has it at 3.419 min.
  - Replaying all 240 recorded periods from their recorded states and inputs, with the same code except `OVERFLOW_THRESHOLD = 3` (a scratch copy in `tmp/simtest/`):
    - the event log matches the real one exactly in **240 of 240** periods;
    - the maximum error in y1 is 2e-15, in y2 is 0, and `n_balk` matches in every period.
  - With the builder's threshold of 5, only **76 of 240** periods reproduce. The mismatch is in the decision to start Server 2, so the builder's `model_log/round1.csv` has 691 Server 2 starts against 1,071 in the real log. The model's y1 is off by up to 3.7 min in one period and y2 by up to 0.30 in another. 164 of 240 periods differ from the real log in the model log.
- **Rule the description should state.** Server 2 starts the head of the queue when it is idle and **at least 3 customers are waiting**, where the count at a join includes the arriving customer and the count at a Server 2 completion is the queue at that moment (before the start). The overflow threshold is a parameter of the model.
- **Note for the collector.** This contradicts `documents/user_prompt.md` ("at least 5"). Under the decision maker's note, the data take precedence, so the change should be recorded in `conversation.md` as a decision taken under that note, with this evidence.

## What I checked

- **Capacity 8.** No arrival joined when 8 were in the system (maximum count seen at a join is 7). All 114 balks happened with exactly 8 in the system. The simulator's `in_system >= CAPACITY` check is correct.
- **Server 1 rule.** At no instant in the real log is Server 1 idle with a non-empty queue. The simulator's `servers[0] is None and queue` start is correct.
- **Server 2 check moments.** The real log is consistent with checks at Server 2 completion and at a join while Server 2 is idle, as the description says. The rule-3 check at `t_start` (Server 2 idle at period start) cannot be tested: no period starts with Server 2 idle and 3 or more waiting, so the data neither confirm nor refute it. It is harmless and is kept in the code.
- **Processing order at an instant.** Departures (Server 1 then Server 2), then starts, then arrivals (each followed by starts). The replay of all 240 periods with threshold 3 reproduces this order exactly, including ties.
- **Event definitions and outputs.** Start/depart/arrive/balk recording, customer ids (negative ids for the initial state, arrivals numbered in order), `y1` (mean time in system of customers departing in the window), `y2` (Server 2 busy fraction, clipped to the window) and `n_balk`: all match the real data under threshold 3 (see Problem 1).
- **Initial state.** The `elapsed`/`total` handling for customers in service at `t_start` matches the recorded histories (`total` is given in every recorded state, so the conditional-lognormal draw is not exercised by the data).
- **Arrival input model.** `fit.py` computes λ_p = (arrivals in period p, including balkers) / (30 × 15 days). Recomputing from `history.jsonl` gives the same 16 rates as `params.json`, and the counts match the history (4,586 arrival events = arrivals in history). Within each period the arrival times are consistent with uniform given the count (KS p-values 0.08–0.99), the first and second halves of each period carry similar counts (2,352 vs 2,234), and per-period inter-arrival CVs are close to 1 (0.77–1.01 for the periods I checked). Day-to-day count variances are roughly Poisson; two periods deviate somewhat (period 3 slightly over-dispersed, period 6 under-dispersed), which is not strong enough to reject the one-rate-per-period Poisson model with 15 days.
- **Service input model.** `fit.py` uses all 4,471 service values in `history.jsonl`, takes the mean and population SD (ddof = 0) of ln S, and gives μ = 0.30548 and σ = 0.55227, which match `params.json`. The ln values have skew −0.09, excess kurtosis −0.10 and a KS normal test p = 0.27, consistent with lognormal. Server 1 and Server 2 services have the same distribution (two-sample KS p = 0.47), and the mean ln service varies little by period (0.27–0.38), so a single lognormal for all periods and both servers is supported.
- **Simulator code paths.** The inverse-CDF draw for a customer in service with `total` not given is correct for the lognormal given S > e. Recorded state and `elapsed` at `t_stop` are computed correctly. The simulator reads only `params.json` at import and uses the `rng` argument for all draws.

VERDICT: PROBLEMS FOUND
