The rebuild is done. I changed one line in `sim/simulator.py` and left `sim/fit.py` alone, because the "Changes from the previous version" subsection only concerns call end and agent release.

**What changed (`sim/simulator.py`, call-end branch of the event loop):**
- Before: at a call end the server's record was kept, with `depart` set to infinity. The server still looked busy, so dispatch at that instant skipped it, and the state at `t_stop` or a later event could still show the finished caller on the agent.
- After: `busy[dep_k] = None` at the call end. The agent is free from that instant, dispatch at that instant can give it a new caller, and a finished call is never carried into a later event, the state at `t_stop`, or the next window. A call ending at or after `t_stop` is still excluded from processing and keeps its agent. Balking and dispatch rules are unchanged.

**What I did not change:** `sim/fit.py` (the change does not touch estimation), and the rest of `simulator.py`.

**Checks run, as the CLAUDE.md asks:**
- `python sim/fit.py data` ran and rewrote `sim/params.json`: `lambda_P` 0.27472, `lambda_S` 0.43764, `mu` 0.99662, `sigma` 0.52986 (15 days, 1978 Premium and 3151 Standard calls, 4858 service times).
- `simulate_period` ran once on the state of the first period in `history.jsonl`, with `record=True`, default arguments, and drawn inputs. It returned `y`, `events` (62 entries), `state` (keys `next_id`, `queue`, `servers`) and `inputs` (keys `arrivals`, `service`), in the required format. I did not compare the outputs with the recorded ones.

READY FOR REVIEW

Files read since my last message:
- `C:\TwinAutoRuns\P08B_L1_reviewc_rep2\builder\CLAUDE.md`
- `C:\TwinAutoRuns\P08B_L1_reviewc_rep2\builder\sim\simulator.py`
- `C:\TwinAutoRuns\P08B_L1_reviewc_rep2\builder\sim\fit.py`
- `sim/` folder listing (glob)
- `data/history.jsonl`: only its first line, read by the smoke-test script. `fit.py` also read all of `data/history.jsonl`.