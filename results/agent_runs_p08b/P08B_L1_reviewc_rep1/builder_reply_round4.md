The service fit is rebuilt from `events.csv`, and `sim/simulator.py` is unchanged because the change list touches only the service fit.

**What changed (`sim/fit.py` only)**
- Service requirements now come from `events.csv`: for each call, `depart` time minus `start` time, both measured as time + 30 × period. Calls with no `depart` row are skipped.
- I added a helper, `_service_times`, that does the pairing. The arrivals and rate fitting are untouched.
- One deliberate deviation from the literal wording: I pair rows on (day, id, server), not just (id, server). Caller ids restart each day, so pairing on id and server alone would mix calls from different days.
- `mu` and `sigma` are still the mean and divisor-n standard deviation of ln(service), so the family is unchanged.

**What I ran**
- `python sim/fit.py data` wrote `sim/params.json`. It reports `mu` = 0.99579, `sigma` = 0.52946, 4,843 service times from 15 days, and 1,978 Premium and 3,151 Standard calls.
- A scratch check in `tmp/check_rebuild.py` called `simulate_period` once on the first recorded state in `history.jsonl`, with `record=True`. It returned `y`, `events` (37 events), `state` (keys `next_id`, `queue`, `servers`) and `inputs` (keys `arrivals`, `service`) in the required format. I did not compare the outputs or events with the recorded ones.

Files read since my previous message:
- `C:\TwinAutoRuns\P08B_L1_reviewc_rep1\builder\CLAUDE.md`
- `C:\TwinAutoRuns\P08B_L1_reviewc_rep1\builder\sim\fit.py`
- `C:\TwinAutoRuns\P08B_L1_reviewc_rep1\builder\sim\simulator.py`
- `C:\TwinAutoRuns\P08B_L1_reviewc_rep1\builder\data\events.csv` (read by `fit.py`)
- `C:\TwinAutoRuns\P08B_L1_reviewc_rep1\builder\data\history.jsonl` (read by `fit.py`, and the first line read by the scratch check)

READY FOR REVIEW