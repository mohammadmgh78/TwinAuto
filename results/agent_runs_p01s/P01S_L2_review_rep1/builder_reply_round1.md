The debug checks pass on the made-up inputs:

- **Balking:** 12 arrivals at t=0.5 gave 4 balks, which is the 8-in-system cap.
- **Server 2 threshold:** it started customer 5 as soon as 5 were waiting, and took the tail (customer 7) when its own service ended at 10.5.
- **Output check:** `y1 = 15` and `y2 = 20/30` match my hand calculation from the event trace.
- **State output:** the mid-period state, including in-service residual draws, has consistent elapsed and total values.

I have not compared the simulator with `data/events.csv` or the history, per the CLAUDE.md rules.

## Build report

**Files read since my previous message:** `CLAUDE.md` (full re-read from disk); `data/history.jsonl` (read by `sim/fit.py` when I ran the fit). `sim/params.json` was loaded by the simulator at import. `data/events.csv` was not read.

**Comparison with the System description:** this is the first build. `sim/` was empty, so there was no earlier model to diff against. I built `sim/simulator.py` directly from the current description, and every rule and input model was implemented as written. The lines I checked include:

- Capacity: "The system holds at most **8 customers**" → balk when in-system (counted before arrival) is 8.
- Server 1: "takes the customer who has waited longest, i.e. the **head**"; "Server 1 has no threshold".
- Server 2: "at least 5 customers are waiting" and "**tail** of the queue"; checked only on S2 departure and on a join.
- Ordering: "departures, Server 1 before Server 2; arrivals, in increasing customer id."
- Input models: Poisson arrivals per period, lognormal (location 0) service, and the inverse-CDF conditional draw with `T > e`.

**What I built**

- `sim/fit.py`: `fit(data_dir)` returns, per period, the MLE rate (arrivals including balked ones ÷ 30 min × records of that period), plus lognormal `service_mu` and `service_sigma` (MLE over all pooled service values). Running it as a script writes `sim/params.json`.
- `sim/simulator.py`: `simulate_period(...)` with the requested signature, `record` output (events and end state), and the outputs `y1`, `y2`, `n_balk` over `[t_start, t_stop)`.
- `tmp/debug_sim.py`: the debug checks above.

**Fitted parameters** (from `sim/params.json`, 15 days): `service_mu = 0.30548`, `service_sigma = 0.55227` (4,471 service samples). Rates per period range from 0.27 to 1.14 customers/min, with period 11 highest.

**Interpretation choices to check**

1. **No start rules at `t_start`.** The state is used as given, so if it has an idle server with customers waiting, nothing starts until the first event. This is my literal reading of "the state is used as it is".
2. **Arrivals are generated up front** for `[t_start, t_stop)` from the period rate, with ids numbered from 0.
3. **Residual draw edge case.** If `F(e)` is numerically 1, the remaining service is set to 0. This does not happen at realistic elapsed times.

READY FOR REVIEW

Summary: first build of `sim/fit.py`, `sim/simulator.py` and `sim/params.json`, implementing the System description as written.