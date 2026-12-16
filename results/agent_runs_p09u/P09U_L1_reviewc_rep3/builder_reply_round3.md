The model is rebuilt for the new description, and both required runs completed.

**What changed in `sim/simulator.py`** (`fit.py` unchanged, since Input models says no change):

- **Dispatch rule 3:** Agent 3 now starts only when 4 or more callers are waiting. The `or on_phones3(t)` clause is removed.
- **Dispatch rule 4 (new):** `dispatch()` takes an `arrival_to_empty` flag, set in the `arrive` branch when the queue was empty before the arrival. After rules 1 to 3 have settled, if the flag is set, the queue holds only that caller, and Agent 3 is free and on the phones, Agent 3 starts that caller. `t_start` and `depart` calls don't set the flag.
- **Wait measure:** `start()` computes `wait = t - arr`. I also removed the loop that reset `q` for every waiting caller on each start. That reset is the mechanism the Changes entry describes, and `q` should remain the joining time. This also changes the `q` values reported in the output state, which is a side effect to be aware of.

**Already correct, left as is:** Agent roles and the 10-minute phone window (`on_phones3`), Agent 3 after a call ends (it stays on the phones when the queue is empty, and starts the next caller at once when the queue is not empty), and the `t_start` state for Agent 3 from `last_completion`.

**Runs:**
- `sim/fit.py` on `data/`, saved to `sim/params.json`: λ = 0.5479 calls/min, lognormal μ = 1.0580, σ = 0.5273.
- `simulate_period` on the first recorded state (day 1, period 0), `record=True`, default window, seed 1. It returned `y` = (1.615, 0.0667, 0.4, 0.937), 45 events, and `state`/`inputs` in the required format. I ran this through `tmp/run_once.py`, which reads `data/history.jsonl` to get the state. I did not compare outputs with the recorded values.

**Files read:**
- `CLAUDE.md` (from disk)
- `sim/simulator.py`
- `sim/fit.py`
- Directory listing of `sim/` (Glob)
- `data/history.jsonl`, read by `tmp/run_once.py` for the single recorded state

READY FOR REVIEW