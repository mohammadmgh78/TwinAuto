## Problems found

None

## What I checked

- **Round-1 problem is fixed.** `description/round2.md` and `submission/round2/sim/simulator.py` (line 19, `OVERFLOW_THRESHOLD = 3`) now use the threshold of 3 waiting customers that the data show (see the round-1 report). The description and the code agree on the threshold and on the check order (arrivals first, then Server 1, then Server 2 with the count taken after Server 1's start).
- **Event logic, replayed exactly.** I replayed all 240 periods (days 1–15, periods 0–15) with the round-2 simulator, loaded from its submission folder without modification, from each period's recorded start state, with the recorded arrivals and service times. All 240 periods reproduce `data/events.csv` event by event: the same times (to 1e-4), customer ids, servers and event types, including every `balk`, `arrive`, `start` and `depart`. Outputs `y1`, `y2` and `n_balk` match `data/history.jsonl` in all 240 periods. This covers capacity 8, balking, the Server 1 and Server 2 start rules, the processing order at one instant, non-preemptive service, customers in service at period start, and y1 for customers who arrived in earlier periods.
- **Builder's event log.** `model_log/round2.csv` has the same event sequence as `data/events.csv` in all 240 periods.
- **Split periods (`t_start`/`t_stop`).** Running each period as 0–15 then 15–30, with the recorded state handed over and the service list advanced past the first half's starts, reproduces the whole-period events in all 240 periods. Balks and busy time add up across the two parts.
- **Stochastic run (fitted arrivals and service, 200 replications, each period started from its recorded state).**

  | | total balks | mean y2 | mean y1 |
  |---|---|---|---|
  | Real | 114 | 0.2315 | 2.916 |
  | Round 2 | 90.4 (SD 16.8) | 0.240 | 2.931 |

  Mean Server 2 busy fraction and mean time in system match the data closely. The simulated balk total is lower than the real 114, which is about 1.4 SD of the replication spread. I did not find a logic or input cause for this, and the event replay above shows the logic is exact given the arrivals. I am recording it here as a watch item for later rounds, not as a problem.
- **Input models (unchanged from round 1).** `submission/round2/sim/fit.py` is the same estimator as before, and `params.json` matches what it gives on `data/`: λ_p = count_p / (15 × 30) (for example 119/450 = 0.2644 for period 0), μ = 0.30548 and σ = 0.55227 from the 4,471 logged service values. The round-1 checks still hold: per-period arrival counts are consistent with Poisson (no period significant at 5%, lowest p = 0.051), within-period arrival times are consistent with uniform placement, the service lognormal fit gives KS p = 0.27, and Server 1 and Server 2 durations do not differ (KS p = 0.43).
- **Remaining service of customers in service at `t_start`.** The conditional-draw code is unchanged from round 1 and matches the description when read. The replay used recorded totals, so this path was not exercised against data.
- **Not checked.** The relative order of Server 1 and Server 2 starts at the same instant: the data contain no such case, so the data neither confirm nor refute the description's order.

VERDICT: NO PROBLEM FOUND
