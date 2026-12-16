The per-type patience draws check out: sample means match the theoretical Weibull means (P 10.24 vs 10.29, S 4.04 vs 4.03), and conditioned draws always exceed the waited time. The earlier debug scripts still pass. The "changed on disk" notice is my own docstring edit from the same command.

**Files read since my previous message:** `CLAUDE.md` (full file, from disk), `sim/simulator.py` (lines 36–57 and 186–199). Written: `sim/fit.py`, `sim/simulator.py` (edits), `sim/params.json` (regenerated). Scripts run: `tmp/check_matching.py`, `tmp/check_patience_types.py`, `tmp/debug_rule_order.py`, `tmp/debug_split.py`, `tmp/debug_sim.py`.

**What changed**

The only changed section of CLAUDE.md is the Patience input model (line 88). It now reads: "a Weibull distribution for each type: one Weibull distribution for Premium customers and a separate Weibull distribution for Standard customers, each with its own parameters, fitted to the customers of that type… When fitting, a customer who hung up has an exact patience (equal to its wait); a customer who started service or was still waiting at the end of the day has a patience known only to exceed its observed wait, and must be treated as right-censored."

Changes made:
1. **`sim/fit.py`**: patience is fitted separately for P and S, by censored maximum likelihood. Hang-ups are exact. Started-service customers are censored at their wait. Customers still waiting at day end are now included, censored at (480 − arrival) minutes into the day. I previously excluded them. To find them I match each start or hang-up to an arrival by its implied arrival time (time − wait) within each day. Every exit matched an arrival, and only 2 customers were still waiting at day end.
2. **`sim/simulator.py`**: patience draws (unconditional at call, and conditional on waited time for queued customers) now use the customer's type's Weibull, `prm["patience"][cls]`. Queue entries use their own class.
3. **`sim/params.json`** is regenerated, with `patience` now keyed by type.

Unchanged: arrival rates, the lognormal service fit, the choice rules, event order, outputs and interface. I quoted lines 64–67, 75, 79–82, 86–87, 89 and 133–150 against my code and found no other differences.

**New patience parameters**
- Premium: shape 2.454, scale 11.60 min (46 exact, 1,088 censored).
- Standard: shape 2.470, scale 4.537 min (351 exact, 1,356 censored).

Caveat: Premium has only 46 exact hang-ups, so its scale is weakly identified and dominated by censored data. The old pooled fit gave shape 1.94, scale 6.78 min. I did not run a goodness-of-fit test on patience; the service fit is unchanged (KS p = 0.99 against the fitted lognormal).

READY FOR REVIEW