The collector changed one line since my last build, and I've updated the model to match.

**Files read since my previous message:** `CLAUDE.md` (re-read from disk). I also edited `sim/simulator.py` and `tmp/test_sim.py`, and ran `tmp/test_sim.py` and `tmp/check_inputs.py`. I did not open `data/events.csv` or any other data file in this round.

**Rule-by-rule comparison with the model**

The only difference is in the choosing rules, line 48:

- Old: "If S\* exists and has waited at least 5 minutes at time t, that is, t minus its arrival time is at least 5, the agent takes S\*."
- New (line 48 of `CLAUDE.md`): "let nS be the number of Standard customers waiting at time t, including S\*. If S\* exists and (t minus the arrival time of S\*) plus 0.5 × nS is at least 5, the agent takes S\*."

Changes made:

- `sim/simulator.py`: added `NS_WEIGHT = 0.5`. `choose()` now counts the waiting Standard customers, which includes S\*, and takes S\* when `(t − arr(S\*)) + 0.5 × nS ≥ 5`.

Everything else matches the current description, and no other code changed:

- Entities and arrivals: lines 37–43 (lowest-numbered idle agent, otherwise join the queue in arrival order).
- Service: line 45.
- Rules 2 and 3: lines 49–50.
- Rule timing: line 54.
- Same-instant order: lines 56–60 (completions by agent number, then arrivals with Premium first).
- Outputs: lines 62–66.
- Input models 1–3: lines 70–83, including the Poisson rate fit, the lognormal (μ, σ) fit, and the residual-service method. `fit.py` and `params.json` are unchanged because no input model changed.
- Data and interface: lines 87–140, including the fixed-input and id rules, the `events`/`state` record format, and the rule that the simulator must not read files at call time.

**Tests:** I added Test 7 to `tmp/test_sim.py` to exercise the new term:

- With nS = 1 and S\* waiting 4 minutes, the value is 4.5 < 5, so a Premium is served first.
- With nS = 2, the value is 4 + 1 = 5 ≥ 5, so S\* is served first.

All tests pass, including the earlier rule tests, the 200-seed invariant run, and the residual-service smoke test. These are debug checks on made-up inputs only, not validation against the history.

READY FOR REVIEW

Summary: one rule changed (rule 1 now includes `+ 0.5 × nS`). `sim/simulator.py` was updated accordingly, and the test was added. Nothing else in the description changed.