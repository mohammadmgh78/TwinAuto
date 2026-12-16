I re-read `CLAUDE.md` from disk and compared it with the copy I built from. Two things changed, and I've updated the model to match.

**Rule compared (line 46).** The earlier rule took S* outright whenever S* had waited at least 2 minutes. The new rule says: "if at least one Premium customer is waiting, the agent takes S* with probability p, and otherwise takes the longest-waiting Premium customer." The draw is independent each time the rule applies.
- `sim/simulator.py`, `agent_becomes_free`: when S* qualifies and no Premium waits, the agent takes S*. When a Premium waits, one draw `rng.random() < p_std` picks S*, otherwise the longest-waiting Premium.
- Rule 2 (line 47) and the rest of the logic are unchanged.

**Input model 4 (line 70): new constant p.** The Standard-choice probability is one constant for all periods and agents.
- `sim/fit.py` gets `_fit_standard_choice`, which fits p from `history.jsonl` only. It rebuilds each period's waiting queue from the state, arrivals, starts and hang-ups, in the processing order the spec gives. A decision counts when a Premium and a Standard customer are waiting and S* has waited at least 2 minutes. p is the share of those decisions that took a Standard customer.
- Result: p = 0.787 (362 Standard out of 460 decisions). It is saved in `sim/params.json` as `standard_choice_prob`.
- The first version left 1,207 records unmatched. The cause was wait-0 starts, whose rounded times sorted before their arrivals. I fixed this by matching wait-0 starts to the arrival list. Now all records match.

**Unchanged.** I compared the other lines of the description with the model. The arrival rates (line 64), per-type patience (line 66), lognormal service (line 68) and the interface all match. The patience and service fits are unchanged, and the refit reproduces them.

**Checks (`tmp/test_sim.py`, all pass).**
- The Standard-choice frequency in a constructed decision is 0.789 against p = 0.787.
- The rule replay now accepts either branch when rule 1 applies with a Premium waiting. It still rejects other choices.
- The Weibull conditional draw and the split-run consistency checks still pass.

I did not compare outputs or events with the recorded history.

**Files read since my last message:** `CLAUDE.md` (re-read from disk), `sim/simulator.py`, `sim/fit.py`, `tmp/test_sim.py` (partial), and `data/history.jsonl` (via `sim/fit.py` and the one-off script `tmp/diag_match.py`, which I created to diagnose the matching). I did not read `data/events.csv`.

READY FOR REVIEW