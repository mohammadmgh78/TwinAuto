Rebuilt for the per-period arrival rates. The only two changes are in the arrival rate code; the logic, balking, dispatch and service code are untouched.

**Files read in this message:** `CLAUDE.md`, `sim/fit.py`, `sim/simulator.py`, `sim/params.json` (first 300 characters, to confirm the new format), `data/history.jsonl` (first line, for the single test run).

**What changed**

- `sim/fit.py`:
  - `lambda_P` and `lambda_S` are now lists of 16 rates, one per period. Each is the count of calls of that class in that period, balked calls included, divided by (number of distinct days × 30 minutes).
  - The old constant `_PERIOD_MINUTES = 480` is replaced by `_HALF_HOUR_MINUTES = 30` because the divisor is now per half-hour.
  - `n_calls` is still reported, now summed over the per-period counts.
  - The module docstring line for arrivals is updated to match.
  - `mu`, `sigma`, `n_days` and `n_service` are unchanged.
- `sim/simulator.py`: the rate lookup now reads the rate of the period being simulated, `p['lambda_P'][period]` and `p['lambda_S'][period]`. The arrival-drawing code already used `lam[cls]`, so it needed no change.
- The "Changes" item about the balking sentence is a description-only edit; the code had no such sentence, so nothing changed there.

**Outputs**

- `sim/params.json` is regenerated from `data/` (15 days; 1978 Premium and 3151 Standard calls; 4858 service requirements). The per-period rates range roughly 0.14–0.45 per minute for Premium and 0.25–0.60 for Standard.
- The single test run of `simulate_period` on the first recorded state (`record=True`, period 0, sampled arrivals and service) ran without error. It returned `y`, `events` (37 entries), `state` (keys `next_id`, `queue`, `servers`) and `inputs` (keys `arrivals`, `service`; 13 arrivals). The `y` tuple was `(0.0, 0.0, 0.0, 0.0)` for that single run. I did not compare it with the recorded outputs, as the rules require.

READY FOR REVIEW