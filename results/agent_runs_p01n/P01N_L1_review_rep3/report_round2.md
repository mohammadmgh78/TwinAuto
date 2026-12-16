# Round 2 validation report

## Problems found

None

## What I checked

- **What changed from round 1.** `description/round2.md` differs from round 1 only in the Server 2 threshold, now 3 waiting customers (in the Server 2 rule and in the initial-state dispatch rule). `submission/round2/sim/simulator.py` differs from round 1 only in `OVERFLOW_QUEUE_MIN = 3`. `fit.py` and `params.json` are unchanged.
- **Replay of recorded periods.** Running `submission/round2/sim/simulator.py` with the recorded state, arrivals and service of each of the 240 periods reproduces the real event log, `y1`, `y2` and `n_balk` in all 240 periods (tolerance 1e-6 on outputs, 2e-6 on event times).
- **Mid-period restart.** I rebuilt the state at t = 15 min and at t = 7.5 min from the real log for every period and simulated `[t_start, 30)` with recorded arrivals and remaining service. Events, `y1` and `y2` match the real log in all 240 periods at both restart points.
- **Builder's own log.** `model_log/round2.csv` has 13,523 event rows, the same count as `data/events.csv`, and matches the real log period by period (times to 5 decimal places, same events, customers and servers).
- **Threshold evidence still holds.** The real log has Server 2 starts only with 3 or more waiting, and no instant with Server 2 idle and 3 or more waiting (these were the basis of the round 1 problem and are unchanged).
- **Input models.** Unchanged from round 1, where I checked them: arrival rates equal the per-period arrival counts (arrivals including balks) over 30 × 15 minutes; `service_mu` = 0.305482 and `service_sigma` = 0.552269 are the MLE of ln S over the 4471 service requirements, which match the start-to-depart intervals in the log; `fit()` reproduces `params.json` on `data/`.
- **Remaining-service draw.** Not exercised by the fixed-input tests (the recorded state supplies `total`). I checked the conditional-tail formula by reading the code; it is correct.
- **Other checks.** Round 1 checks on the rest of the logic (capacity and balking, event ordering, FCFS, non-preemptive service, output definitions, initial state) still hold, since the replay now matches on all periods.

Scratch scripts are in `tmp/`. The submission and data folders were not modified.

VERDICT: NO PROBLEM FOUND
