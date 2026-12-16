The service-time rules changed, so I updated the model. The Server 2 threshold (3) and the arrival and balking rules are unchanged.

**CLAUDE.md comparison:** I re-read `CLAUDE.md` from disk and compared it with the model, section by section.
- *Logic* (lines 38–63): the same as my build. Server 2's threshold is still "at least 3" (line 48).
- *Arrivals* (line 67): unchanged. Still a Poisson process with a rate per period.
- *Service requirements* (line 69): changed. It was exponential with rate μ. It is now lognormal, with `ln S ~ Normal(mu, sigma²)` and `S = exp(mu + sigma × Z)`. Fitted by MLE with a divisor-n standard deviation.
- *Remaining service at t_start* (line 71): changed. It was a memoryless exponential draw. It is now conditioned on exceeding the elapsed time: `U ~ Uniform(F(elapsed), 1)` and `total = F⁻¹(U)`, with F the lognormal CDF.

**What I changed:**
- `sim/fit.py`: now returns `mu` (mean of ln S) and `sigma` (std of ln S, divisor n). The old service rate is gone.
- `sim/simulator.py`:
  - Service draws are `exp(mu + sigma·Z)` with Z from `rng.standard_normal()`.
  - Customers in service at `t_start` with `total` unknown use the conditional draw above. The CDF and inverse CDF come from `scipy.stats.norm` on the log scale. Nothing else is drawn for them.
- `sim/params.json`: regenerated. Fitted values: μ = 0.3055, σ = 0.5523, 15 days.

**Checks:** `tmp/test_sim.py` still passes. The hand-worked case uses fixed service, so its numbers are unchanged. The random-run and missing-ids checks also pass. I did not validate the model against history.

**Files read since my previous message:** `CLAUDE.md` (from disk).

**Files written or changed:** `sim/fit.py`, `sim/simulator.py`, `sim/params.json`.

READY FOR REVIEW