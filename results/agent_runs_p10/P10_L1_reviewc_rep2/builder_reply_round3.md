The rebuild is done. I changed the three parts of the model that the "Changes from the previous version" subsection lists, and nothing else.

**Changes**

1. **Arrival job type (Logic):** `sim/simulator.py` now draws each arriving job's type with `rng.choice(3, p=...)` using `p_A`, `p_B`, `p_C` from `params["type_probs"]`. It was a uniform draw before.
2. **Job-type fit (Input model 2):** `sim/fit.py` now computes `p_k` as the share of all arrivals of type `k` over all days in `history.jsonl`. It returns these as `"type_probs": {"A", "B", "C"}`. I also updated the module docstring, which said Input model 2 had no parameters.
3. **Fit input sources (Input models 1 and 3):** no code change. `fit.py` already counts arrivals from the `arrivals` field and takes service requirements from the `starts` field of `history.jsonl`, which is what the description now names.

**Files**

- Changed: `sim/fit.py`, `sim/simulator.py`.
- Regenerated: `sim/params.json` by running `sim/fit.py` on `data/`. It now includes `type_probs`: A 0.3868, B 0.3995, C 0.2137.
- Scratch: `tmp/run_once.py`, which runs `simulate_period` once on the first recorded state with `record=True`, using `fixed={'arrivals': None, 'service': None}` and `rng` seed 1. It returned `y`, `events`, `state` (keys `next_id`, `queue`, `servers`) and `inputs` (keys `arrivals`, `service`) in the required format. I did not compare the outputs with the recorded ones.

**Left as is**

- The service fit still skips repairs with `service <= 0`, because `ln(0)` is undefined. The description says to use every started repair, so if the data contains zero-length services this is a deviation to check.

**Files read since my previous message:** `CLAUDE.md`, `sim/fit.py`, `sim/simulator.py`, and `data/history.jsonl` (read by `fit.py` and by `tmp/run_once.py`). I also listed `sim/` with a glob, and I wrote `tmp/run_once.py`.

READY FOR REVIEW