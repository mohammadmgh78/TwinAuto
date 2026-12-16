The collector changed the System description, and I rebuilt the simulator to match. I read `CLAUDE.md` from disk and `sim/simulator.py`. The rest of `sim/` (`fit.py`, `params.json`) needed no change.

**What changed (three server-logic differences, all in `sim/simulator.py`):**

1. **Server 2 threshold.** The description now says "at least 3 customers waiting" (line 55). The code had 5. Now `S2_THRESHOLD = 3`.
2. **Server 2 takes the front customer.** The description now says Server 2 takes "the customer at the front of the queue … the same customer Server 1 would take next" (line 55), and "Both servers take the customer at the front" (line 50). The code had Server 2 taking the back (`queue.pop()`). Now it uses `popleft()`.
3. **Count timing.** The description says the waiting count is taken "after Server 1 has taken its customer at that instant". The code already applies the Server 1 rule before the Server 2 test, so this needed no change.

**Compared and unchanged:** capacity of 8 and balking (lines 39, 45–46); Server 1 FIFO and non-preemption (54, 57); the two Server 2 test moments (56); event ordering (61–63); service draws and departure times (67–68); outputs y1, y2, n_balk (72–74); the input models and interface (78–83, 110–138).

**Verification (`tmp/test_sim.py`, all pass):** I re-derived the expected traces by hand under the new rules:
- A full-system scenario: Server 2 starts on the third waiting customer, balks start at the eighth customer, y2 = 27/30.
- A Server 2 scenario: its completion finds only 2 waiting and does not start, then a join with 3 waiting starts it.
- The remaining checks (in-progress customer, zero remaining service, random-input invariants) are unchanged and pass.

**Refit:** `sim/fit.py` regenerated `sim/params.json`. The values are unchanged, since the change is in server logic only. Input-model checks (recorded inputs only, `tmp/check_inputs.py`): service lognormal KS p = 0.27, which fits well; rate-scaled arrival gaps vs Exp(1) p = 0.009, a mild misfit that I have not replaced, as the rules require.

**Judgement call (unchanged from before):** Server 1's rule is applied after every arrival, including balks, which is the literal reading of "after each departure or arrival".

READY FOR REVIEW — Server 2 now starts at ≥3 waiting, taking the front customer (was ≥5, back). Other logic and input models are unchanged.

Files read this turn: `CLAUDE.md`, `sim/simulator.py`. Scripts I ran also read `data/history.jsonl` (`sim/fit.py`, `tmp/check_inputs.py`) and `sim/params.json`, and `tmp/test_sim.py` was run.