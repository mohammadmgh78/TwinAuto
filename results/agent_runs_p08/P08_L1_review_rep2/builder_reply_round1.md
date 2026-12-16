The model is built, and I've written `sim/fit.py`, `sim/simulator.py` and `sim/params.json`. It is ready for review.

READY FOR REVIEW

**CLAUDE.md check:** I re-read CLAUDE.md from disk. There was no existing `sim/` folder, so there was nothing to diff. Everything below is built from the current System description.

**Files read since my previous message:** `CLAUDE.md`, `data/history.jsonl` (read for fitting), and `sim/params.json` (read for the KS check). I did not open `data/events.csv`, and I did not compare any simulator output with recorded `y` values or recorded events.

**What I built**

- **`sim/fit.py`**: `fit(data_dir)` uses only `history.jsonl`.
  - Arrivals: one rate per type and period, equal to arrivals divided by total observed minutes (15 days × 30 min).
  - Patience: Weibull MLE with right-censoring. Hang-ups give exact patience. Customers who started service after a wait `w > 0` give patience `> w`. Customers still waiting at day end give patience `> 480 − arrival`. Customers served with wait 0 are dropped, as they carry no information. All 2,841 history outcomes matched a logged arrival, with no unmatched outcomes.
  - Service: lognormal MLE on all service requirements.
- **`sim/simulator.py`**: `simulate_period` with the required signature and outputs.
  - Logic follows the System description: the three queue rules, hang-ups, departures in agent order, then arrivals, and Premium-before-Standard ties.
  - Conditional draws use the memoryless property for Weibull and an inverse survival function for lognormal.
  - Parameters load once from `sim/params.json` at import. No `data/` access at call time.
- **Fitted parameters** (`sim/params.json`): Weibull shape 1.937, scale 6.779 min. Lognormal log-mean 0.980, log-sd 0.481.

**Checks I ran (in `tmp/smoke.py`, on made-up inputs only)**

- Hand-worked case: at t=10 the Standard customer that has waited 8 min is taken ahead of a Premium customer. Resulting y1 = 4.5 and y2 = 2.67, both as worked out by hand.
- 300 random full-period runs: time order holds, each agent holds one customer at a time, and departures match starts.
- Split runs (t 0–15, then 15–30) run cleanly, with state handed over correctly.
- Fit check: a KS test of the service times against the fitted lognormal gives p = 0.99, so the family fits. I did not check the Weibull patience directly, because patience is only partly observed.

**Choices I made where the description was silent**

1. When both arrival lists are fixed, ids are the position in the whole period. When any list is simulated, ids count from `t_start`. The spec is ambiguous about the mixed case, so I chose this.
2. Patience index for simulated arrivals is the count of that type's earlier arrivals in the period. It comes from `today` when no list is fixed.
3. A zero-length service or patience would make an event fall at the same instant as the one just processed. The loop handles it on the next pass, so the Premium/Standard ordering at that instant may not follow rule order exactly. This should not arise with the fitted lognormal and Weibull, which are always positive.
4. `today` is accepted but not used, because no rule in the description depends on earlier history.