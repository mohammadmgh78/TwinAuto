The simulator and fitter are built, and the debug checks pass. I did not validate the model against the history.

Files read since my last message: `builder/CLAUDE.md` (full read from disk), `builder/data/history.jsonl` (first 2 lines only, to confirm the format), and a directory listing of `builder/`. I did not open `data/events.csv`.

**Comparison with the System description:** `sim/` had no prior code, so this is the first build and there were no differences to reconcile. I built directly from the description read from disk just now.

**Files written**
- `sim/fit.py`: `fit(data_dir)` reads `history.jsonl` and uses only `arrivals` and `service`.
  - Arrival rate per period: total arrivals in the period ÷ (30 × days observed). Result: 15 days.
  - Lognormal: μ and σ are the mean and population standard deviation of ln S, pooled over 4,471 service records.
- `sim/params.json`: written by running `fit` on `data/`. Here μ ≈ 0.3055 and σ ≈ 0.5523.
- `sim/simulator.py`: `simulate_period(...)` implements the logic as written:
  - balking at 8 in system, after departures at the same instant;
  - Server 1 rule, and Server 2 rule checked only when Server 2 frees or an admitted arrival stays in the queue;
  - non-preemptive service, with lognormal draws or the fixed list;
  - conditional remaining-service draws for customers in service at `t_start`;
  - `y1`, `y2`, `n_balk`, and the recorded events and end state.
- `tmp/test_sim.py`: debug checks on made-up inputs. All pass:
  - a hand-computed two-customer case (exact events and `y1`);
  - a 9-arrival balk case and the Server 2 start at t=0 and t=10;
  - no Server 2 start with 3 waiting;
  - an initial state with a departure at `t_start` and a window stop mid-service;
  - 150 random runs checking event order, system size ≤ 8, and end-state consistency.

**Choices I made where the description was silent**
- When Server 2 frees, the Server 1 rule runs before the Server 2 check.
- An arrival that starts on Server 1 does not trigger the Server 2 check. An arrival that stays queued does, even if Server 1 started a different waiting customer in the same step.
- Simulated arrivals are generated from `t_start` to `t_stop` before the event loop starts. This gives the same distribution as generating them lazily.
- The random draw order is: conditional remaining service for Server 1, then Server 2, then arrivals, then service draws as each service starts.

**Not done**
- I did not check the fitted distributions against the recorded inputs. That is optional under the rules and I left it to the validation team.

READY FOR REVIEW. Summary: first build of `sim/fit.py`, `sim/simulator.py`, and `sim/params.json` from the System description. Debug checks in `tmp/test_sim.py` pass.