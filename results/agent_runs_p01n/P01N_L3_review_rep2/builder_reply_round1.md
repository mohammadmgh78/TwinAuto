Files read since my last message: `builder/CLAUDE.md` (read from disk), and the names in the `builder` folder. My scripts also read `data/history.jsonl`, for the `arrivals` and `service` fields only, and `sim/params.json` during the input check. I did not read `data/events.csv`.

**Rule check:** This is the first build, so there was no earlier model to diff. I checked the simulator against the System description and Input models as written. The logic follows these lines: capacity 6 and balking (lines 39, 45–48), service completion (52–53), Server 1 and Server 2 rules (57–62), order of processing (66–68), outputs (72–75), and both input models (81–83, 88–90).

**What I built**

- `sim/fit.py`: `fit(data_dir)` reads only `arrivals` and `service` from `history.jsonl`. It sets λ_p = arrivals in period p (balkers included) ÷ (30 × number of days with period p). It sets μ = 1 / mean of all service requirements. It raises an error if a period has no data, so it never writes NaN. Running it wrote `sim/params.json`: μ = 0.63428 per minute (mean 1.5766 min, n = 4471), with λ_p ranging from 0.2644 to 1.1424 per minute.
- `sim/simulator.py`: `simulate_period(...)` is a discrete-event loop with the stated ordering. Departures come first, Server 1 before Server 2, then arrivals by id. After each event it applies the Server 1 rule and then the Server 2 rule. It supports fixed or simulated arrivals and service, partial windows, and `record=True` with events and end state. It loads `params.json` once at import and never reads `data/`.
- `tmp/smoke_test.py`: a debug check on made-up inputs. It confirms capacity, balking, the Server 2 threshold, event order, and end-state consistency. All checks pass, and I checked one trace by hand.
- `tmp/check_inputs.py`: checks the fitted inputs against recorded inputs only, with no simulator outputs.

**Choices I made where the description was silent**

- Simulated arrival times come from the Poisson process started at `t_start`, and any time ≥ 30 is dropped.
- A customer in service at `t_start` with `total` missing gets its remaining time drawn at the start of the call.
- The server rules are applied once at `t_start`. This changes nothing for a consistent state.
- Balk events have `server = None`.

**Input fit:** The service-time fit is poor. A KS test of the recorded service times against Exp(μ) gives D = 0.248, p < 0.0001. Per the rules I kept the exponential family and am reporting it, not replacing it. The per-period arrival counts look roughly Poisson: variance/mean is about 0.4–1.5 across periods, which is within noise for 15 days.

READY FOR REVIEW