I re-read `CLAUDE.md` from disk and updated the completion rule. The rest of the model already matched the description.

**What changed**
- **Lines 59–63 (completion rule):** Case C is now a deterministic test. Let nS be the number of Standard customers waiting, counting S*. Take S* if w + 0.5 × nS ≥ 5, otherwise take P*. The code is `return s_idx if w + 0.5 * n_s >= 5 else p_idx`.
- **Line 63:** "No random draw is made in any case." The Case C uniform draw and the p(w) table are gone. The `_p_take_standard` helper is deleted.
- **Input model 5 (the choice draws):** no longer in the description, so there is nothing for it to implement.

**Unchanged, checked against the current text:**
- Lines 44–46 (event order), 50–52 (arrival rule), 66–67 (waiting times at completion time; completion rule runs at every completion), 72–74 (outputs).
- Lines 78–80 (Poisson arrivals and their fit), 82–84 (lognormal service, fit and draw), 86 (in-service conditional draw), 88 (fixed service and draws once the list runs out).
- Lines 117–141 (interface and record format).

The fit code and `sim/params.json` are unchanged, so I did not refit.

**Debug checks** (`tmp/debug_sim4.py`, made-up inputs):
- Boundaries of w + 0.5·nS ≥ 5 all give the right choice: (w=4.6, nS=1) → S; (w=4.0, nS=1) → P; (w=3.0, nS=4) → S; (w=3.0, nS=3) → P; (w=5.0, nS=1) → S; (w=0.1, nS=1) → P.
- Case A takes S and Case B takes P.
- The RNG call counter shows no draws in these runs (the service list is fixed, so there are no service draws either).
- Full simulated periods from an empty state run, and events stay in time order.

**Choices I made:**
- nS counts every waiting Standard customer, including S*, at the moment of the completion, before the chosen customer is removed. That is how I read "counting S*, before the chosen customer is removed".

READY FOR REVIEW

Files read since my last message: `builder/CLAUDE.md` (from disk this round); `builder/sim/simulator.py` (read in two parts, then checked with grep). I wrote `builder/tmp/debug_sim4.py` and ran it. `tmp/debug_sim3.py` is now stale because it tests the removed p(w) helper, and I did not rerun it.