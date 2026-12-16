The rebuild is done. The change was limited to the one line the "Changes from the previous version" subsection concerns.

**Files read since my last message:** `CLAUDE.md` (from disk), `sim/` (directory listing), `sim/simulator.py`, `sim/fit.py`, and the first line of `data/history.jsonl` (read by the one-off run script `tmp/run_once.py`).

**What changed**

- `sim/simulator.py`, call-end handling in the event loop: the old code set the ended call's `depart` to infinity but left the server object in place. Because `dispatch` skips any server that is not `None`, the agent was never freed, so it could never be offered callers again. It now sets `busy[dep_k] = None` at the call-end instant. The subsequent `dispatch(dep_t)` then offers that agent callers at the same instant, as the description requires. The `state` output already lists only non-`None` servers, so an ended call is no longer carried into `state`. A call ending at or after `t_stop` is still listed, with `elapsed` up to `t_stop` and `total` filled in.
- `sim/fit.py`: unchanged. The change concerns agent freeing and carried state, not the input models.

**What I ran**

- `python sim/fit.py data` ran once and rewrote `sim/params.json`. Values: `lambda_P` 0.2747, `lambda_S` 0.4376 per minute, `mu` 0.9966, `sigma` 0.5299. The fit logic is unchanged, so these are the same estimates as before.
- `simulate_period` ran once, with `record=True`, on the state at the start of day 1, period 0 (from `data/history.jsonl`), using `numpy.random.default_rng(1)`. It returned `y`, `events`, `state` and `inputs` in the required format. The state keys are `next_id`, `queue` and `servers`, and the inputs keys are `arrivals` and `service`. I did not compare the outputs with the recorded values.

**Choices I made**

- The initial dispatch at `t_start` still treats a server whose call ends exactly at `t_start` as busy. Its end is then processed as a call end at that instant, which frees the agent and triggers another dispatch. I read the description that way.

READY FOR REVIEW