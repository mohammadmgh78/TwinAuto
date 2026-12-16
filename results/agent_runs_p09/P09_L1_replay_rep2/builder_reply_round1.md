The model is built in `sim/`, and I checked it on made-up inputs. This was the first build, so there was no earlier model to diff against. I compared the full System description, including the outputs, the ordering rules and both input models, with the code.

**Files read since my last message:** `CLAUDE.md` (full, from disk); `data/history.jsonl` (first 3 lines for format, then read in full by `sim/fit.py` and `tmp/check_sim.py`); `data/events.csv` (first 5 lines for format). I also listed the builder folder.

**Files written:**
- `sim/fit.py`: `fit(data_dir)` estimates one arrival rate per period (arrivals ÷ (days × 30), per minute) and one lognormal (MLE of mean and population std of log requirements, all agents pooled). Running it as a script writes `sim/params.json`.
- `sim/params.json`: fitted from `data/`. Arrival rates range from 0.28 to 0.72 per minute. Lognormal mu = 1.0832, sigma = 0.5396, from 3,885 requirements.
- `sim/simulator.py`: `simulate_period` with the required signature, returning `y`, `events` and `state` when `record=True`.
- `tmp/check_sim.py`: debug and input-fit checks.

**Choices I made where the description was open:**
- Simulated arrivals are generated up to the end of the period (30 min), and only events before `t_stop` are processed.
- Agent 3 is treated as on the phones exactly while he is serving, since he returns to the back office as soon as he is free with an empty queue.
- Remaining service for a call with `total = None` is drawn by inverse-CDF sampling from the lognormal conditioned on being greater than the elapsed time. In the extreme tail, where the normal survival function underflows, an exponential approximation is used. This case should never occur with the fitted parameters.
- `today` is accepted but not used. No rule in the description depends on what happened earlier in the day.

**Checks (debug only, no comparison with recorded outputs or events):**
- 300 random full-period runs completed with valid outputs.
- A hand-made case shows Agent 3 joining at the moment the queue reaches 4, FIFO order holding, and departures and starts recorded in the right order.
- Running the period as [0, 12) and then [12, 30) with fixed inputs reproduces the whole-period event list exactly.
- Input fits: service requirements vs lognormal, KS p = 0.16. Within-period inter-arrival gaps vs exponential, KS p ≥ 0.085 in every period. These are reported only; I did not replace either family.

READY FOR REVIEW