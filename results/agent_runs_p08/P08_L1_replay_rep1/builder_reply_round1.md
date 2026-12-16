I built the model in `sim/` from the System description. There was no earlier `sim/` to compare against, so the implementation is new.

**Files read since the start of this session:** `CLAUDE.md` (re-read from disk for this build), `data/history.jsonl` and `data/events.csv` (first few lines only, to check the format; the parameters were fitted from `history.jsonl`). Also a directory listing of the builder folder.

**Rule check against the System description:** the rules were implemented as written, each in the code of `sim/simulator.py`:
- Calls: a call starts at once on the lowest-numbered free agent, otherwise joins the queue in arrival order.
- Freed agent: takes the longest-waiting Standard if it has waited ≥ 5 min; else the longest-waiting Premium; else the longest-waiting Standard.
- Hang-up at arrival + patience, only while still waiting.
- Same-instant order: completions, then hang-ups, then calls (Premium before Standard).
- Input models: Poisson arrivals with 16 rates per type; one Weibull patience; one lognormal service time. Conditional draws for patience (given waited) and service (given elapsed) use the formulas in the Input models section.

**Fitted parameters (`sim/params.json`):**
- Arrival rates: 16 per-period rates per type, computed as count / (15 days × 30 min). Premium ranges from 0.129 to 0.451 per minute and Standard from 0.271 to 0.618.
- Patience: Weibull, shape 1.937, scale 6.779 min. Fitted by censored MLE from 397 exact hang-ups and 2,442 censored starts.
- Service: lognormal, μ = 0.9802, σ = 0.4814, from 4,860 recorded requirements.

**Fit checks (inputs only):**
- Service: KS test against the fitted lognormal gives p = 0.99.
- Arrivals: variance/mean of per-period counts across days has median 0.88 (Premium) and 0.81 (Standard), consistent with Poisson on 15 days.
- Patience: not formally tested against the data beyond the MLE.

**Choices I made where the description was open:**
- Patience censoring: customers still waiting at the end of day 15 are not in the data, so they are excluded. This biases the fitted patience slightly low.
- Ids: when both arrival lists are fixed, ids are whole-period positions. Otherwise simulated arrivals are numbered from 0 at `t_start`.
- Patience index for simulated arrivals: skipped using `today['arrivals']` (arrivals of the period before `t_start`).
- Fixed service list is consumed only by customers starting at or after `t_start`.
- A queued customer whose hang-up time is before `t_start` is clamped to `t_start`. This should not occur with a consistent state.

**Debugging (not validation):** I ran the simulator on made-up states in `tmp/`. The rule checks passed, and a period split at `t_stop=14` then resumed gave the same 41 events as the whole run when all inputs were fixed. One limitation follows from the interface: the recorded `state` has no patience for queued customers, so resuming with fixed patience cannot carry queued customers' hang-ups across the split.

READY FOR REVIEW