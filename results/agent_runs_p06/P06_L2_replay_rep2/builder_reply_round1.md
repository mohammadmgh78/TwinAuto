The model is built in `sim/` and is ready for review. I did not validate it against the history.

**Files read since my last message:** `CLAUDE.md` (re-read from disk), `data/history.jsonl` (first two lines, plus the fit and input-check scripts, which read the whole file). I listed `data/events.csv` by name only and did not open it. Nothing outside the builder folder was touched.

**CLAUDE.md comparison:** There was no existing `sim/` to diff against (the glob found none), so this is the first build. I implemented these lines as written:
- Logic: "the customer starts service at time t on the lowest-numbered idle agent"; the three-rule "Agent becomes free" block with `t − arrival ≥ 5`; "Departures … in increasing order of agent number … before the next departure"; "If two customers arrive at the same instant, the Premium customer is processed first."
- Input models: Poisson arrivals with 16 per-period rates (count / (days × 30)); one exponential service rate, MLE = n / Σs = 0.3332 per minute from 4574 requirements over 15 days; remaining service for `total = None` drawn from the same exponential.

**What I built:**
- `sim/fit.py`: `fit(data_dir)` reads only `history.jsonl`. Running it wrote `sim/params.json`.
- `sim/simulator.py`: `simulate_period(...)` as specified, loading `params.json` once at import. It records events and end state when `record=True`.
- `tmp/debug_sim.py`, `tmp/debug_state.py`: hand-traced scenarios on made-up states. These cover both branches of the freed-agent rules, arrival tie-breaking, the window boundaries at `t_start`/`t_stop`, and state output with `total = None`. All matched my hand traces.

**Input check (`tmp/check_inputs.py`, inputs only, no model outputs):**
- Service times vs Exp(0.3332): KS D = 0.294, p ≈ 0. **The exponential family fits the recorded service times poorly.** I did not replace it, per the rules.
- Arrivals vs per-period exponential gaps: mostly consistent. The lowest p-values are Premium periods 0 (p = 0.027) and 2 (p = 0.050), and Standard period 0 (p = 0.004) and 2 (p = 0.036). With 32 tests, a few low values are expected; Standard period 0 is the weakest.

**Choices where the description was silent (for you to redirect):**
1. If only one arrival type is fixed, the other is simulated: all arrivals from `t_start` on are numbered 0, 1, 2… in merged time order. If both are fixed, ids are the position in the whole-period merged list.
2. Simulated arrivals are drawn to the end of the period (30), but only those before `t_stop` are processed.
3. A zero-length service at an instant is handled by re-scanning, so it is processed next in agent-number order.
4. If `total − elapsed < 0` in the state input, the customer departs at `t_start`.
5. An arrival finding an idle agent starts immediately even if the state has a non-empty queue. This can only arise from a hand-made state; I followed the literal rule.

READY FOR REVIEW