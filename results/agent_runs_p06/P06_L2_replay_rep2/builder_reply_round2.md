The model is rebuilt for the updated System description, and the debug runs pass.

**Files read in this round:** `CLAUDE.md` (re-read from disk at the start of this turn). The debug scripts I ran read no data files, and `sim/fit.py` was not re-run because nothing in the input models changed.

**CLAUDE.md comparison:**
- **Changed, line 46 (rule 1 of "Agent becomes free"):** the old text had a fixed threshold of 5 minutes. The new text says "let n_S be the number of Standard customers waiting at time t (including the one who has waited longest) … If w ≥ 5 − 0.5 × n_S minutes". I updated `sim/simulator.py` to use `n_S = len(qS)` at time t, counted before the head is removed. The constants are now `STD_WAIT_BASE = 5.0` and `STD_WAIT_SLOPE = 0.5`.
- **Unchanged:** the other lines I compared were 37–45, 47–61 (rules 2–3, processing order, outputs), 65–69 (input models), 73–79 (data), and 107–124 (interface). The implementation for these is the same as before.
- **Input models:** unchanged, so `sim/params.json` is unchanged. The service-time KS fit from my last report is still poor. I did not replace the exponential family.

**Verification (debug only, on made-up states):**
- `tmp/debug_threshold.py` (new): with one S waiting and head w = 4.2, the threshold is 4.5, so P is taken. With two S waiting, the threshold is 4.0, so the S head is taken. Both pass.
- `tmp/debug_sim.py` and `tmp/debug_state.py`: outputs and state are the same as before, which is expected because the new threshold selects the same customer in those scenarios.

READY FOR REVIEW