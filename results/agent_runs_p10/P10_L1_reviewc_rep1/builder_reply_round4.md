The rebuild is done, and the model runs in the required format. I changed only `sim/fit.py`, because the changes list only Input models 1 and 3 (fit). `sim/simulator.py` is unchanged.

**What changed in `sim/fit.py`:**
- **Arrivals (Input model 1):** the period of each `arrive` row is its `period` column if the file has one. If not, it is `floor(time / 30)` on the day clock.
- **Repair time (Input model 3):** the day clock is `time + 30 × period` if there is a `period` column, otherwise `time`. The job type comes from the `type` column of the job's `arrive` row if that column exists, otherwise from its `arrivals` entry in `history.jsonl`. The MLE of `mu_k` and `sigma_k` (mean and divisor-`n` standard deviation of `ln(s)`) is unchanged.
- The module docstring now describes these two behaviours.

**Runs:**
- `python sim/fit.py data` ran and wrote `sim/params.json`. The arrival rates per period are in `arrival_rate`, and the lognormal parameters per type are in `service` (A: mu 2.011, sigma 0.470; B: mu 2.468, sigma 0.649; C: mu 1.637, sigma 0.475).
- `simulate_period` ran once on the first recorded state in `history.jsonl`, with `record=True`. It returned `y`, `events`, `state` and `inputs` in the required format. The test was a format check only; I did not compare its outputs with the recorded ones.

I did not check which of the optional columns `data/events.csv` actually has. The fit handles both cases, so no decision depended on it.

**Files read this round:**
- `CLAUDE.md` (from disk)
- `sim/fit.py`
- `sim/simulator.py` (read to confirm it needed no change)
- `data/events.csv` (read by the `fit.py` run)
- `data/history.jsonl` (first line only, read by `tmp/run_once.py`)

READY FOR REVIEW