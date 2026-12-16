The model now follows the revised System description. I re-read `CLAUDE.md` from disk and compared it line by line with the previous build. Three rules changed and I updated the model for each. The arrival rules, same-instant ordering, windows, outputs and interface did not change.

**Files read since my last message:** `CLAUDE.md` (from disk), `sim/simulator.py` and `sim/fit.py` (before editing). The scripts also read `data/history.jsonl` (recorded service times and arrival counts, for fitting and the input check) and `sim/params.json` (smoke tests and the input check).

**What changed**

1. **Standard override, `CLAUDE.md` line 56.** Previously: `t − arr(S*) ≥ 5`. Now: `(t − arr(S*)) + N_S/2 ≥ 5`, where N_S counts Standard customers in the queue at that moment, S* included. The code is in `take_from_queue`.
2. **Service requirements, lines 90–91.** Previously exponential(μ). Now lognormal(m, s). `fit` gives m = mean of ln x = 0.98872 and s = sample SD of ln x = 0.46962, from the 4,574 requirements. The sample SD uses ddof = 1, which is my reading of "sample standard deviation". `params.json` no longer has `mu`; it has `m`, `s` and `service_dist`.
3. **Remaining service, line 93.** Previously exponential, memoryless. Now the requirement X is drawn from the lognormal conditioned on X > e, and the remaining time is X − e. I used an exact sampler (Robert 1995 exponential-proposal rejection for the normal tail, plain rejection when the tail is wide). The in-service customer's `total` is set to X.

Fixed-service values, new service draws and the fixed-history interface all work as before.

**Checks (made-up inputs only, `tmp/smoke.py` and `tmp/smoke2.py`)**
- The earlier hand-derived case still gives y = (4.0, 2.8333), and the window case from t = 10 still gives (8.0, 8.5).
- Override: with N_S = 3, S* at (t − arr) = 4 is taken first (4 + 1.5 = 5.5). With N_S = 1, Premium is taken first (4 + 0.5 = 4.5).
- Conditioned draws exceed e, and their mean matches the exact E[X | X > e] to within about 0.5% for e from 0.01 to 25.
- An in-service customer with unknown requirement keeps its elapsed time at the stop instant.

**Input check (not validation):** KS of recorded service times against the fitted lognormal gives D = 0.0072, p = 0.97. The earlier exponential fit was poor (D = 0.294), so the lognormal is a much better match.

**Choices I made where the description was open**
- The override count N_S is taken from the queue at the moment the agent frees.
- `params.json` carries `service_dist` as a label; the simulator only reads `m` and `s`.

READY FOR REVIEW — rebuilt for the revised System description: `sim/simulator.py`, `sim/fit.py`, `sim/params.json`.