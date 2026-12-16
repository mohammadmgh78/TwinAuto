I re-read CLAUDE.md from disk and compared it with the model, rule by rule. Two things differed, and I've updated the model for both.

**What changed in CLAUDE.md:**

- *Input models*, item 3: "A lognormal distribution: the natural logarithm of a service requirement (in minutes) is normal with mean μ and standard deviation σ." Previously it was exponential with rate μ.
- *Customers present at the start of a window*: "its remaining service time is drawn from the service distribution conditioned on the requirement exceeding e (see Input models)." Previously it was a fresh draw.
- *Input models*, item 3, also says: "For a customer in service whose total requirement is not known, with elapsed service e > 0 … X = F⁻¹(F(e) + U × (1 − F(e))), and the remaining service time is X − e."

Unchanged, and matching the code: rule 1 with the threshold 5 − 0.5 × n_S, rules 2 and 3, the same-instant ordering, the arrival input models, and the outputs and interface.

**What I changed:**

- **`sim/fit.py`**: service parameters are now `service_mu` (mean of ln x) and `service_sigma` (sd of ln x, divisor n). The old `service_rate` key is gone.
- **`sim/simulator.py`**:
  - Fresh service requirements are `rng.lognormal(mean=μ, sigma=σ)`.
  - Remaining time for an unknown total uses the conditional inverse-CDF formula, with `U = rng.random()`, Φ and Φ⁻¹ from `statistics.NormalDist`, and remaining = max(X − e, 0).
  - For e = 0 the same formula reduces to an unconditional lognormal draw. I took that as the intended reading.

**Checks:**

- Smoke tests in `tmp/smoke_test.py` all pass.
- `tmp/unknown_total_check.py` (new): for e = 0, 0.5, 3 the conditional draws never fall below e, and a state with unknown total runs and records correctly.
- Inputs-only check (`tmp/input_check.py`): fitted μ = 0.9887 and σ = 0.4696; the lognormal KS on recorded service times gives p = 0.97. Arrival fits are unchanged (Premium p = 0.61, Standard p = 0.93).

I did not compare simulator outputs with history.

READY FOR REVIEW — Service requirements are now lognormal (μ, σ by MLE with divisor n), and an unknown remaining service time is drawn from the lognormal conditioned on exceeding e. Everything else in the System description is unchanged, and the model matches it.

Files read this turn: `CLAUDE.md`, `sim/fit.py`, `sim/simulator.py`. The fit reads `data/history.jsonl`.