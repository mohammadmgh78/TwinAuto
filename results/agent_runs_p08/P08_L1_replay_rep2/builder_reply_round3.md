Rebuilt for the one change in the System description. Patience is now a separate Weibull for Premium and for Standard customers, each with its own shape and scale.

**CLAUDE.md compared rule by rule.** Only Input model 2 changed (line 91). The text now says there are "two Weibull distributions, one for Premium customers and one for Standard customers, each with its own shape and its own scale. Every Premium customer has the Premium distribution and every Standard customer has the Standard distribution." The rest matches my build, including the rule 1 threshold (line 64), which I implemented last round. Lines 33–85, 89, 93, and 107–152 are unchanged.

**What changed**
- `sim/fit.py`: patience observations carry their customer type. The censored Weibull MLE runs separately for P and for S. `params.json` now holds `patience: {"P": {...}, "S": {...}}`.
- `sim/simulator.py`: every patience draw uses the parameters for the customer's own type. This covers new arrivals and customers already waiting in `state`.
- Fitted values: P has 2,030 observations (46 exact, 1,984 censored); S has 3,229 (351 exact, 2,878 censored). The per-type shape and scale values are in `sim/params.json`.
- The service and arrival models are unchanged.

**Checks.** All debug scripts pass: `tmp/test_sim.py`, `tmp/test_random.py` (including the conditional patience survival check), and `tmp/test_rule1_threshold.py`. I updated `tmp/check_fit.py` and `tmp/test_random.py` to read the per-type patience. Kaplan–Meier against the fitted Weibull agrees closely for both types up to about 5 minutes. The tails are thin: for P at 10 minutes, KM gives 0.42 and Weibull 0.50, based on few observations at risk.

I did not compare outputs or events with the recorded history.

Files read this turn: `CLAUDE.md` (full re-read from disk). I also read and edited `sim/fit.py` and `sim/simulator.py` through scripts, edited `tmp/test_random.py` and `tmp/check_fit.py`, and regenerated `sim/params.json`. The data read was `data/history.jsonl`, via `fit` and `check_fit.py`.

READY FOR REVIEW — patience is now a separate Weibull (own shape and scale) for each of Premium and Standard customers; the other models and rules are unchanged.