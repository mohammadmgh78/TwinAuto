The model is rebuilt to the current `CLAUDE.md`. Agent 3's idle state, the 10-minute return rule and the per-agent service distributions are now implemented. The tests I ran are in `tmp/` and check the simulator's own behaviour. I did not compare outputs or events with the recorded history.

**What changed from my last build** (checked rule by rule against the new `CLAUDE.md` on disk):
- **Agent 3 states** (lines 39, 46, 56): Agent 3 can now be back office, serving, or idle on the phones. Finishing a call with an empty queue makes it idle at that time, not back office.
- **R1 step 1** (line 50): an idle Agent 3 takes an arriving caller when Agents 1 and 2 are both busy. Those callers wait 0 and don't join the queue.
- **R1 step 2** (line 51): the join check now requires Agent 3 to be off the phones, so an idle Agent 3 does nothing.
- **R3** (lines 60–62, new): Agent 3 returns to the back office at completion time + 10 if it hasn't taken a caller. Within an instant, the return is processed after arrivals (line 46).
- **Service times** (lines 76–79): two lognormal pairs, one for Agents 1 and 2 and one for Agent 3. The conditional remaining-service draw uses the serving agent's pair.
- **Order of processing** (line 46): completions, then arrivals, then the R3 return at each instant.

**Files and parameters:**
- `sim/fit.py` fits the arrival rates per period, plus `(mu12, sigma12)` pooled over Agents 1 and 2 and `(mu3, sigma3)` for Agent 3.
- `sim/params.json` now has `service_mu12` = 0.9914, `service_sigma12` = 0.4861 (3,374 calls), `service_mu3` = 1.6899, `service_sigma3` = 0.4796 (511 calls).
- `sim/simulator.py` implements the event loop with the rules above.

**Input-model checks** (recorded inputs only, no replacement): Agents 1–2 KS D = 0.010, p = 0.87. Agent 3 KS D = 0.029, p = 0.77. Both lognormal fits are adequate.

**Choices I made where the description is silent:**
- **Idle at a given state.** `state['servers']` can't show idleness, so the simulator derives it from `today`. Agent 3 is idle at `t_start` if it isn't serving and its last completion is at most 10 minutes earlier (`t_start − t_c ≤ 10`). I used `≤` because the return happens after arrivals at that instant, so an arrival at exactly `t_c + 10` still finds Agent 3 idle. If `today` is missing, I treat Agent 3 as back office.
- **Return not recorded.** R3 is not one of the three event types in the interface, so the return doesn't appear in `events`. The end-of-window state shows Agent 3 as `None`, the same as the back office, because that is the state format the interface defines.
- **Clamp.** A given state with `total − elapsed < 0` completes at `t_start`. The spec doesn't cover this.

**Tests run** (in `tmp/`):
- `test_sim.py`: the earlier deterministic trace and the given-state, window-split, and random-state checks all still pass.
- `test_r3.py` (new) covers: an idle Agent 3 taking an arrival; return at 12 after no arrivals; an arrival at exactly 12 taken before the return; a later join after the return; and idle and back-office detection from a given state.

READY FOR REVIEW

**Files read since my last message:** `CLAUDE.md` (from disk); `data/history.jsonl` (read by `sim/fit.py` and by the KS check in `tmp/`); `sim/params.json` (read by the KS check). I wrote `sim/fit.py`, `sim/simulator.py`, `tmp/test_sim.py`, `tmp/test_r3.py` and `tmp/check_inputs.py` in this round.