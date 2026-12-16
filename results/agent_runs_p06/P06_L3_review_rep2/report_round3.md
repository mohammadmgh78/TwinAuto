# Validation report, round 3

Checked: `description/round3.md`, `submission/round3/sim/` (simulator.py, fit.py, params.json), `model_log/round3.csv`, against `data/events.csv` and `data/history.jsonl` (days 1–15). Scratch scripts are in `tmp/`.

## Problems found

### 1. The Case C choice is not a random draw from p(w); the real rule is deterministic and depends on the number of waiting Standard customers

- **Simulator and description:** when both types are waiting, the freed agent draws U and takes S* if U < p(w), where p(w) is the table of the Standard customer's wait w alone (`simulator.py`, `_p_take_standard()` and `choose()`; `description/round3.md`, completion rule Case C and table).
- **Real system:** the choice is fixed by the wait of S* and the number of Standard customers waiting. Take S* if

  **w + 0.5 × nS ≥ 5 minutes**

  where w = t − (arrival time of S*) and nS = the number of waiting Standard customers at the completion instant, counting S* (before the chosen customer is removed). Otherwise take the earliest-arrived Premium customer. Equivalently, S* is taken when the Standard queue has 1 customer and w ≥ 4.5; 2 customers and w ≥ 4.0; 3 customers and w ≥ 3.5; 4 customers and w ≥ 3.0; 5 customers and w ≥ 2.5; 6 customers and w ≥ 2.0.
- **Evidence:**
  - The rule takes S* in exactly the 435 real Case C decisions where a Standard customer was taken, and takes the Premium in the other 656, so it matches **1091 of 1091** Case C decisions in `events.csv`. No other rule of the form `w + c·nS ≥ T` (c from 0.30 to 0.80, T from 4.5 to 5.5, steps of 0.01) matches all of them; c = 0.5 and T = 5.0 is the only point on that grid that does. Using nP or nS + nP in place of nS does not do better than 1013 of 1091.
  - The table in round 3 is not the right form. At a fixed wait the Standard-taken rate depends on nS. For example, for w in [3.50, 3.75): nS = 1 or 2 gives 0% Standard (6 and 19 decisions); nS = 3, 4 or 5 gives 100% (21, 12 and 5 decisions). For w in [4.00, 4.25) the rate is 0% at nS = 1 and 100% at nS ≥ 2. A probability that depends on w alone cannot produce these 0% and 100% cells, which is why the round-3 errors remain even though the table fits the wait bins.
  - The round-3 simulator's event log differs from `events.csv` in 52 of 240 periods, and its `y1`/`y2` differ from `history.jsonl` in the same 52 periods. Over 20 random seeds, the mean absolute difference of its period means from the history is 0.052 minutes for y1 and 0.035 for y2. These errors come from the wrong probabilities, not from randomness alone.
  - I checked this rule in a scratch copy of the round-3 simulator (not sent to the builder): with the Case C line replaced by the rule above and everything else unchanged, the event logs match `events.csv` exactly in all 240 periods, and `y1`/`y2` match `history.jsonl` exactly in all 240 periods.
- **Rule should be:** replace the random draw with the deterministic test above. Remove the table p(w) and the one-uniform-draw-per-Case-C rule. Case A (no Premium waiting: take S*) and Case B (no Standard waiting: take the earliest-arrived Premium) stay as they are. The scratch check shows these are correct.
- **Note on my round-2 report:** I wrote that no recorded feature separates the Case C choices beyond the wait. That was wrong. I tested features one at a time against a single cut, not the wait together with the number of Standard customers, which is what separates them.

## What I checked

- **Case A and Case B:** when no Premium is waiting, the Standard customer taken is S* (earliest arrival; 872 of 872 in round 1, unchanged). When no Standard is waiting, the earliest-arrived Premium is taken (861 of 861 Premium-versus-Premium decisions in round 2). Both are consistent with the deterministic-rule check above, which reproduces every event.
- **Premium and Standard arrivals:** unchanged from round 1 and still correct (per-period totals match the history exactly; no within-period trend).
- **Service model:** `fit.py` is unchanged from round 2. m = 0.98872 and s = 0.46956 match my maximum-likelihood fit (0.9887, 0.4696). The lognormal draws are correct (round 2).
- **Event mechanics:** completions before arrivals at the same instant, lowest-numbered free agent for arrivals, and no double-booked agent in 480 free runs.
- **Window splitting:** with one generator shared across the two windows, running each period as `[0, 15)` then `[15, 30)` from the returned state reproduces the full run in all 240 periods. (A harness that reseeds the generator for each window differs, but that comes from the harness, not the simulator.)
- **Outputs:** `history.jsonl` `y1`/`y2` equal the mean waits recomputed from `events.csv` in all 240 periods.

VERDICT: PROBLEMS FOUND
