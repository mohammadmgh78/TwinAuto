Files read in this turn: `CLAUDE.md` (re-read from disk), `data/history.jsonl` (first two lines, for format), and the builder folder listing. The fit and checks also read `data/history.jsonl` in full.

## What changed

This is the first build: `sim/` did not exist, so nothing was compared against an earlier version. I checked the code against each rule in the System description. The key lines I implemented:

- **Order at one instant** (Logic, "Order of processing"): departures first, lowest agent number first, then arrivals one at a time, Premium before Standard.
- **Choice rule** (Logic, "Choice of the next customer"): Standard first if its wait is ≥ 5 min, else the longest-waiting Premium, else the longest-waiting Standard.
- **Input models**: Poisson arrivals with 16 per-period rates per type; exponential service with one rate μ.

## What I built

- **`sim/fit.py`**: `fit(data_dir)` counts arrivals per period divided by (days × 30) and computes μ = (number of service records) / (their sum). The days are the distinct `day` values in the history. Running it writes `sim/params.json`.
- **`sim/simulator.py`**: `simulate_period(...)` with the interface from CLAUDE.md. It loads `params.json` once at import and never reads `data/`.
- **`tmp/smoke_test.py`**: five checks on made-up states. All pass: both choice rules, the same-instant ordering, continuation from a recorded-style state, and a full-period check that no agent is double-booked. These are debugging checks only, not comparisons with history.
- **`tmp/input_check.py`**: checks the fitted families against the recorded inputs only.

## Fitted parameters (`sim/params.json`)

- 15 days; μ = 0.3332/min (mean service 3.00 min, 4574 service records).
- Premium rates range from 0.12 to 0.40 calls/min; Standard from 0.18 to 0.54 calls/min.

## Input checks (inputs only, no outputs)

- Premium arrivals (time-rescaled, Exp(1) gaps): mean gap 0.992, KS p = 0.61. Fits.
- Standard arrivals: mean gap 0.996, KS p = 0.93. Fits.
- **Service requirements: exponential fits poorly** (KS p ≈ 0.000, mean 3.00). Per CLAUDE.md I have kept the exponential family and am reporting it, not replacing it.

## Choices I made where the spec was silent

- **Ids with one fixed arrival list and one simulated**: I numbered all arrivals from `t_start` on, 0, 1, 2, …. The spec gives whole-period numbering only when both lists are fixed.
- **Zero-length services**: a departure that falls at the same instant as the current event is processed before the next arrival.
- **Negative remaining time** (`total − elapsed < 0`): clamped to 0, so the customer departs at `t_start`.
- **Simulated arrivals** are generated to the end of the period (30 min) but only processed before `t_stop`.
- **`params.json`** holds extra diagnostic fields (counts, total service minutes) besides the rates and μ.

READY FOR REVIEW — Built `sim/fit.py`, `sim/simulator.py` and `sim/params.json` from the System description. The model follows the logic and the exponential/Poisson families as written. The service fit is poor on the KS test (p ≈ 0), which I am reporting, not changing.