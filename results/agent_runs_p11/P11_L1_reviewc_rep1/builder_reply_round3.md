The rebuild is done. Only the two parts named in "Changes from the previous version" were changed: the arrival process and the fit of `k`.

**Changes**

- **`sim/fit.py`**
  - Added a `_nb_shape_mle(totals, mu)` helper. It fits the shape `k` by maximum likelihood to the 15 daily totals, using the negative binomial with size `k` and success probability `k/(k+μ)`, where `μ = 30 × Σλ_p`. The search is bounded to `k` in [1e-3, 1e6].
  - `fit()` now computes the daily totals and returns `k` alongside the existing keys.
  - The module docstring line for input model 1 now mentions the demand factor.
  - The per-period rates, `p`, and the two lognormals are unchanged.
- **`sim/simulator.py`**
  - `_Clinic` stores `state['today']`.
  - `_make_arrivals` now draws the demand factor `D` at the start of every call, from gamma with shape `k + N` and rate `k + E`. `N` is the number of arrivals in `today['arrivals']`. `E` is the sum of `30·λ_q` over the earlier periods of the day, plus `λ_period · t_start`.
  - The arrival rate becomes `D·λ_period`. The exponential gap sampling and class draws are unchanged.
  - I draw `D` even when `fixed['arrivals']` is given, because the spec says "in every call". The draw is unused in that case, but it does advance the RNG stream.

**Outputs**

- `sim/params.json` has `k` = 47.27. The other parameters are unchanged from the previous fit: 16 period rates, `p_urgent` = 0.284, triage μ = 1.053 and σ = 0.387, consultation μ = 2.190 and σ = 0.509.
- The check call on one recorded state ran without error. It returned `y`, `events` (5 entries), `state` (with `next_id`, both queues and `servers`) and `inputs` (with `arrivals` and `service`), in the required format. I did not compare the outputs with the recorded ones.

**Files read since my previous message**

- `CLAUDE.md`
- `sim/fit.py`
- `sim/simulator.py`
- `data/history.jsonl`, read by `sim/fit.py` when it ran on `data/`, and its first line read by `tmp/check_run.py` for the single-state check.

Files written: `sim/fit.py`, `sim/simulator.py`, `sim/params.json`, `tmp/check_run.py`.

READY FOR REVIEW