The rebuild is done. The only System description change was the freeing rule's threshold, and the model now follows it.

**Files read since my last message:** `CLAUDE.md` (from disk, this round). I also edited `sim/simulator.py` and `tmp/debug_sim.py`, which I wrote earlier in this session, and re-ran `tmp/debug_sim.py`.

**Comparison with the System description**
- Line 48, rule 1: **changed.** Previously the Standard check was a fixed wait of at least 5 minutes. Now n_S is the number of Standard customers waiting at time t, and the threshold is `5 − 0.5 × n_S`. The model now counts all waiting Standard customers and uses that threshold in `_select_from_queue`. Thresholds are 4.5, 4.0, 3.5, 3.0, 2.5 for n_S = 1…5. The check is `>=`.
- Line 54: **changed,** to refer to the rule 1 threshold. The `>=` comparison and "nothing happens while all agents are busy" are unchanged.
- Lines 47, 49–50, 52–53, 56–62 (freeing rule rules 2–3, empty queue, processing order, outputs), 66–68 (arrival and service inputs), and 70 (conditional draw): unchanged from my implementation.

**Input models:** unchanged. Rates and the lognormal fit don't depend on the threshold, so `sim/params.json` stays as it was.

**Debug checks:** all 26 `tmp/debug_sim.py` checks pass. The new ones cover the threshold: a wait of exactly 4.5 with n_S = 1 goes to Standard; 4.4 goes to Premium; with n_S = 3, a wait of 3.5 goes to Standard and 3.4 to Premium.

**Files changed:** `sim/simulator.py` (rule 1 only), `tmp/debug_sim.py` (threshold tests replace the old fixed-5 test).

READY FOR REVIEW — rule 1 now uses the n_S-dependent threshold `5 − 0.5 × n_S`; no other changes.