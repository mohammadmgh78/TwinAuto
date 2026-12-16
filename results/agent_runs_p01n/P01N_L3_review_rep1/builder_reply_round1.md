The model is built in `sim/` and ready for review.

**Files read in this session (since my last message):**
- `CLAUDE.md` (read from disk at the start of this build)
- `data/history.jsonl`, read by `sim/fit.py` and `tmp/check_inputs.py` to estimate parameters and check the input families
- I did not read `data/events.csv`.

**Rule check:** This is the first build, so there was no earlier `sim/` to update. I compared the disk copy of the System description with the implementation. Key lines matched: "At most 6 customers can be in the system at once" (line 37), "if Server 2 is idle and at least 5 customers are waiting" (line 45), "1. service completions, Server 1 before Server 2; 2. arrivals" (lines 52–54), "Rule 1 … then Rule 2" on arrival (line 50), and the arrival and service input models (lines 69 and 71).

**What I built:**
- `sim/fit.py`: `fit(data_dir)` estimates one arrival rate per period (arrivals over all days divided by 30 × days observed) and the service rate `μ` (MLE = 1/mean, pooled). It writes `sim/params.json` when run as a script.
- `sim/simulator.py`: `simulate_period(...)` is a discrete-event simulator. It implements both servers, the balking rule, Rule 1 and Rule 2 with the stated check points, the tie order, the window start checks, `y1`/`y2`/`n_balk` over `[t_start, t_stop)`, and the event and end-state recording.
- Fitted parameters (`sim/params.json`): `μ = 0.6343` per minute (mean service 1.577 min). Arrival rates per period range from 0.271 (period 15) to 1.142 (period 11) per minute.

**Choices I made where the description was silent:**
- Initial rule checks at `t_start` are skipped if `t_start >= t_stop`, so an empty window records no starts.
- Fixed arrivals at exactly `t_start` are kept; those before `t_start` are skipped.
- Simulated arrivals use the period's rate for the whole window, even past minute 30.
- A customer in service at `t_start` with no total gets its remaining time from the exponential. It does not consume the fixed service list.

**Debug results (made-up inputs only, `tmp/debug_sim.py` and `tmp/smoke.py`):**
- Capacity and overflow: 8 arrivals with 6 slots and Rule 2 triggering at 5 waiting gave 2 balks, as expected.
- Tie at the same instant: a completion at t=10 freed a place, so the arrival at t=10 joined and did not balk.
- Split consistency: running `[0, 12)` then `[12, 30)` from the recorded state gave an identical event list to one full run, and `y2` was additive across the two windows.
- Smoke: simulated inputs, continuation from a recorded state, and an empty window all run without errors.

**Input-family checks (against recorded inputs only, `tmp/check_inputs.py`):**
- Arrivals (gaps scaled by the period rate vs Exp(1)): KS stat 0.024, p = 0.009. This is a small deviation.
- Service times vs Exp(μ): KS stat 0.248, p ≈ 0. **The exponential family fits poorly.** Per the rules I have not replaced it. The collector should be told.

I did not compare simulator outputs with the history or with `events.csv`, and I did not compute any PIT or goodness-of-fit results on outputs.

READY FOR REVIEW — first build of `sim/fit.py` and `sim/simulator.py`, with `sim/params.json` fitted to `data/`. The service-time family fits poorly (KS p ≈ 0), flagged above and not changed.