# Validation report, round 2

## Problems found

None.

Two things I looked at and did not count as problems, because the evidence does not show them:

- **Balk count, residual shortfall (watch item, not established).** In free runs from the recorded states, the simulated total balks over the 15 days are below the real total: 94.6 on average over 400 replications (sd 11.4), against 114 real. The probability of 114 or more under the round-2 model is about 0.03. The same shortfall shows with real arrivals and random service (93.4 against 114), and with real service and random arrivals (88.0 against 114). The gap is concentrated in periods 4, 5 and 11, where the real balks are 37, 21 and 39 against simulated 24, 14 and 31. This is one 15-day history, and the per-period tests are not independent of the total, so I cannot separate it from chance. I checked the likely causes: the lognormal tail is slightly heavier than the data (P(service > 4) = 0.025 fitted, 0.021 real), which would produce more balks, not fewer, so it is not the cause; mean service does not rise with queue length (1.54 to 1.57 across queue bins); within-period arrival gaps are close to Poisson (rescaled gaps have mean 0.95 against 1, and a KS p of 0.009; I did not verify whether conditioning on the per-period counts accounts for this, so the arrival check is not fully conclusive). The collector may want more history, or a rerun of this comparison, before treating the balk count as validated.

## What I checked

- **Dispatch threshold (round-1 fix):** `SERVER2_MIN_QUEUE = 3`, counted after step 1 with the starter included, as in the description. Replaying all 240 real periods through the round-2 simulator with the recorded state, arrivals and service times gives the same ordered event list as `data/events.csv` in every period (0 mismatches). The round-2 log `model_log/round2.csv` is identical to my replay (0 mismatches), and its counts match the real log (4472 arrivals, 114 balks, 4471 starts, 4466 departures).
- **Event logic:** the balking rule (balk only at 8 in the system), Server 1 dispatch, non-preemptive service, the event order at equal times, the starting-state handling (elapsed time, ids −1, −2, …, −100, −101) and the recording of the end state are consistent with the real data, as in round 1.
- **Service input model (lognormal):** `params.json` gives m = 0.30548 and s = 0.55227. These equal the maximum-likelihood estimates from the history service values (mean of ln x, and population sd of ln x), and `fit.py` computes them correctly. The sampler `exp(m + s·Z)` gives mean 1.582 against 1.577 real. The fit is consistent with the data: KS p = 0.27 for the lognormal, against p ≈ 10⁻²⁴² for the exponential rejected in round 1.
- **Remaining service of customers in service (total None):** `_lognormal_total_given_exceeds` draws T = F⁻¹(U) with U uniform on (F(e), 1). I tested it for e = 0, 0.5, 1.5, 3 and 6 against the truncated lognormal (20000 draws each): every draw exceeds e, and the KS p-values are 0.20 to 0.93. The departure time is t_start + (T − e), as the description requires, and this is confirmed by the free runs, which give the same y2 and y1 as the real data (below).
- **Free runs from recorded states (arrivals and service both random, in-service totals drawn from the conditional distribution):** mean y2 over periods is 0.241 against 0.232 real, and mean y1 is 2.85 against 2.92 real. Per period, y2 agrees within about 0.03 in the busy periods (for example period 11: 0.652 against 0.652; period 4: 0.616 against 0.585).
- **Arrival input model:** unchanged from round 1 (λ_p = arrivals / (15 × 30)). Per-period counts are consistent with Poisson (dispersion statistic 228.4 on 224 df, p = 0.41, as in round 1).
- **Capacity and balking** under random arrivals and service: the balk rule gives balks only at 8 in the system, as in round 1.

VERDICT: NO PROBLEM FOUND
