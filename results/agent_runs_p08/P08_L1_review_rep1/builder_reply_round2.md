The System description changed in two places, and I've updated the model to match. I re-read `CLAUDE.md` from disk and compared it with the previous copy, rule by rule and input model by input model. Nothing else differs.

**Files read since my last message:** `CLAUDE.md` (re-read from disk), and `data/history.jsonl` (read by `sim/fit.py` when it refitted). I edited `sim/fit.py`, `sim/simulator.py` and `tmp/test_sim.py`, and regenerated `sim/params.json`.

**What changed**
1. **Agent-free rule, rule 1 threshold.** Line 44 now reads "if that customer has waited at least 2 minutes at this instant … a wait of exactly 2 minutes qualifies". It was 5 minutes. Changed in `simulator.py` (`_STD_PRIORITY_WAIT = 2.0`) and in the debug replay in `tmp/test_sim.py`.
2. **Patience.** Line 65 now reads "Premium and Standard customers have separate Weibull distributions, each with its own shape and scale; fit one pair per type." It was one shared Weibull.
   - `fit.py` now fits a censored Weibull per type. Hang-ups are exact; customers who started service after wait w are censored at w.
   - `simulator.py` draws each arrival's patience, and the patience of a customer already waiting at the start, from its own type's Weibull.

**Fitted patience (per type)**
- Premium: shape 2.45, scale 11.60
- Standard: shape 2.47, scale 4.54

**Unchanged.** Lines 35–59 (logic), 63 (calls), 67 (service), and the interface (lines 88–128) match the earlier copy. The arrival rates and lognormal service parameters were not affected by the change, so I did not refit them. The `params.json` values for those are the same as before.

**Checks.** `tmp/test_sim.py` passes. It covers the conditional Weibull draw, a 200-period replay of the stated rules (now including the 2-minute threshold), and a split-run consistency check. I did not compare outputs or events with the recorded history.

READY FOR REVIEW