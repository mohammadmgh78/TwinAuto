The rebuild is done and the model runs. The changes are limited to the two items under "Changes from the previous version"; nothing else in the code was touched.

**Files read since my last message:**
- `CLAUDE.md` (from disk)
- `sim/simulator.py`
- `sim/fit.py`
- `data/history.jsonl` (first line only, by the single test run in `tmp/run_once.py`)

**What changed**

*Agent 3's stay on the phones (`sim/simulator.py`)*
- After a completion with nobody waiting, Agent 3 stays on the phones, free, until C + 10 minutes. A caller starting with him clears that window.
- The return to the back office is a timed event. It is processed with the completions, before arrivals at the same instant.
- At `t_start`, Agent 3 is on the phones if his last completion in `today['agents'][3]` is not `None` and C + 10 ≥ `t_start`. My lookup also accepts a list-style `agents` (index 2), since the description is ambiguous on that point.

*Per-agent service distributions (`sim/fit.py` and `sim/simulator.py`)*
- `fit()` returns `service_mu` and `service_sigma` as lists of three values, one per agent. Each is the MLE of ln S over the calls that agent started.
- `simulate_period` draws each service time from the distribution of the agent that starts the call.
- Remaining service for a call in progress is conditioned using the lognormal of the agent serving it.

**Choices I made**
- Ties at the same instant: completions are processed first, then Agent 3's return, then arrivals. Within completions, the agent order is unchanged.
- The `today` lookup is written to work with either a dict keyed by agent number or a list.

**Run results**
- `sim/fit.py` was run on `data/`, and `sim/params.json` was saved. Per-agent `service_mu` ≈ [0.992, 0.990, 1.690] and `service_sigma` ≈ [0.486, 0.487, 0.480]. Arrival rates are unchanged.
- One recorded state (day 1, period 0) was run with `record=True`. It returned `y`, `events` and `state` in the required format. I did not compare outputs or events with the recorded data.

READY FOR REVIEW

Files read: `CLAUDE.md`, `sim/simulator.py`, `sim/fit.py`, `data/history.jsonl` (first line only).