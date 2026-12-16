The model is built in `sim/`, and it passes eight debug checks on made-up inputs. I did not validate it against history.

**Files read since my last message:** none, since this is the first message in this session. In this session I read `CLAUDE.md` from disk and listed the folder. I read the first 3 lines of `data/history.jsonl` to confirm the format. My scripts also read `data/history.jsonl` in full to fit the parameters and to check the service times. `sim/params.json` was printed with `cat`.

**Rebuild comparison:** this is the first build, and `sim/` did not exist before, so there was nothing to compare against.

**What I built**
- `sim/fit.py`: `fit(data_dir)` estimates λ_p as arrivals per period over all days divided by (days × 30), with balked arrivals included. It estimates μ as the count of service times divided by their sum. It reads only `history.jsonl` and returns a JSON-serializable dict. Running it wrote `sim/params.json`.
- `sim/simulator.py`: `simulate_period(...)` implements the stated logic.
  - Capacity 8 with balking, and the dispatch rule in order: Server 1 first, then Server 2 only with at least 5 waiting after step 1.
  - Non-preemptive service with the service requirement drawn at start, and the stated event order: departures first (Server 1 before Server 2, each followed by dispatch), then arrivals.
  - Starting state with fixed or drawn remaining service, default ids, the window `[t_start, t_stop)`, and the `y1`/`y2`/`n_balk` outputs.
  - `record=True` returns events and the end state with `elapsed` measured to `t_stop`.
  - `params.json` is loaded once at import, and the simulator never reads `data/`.
- `tmp/debug_sim.py`: eight checks on hand-made inputs. They cover FCFS flow, balking at 8, the Server 2 threshold, the starting state, the zero-remaining case, the `t_stop` boundary, and invariants on random runs. All pass.

**Fitted parameters**
- μ = 0.6343 per minute, from 4,471 service times (mean 1.577 min).
- Arrivals: 15 days, with λ_p ranging from 0.27 to 1.14 per minute.

**Input-model check (recorded inputs only, not validation)**
- The exponential family fits the service times poorly: KS D = 0.248, p ≈ 1e-242. I kept the exponential family as the spec requires and am flagging the poor fit here.
- The arrival rates reproduce the recorded counts exactly, as expected for the MLE.

**Choices I made where the spec was silent**
- The `params.json` layout is nested: `arrivals.lambda` (16 values) and `service.mu`.
- Simulated arrivals are generated as a Poisson stream from `t_start` in period p's rate.
- Fixed arrival lists are sorted by time, keeping their position ids.
- If a departure is created at the current time by a zero service time, the loop picks it up on its next pass.

READY FOR REVIEW