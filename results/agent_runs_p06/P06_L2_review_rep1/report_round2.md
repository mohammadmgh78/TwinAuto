# Validation report, round 2

Scope: `description/round2.md`, `submission/round2/sim/` (`simulator.py`, `fit.py`, `params.json`), `model_log/round2.csv`, checked against `data/` (days 1–15). Scratch scripts are in `tmp/r2/`.

## Problems found

None

## What I checked

- **Replay against the recorded data (the main test).** I ran the round-2 `simulate_period` on all 240 recorded periods with the recorded state, recorded arrivals, and recorded service requirements. Every event (time, event type, customer id, type, agent) matches `data/events.csv` in all 240 periods (0 mismatching rows, times within 2×10⁻⁵ min from the 6-decimal rounding), and every `y1`/`y2` matches `history.jsonl` exactly. The round-1 code mismatched in 65 periods, so the change to the Standard-wait threshold is confirmed to fix the logic.
- **Threshold rule (description rule 3a).** The implementation uses `5 − 0.5 × nS`, with nS counting all Standard customers in the queue, including S*. This is the rule that reproduces the recorded choices in the replay above. Rules 3b and 3c (Premium first, then Standard) and rule 5 (departures before arrivals, agents in number order, Premium before Standard on ties) are implemented as described and are consistent with the replay.
- **Arrival and queue logic.** Lowest-numbered idle agent is used for arrivals; queue kept in arrival order; customer ids follow the interface (queue −1, −2, …; agents −100, −101, −102; arrivals 0, 1, … with Premium first on ties). Confirmed by the replay.
- **Window handling.** For each of the 240 periods I split the run at 7.5, 15 and 22 minutes, restarting from the simulator's own state at the cut with the remaining recorded service requirements. The concatenated events match the single-window run in all 720 cases.
- **Service distribution (input model 3).** The lognormal parameters are `mu_ln` = 0.98872 and `sigma_ln` = 0.46956, which are the mean and the divisor-n standard deviation of the logs of the 4,574 recorded requirements. A Kolmogorov–Smirnov test of the recorded requirements against this lognormal gives p = 0.97 (round 1's exponential was rejected). The fitted values match the earlier lognormal fit I did in round 1.
- **Remaining service of customers in progress (input model 4).** The 436 customers in service at period starts in the history have an elapsed time e and a full requirement X. Under the description's conditional draw, U = (Φ((ln X − μ)/σ) − F(e)) / (1 − F(e)), with F(e) = Φ((ln e − μ)/σ), should be uniform on (0, 1). It is: KS p = 0.32, median 0.51. The formula is therefore consistent with the data, and the round-2 code implements it exactly (`simulator.py`, the `ndtr`/`ndtri` block).
- **Arrival model.** Unchanged from round 1 and still consistent with the data (daily arrival counts within each period have a variance-to-mean ratio between 0.44 and 1.58; Poisson rates per period as fitted). The `lambda_P` and `lambda_S` values in `params.json` equal the counts divided by 15 × 30.
- **Round-2 log (`model_log/round2.csv`).** I reran the submitted round-2 simulator on the recorded inputs for all 240 periods; its events match the round-2 log in every period (up to rounding), so the log reflects this code.
- **Free-running aggregate check.** From each recorded state, with simulated arrivals and service, the round-2 simulator (150 replicates per period) gives sums over periods of 290 (simulated) against 303 (recorded) for Premium and 252 against 258 for Standard; the mean signed error per period is −0.05 for `y1` and −0.03 for `y2`. Each recorded period is a single realisation, so this is only a sanity check, not a test.
- **Residual uncertainty, not a reported problem.** The threshold formula is confirmed by the data only for nS ≤ 5. For nS ≥ 6 the formula gives a threshold of 2 minutes or less, while the recorded choices in that range all have S* waiting at least 3.0 minutes. The data are consistent with the formula there but do not confirm it, and the replay shows no mismatch, so I do not count this as a problem.

VERDICT: NO PROBLEM FOUND
