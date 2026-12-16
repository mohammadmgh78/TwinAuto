The model is built in `sim/` and is ready for review. This was the first build, so `sim/` was empty and there was no earlier model to diff. I implemented every rule and input model from the current `CLAUDE.md`, which I re-read from disk.

**Files read in this message:** `CLAUDE.md` (from disk). `data/history.jsonl` was read only by `sim/fit.py` and `tmp/check_inputs.py`, for arrival counts, exposure and service times. I did not read `data/events.csv`.

**What I built**
- `sim/fit.py`: `fit(data_dir)` returns λ₀…λ₁₅ (arrival count ÷ 30 min × lines for that period, balked arrivals included), and μ and σ of ln S over all service requirements (MLE, ddof=0). Running `python sim/fit.py` writes `sim/params.json`. The fit gives 4,471 service requirements, μ = 0.3055, σ = 0.5523.
- `sim/simulator.py`: `simulate_period(...)` as specified. It covers capacity 8 and balking, Server 1 head-of-queue, Server 2 tail-of-queue at ≥5 waiting, non-preemptive service, same-instant ordering, the window [t_start, t_stop), and the outputs y1, y2, n_balk. With `record=True` it returns events and the end state with `total` filled in.
- The remaining-service draw uses the survival-function form of S = F⁻¹(F(e)+U(1−F(e))) for numerical stability. For e = 0 it is an ordinary lognormal draw.
- No file reads happen at call time; `params.json` is loaded once at import.

**Debug checks (`tmp/check_sim.py`, made-up inputs only, all pass)**
- Hand trace: six arrivals at t=0 with 10-min services give y1 = 40/3, y2 = 1/3, and the correct order of departures at t=10 (Server 1 before Server 2). Server 2 takes customer 5, the tail.
- Nine arrivals at t=0 with 100-min services: exactly one balk, y1 NaN, y2 = 1.
- A window starting at t=10 skips arrivals before t_start, keeps original arrival times, and produces a correct end state.
- 200 random runs: capacity and Server 2 rules hold, and the end state is consistent.

**Input-model check (`tmp/check_inputs.py`, recorded inputs only, no output comparison)**
- Lognormal: KS on ln S against the fitted normal gives D = 0.015, p = 0.27. No sign of misfit.
- Poisson: var/mean of per-period counts ranges from 0.40 (period 6) to 1.52 (period 14). With 16 days per period this is mostly within noise, but periods 6 and 15 (≈0.4) are low-dispersed. I did not replace the family.

**Interpretation choices (please check)**
1. Arrival step 2a when Server 1 is idle but the queue is non-empty. This can't happen in a consistent state. I join the tail and run the Server 1 check, so the head starts. This keeps FIFO.
2. Simulated arrivals are generated from t_start. Their ids count balked customers too.
3. Server 2 busy time is the overlap of each Server 2 service interval with the window.
4. A period with no data would get λ = 0. None occurs in this data.

I did not validate the model against history. Those judgments are left to the validation team.

READY FOR REVIEW. Summary: first build of `sim/fit.py`, `sim/simulator.py` and `sim/params.json` from the current System description. There was no prior model to diff. Debug checks pass on made-up inputs. Interpretation choice 1 is the one most worth a look.