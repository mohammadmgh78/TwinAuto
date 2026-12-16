# Review of round 6

## Problems found

### 1. Standard callers who are already waiting at a period start get the wrong patience distribution when they have waited less than 2 minutes (`model/sim/simulator.py`, lines 154–160)

**What the model does.** Round 6 gives each Standard caller a patience `T`, drawn uniformly on [2, 5] minutes when the caller joins the queue (line 197). Rule 2 serves the longest-waiting Standard caller once its wait reaches its patience. For callers already waiting at the start of a period, the model draws the patience again. Its code (lines 156–160) is:
- if the caller has already waited `w0 ≥ 5`, `T = w0` (correct: rule 2 applies at once);
- otherwise `T = w0 + U·(5 − w0)`, uniform on [w0, 5].

**What the input model says.** The patience is uniform on [2, 5], so the patience of a caller who has waited `w0` and has not yet been served is uniform on (max(w0, 2), 5]. For `w0 < 2` this is uniform on [2, 5], not on [w0, 5]. For `2 ≤ w0 < 5` the code is right.

**Evidence and effect.** This is a logic error on reading the code; I have not measured its effect. The error only matters for Standard callers waiting less than 2 minutes at a period boundary, and these are common: for such a caller the code gives a probability (2 − w0)/(5 − w0) of a patience below 2 minutes, which the input model says is impossible. For example, a caller with `w0 = 1` gets `T < 2` with probability 1/4 in the code, and with probability 0 under the input model. Those callers are served too early, which shortens Standard waits. The round-6 Standard tail is 16.3% against 17.9% real, so the effect is not large in these results, but it is a deviation from the stated model.

**What the rule should be.** For a Standard caller waiting at `t_start` with wait `w0`: if `w0 ≥ 5`, `T = w0`; if `2 ≤ w0 < 5`, `T ~ U[w0, 5]`; if `w0 < 2`, `T ~ U[2, 5]`. Equivalently, draw `T ~ U[2, 5]` and keep it if `T > w0`, otherwise redraw. Then rerun and check the Standard tail again.

### 2. The patience model is not estimated from the data and the script cannot reproduce it (`model/sim/fit.py`, `simulator.py` lines 15–16, `params.json`)

**What the code does.** The patience range `_PATIENCE_A = 2.0` and `_PATIENCE_B = 5.0` is hard-coded in `simulator.py`, not in `params.json`. `fit.py` still reads `data/history.jsonl`, which is not in `data/` (it has `events.csv` and `outputs.csv` only), so the script cannot be run on the data as given. The service and arrival values in `params.json` (`mu = 0.99662`, `sigma = 0.52986`, the per-period rates) are the same as in rounds 1 and 5, so the round-6 change did not re-fit them.

**What the data show.** Ten real choices I could read from `events.csv` in round 5 are consistent with a per-caller patience in [2, 5]. Standard callers passed over: S209 at 3.05 min (day 1, 315.22), S210 at 3.58 (day 4, 311.33), S212 at 3.91 (day 4, 314.52) and 4.34 (day 4, 314.95), S230 at 2.05 (day 1, 334.17). Standard callers served: S213 at 4.08 (day 1, 318.37), S227 at 2.80 (day 4, 324.36), S228 at 3.09 (day 4, 325.58), S233 at 2.77 (day 4, 327.13), S238 at 2.35 (day 4, 330.78). These are consistent with per-caller thresholds (for example, S212 has a patience above 4.34 and is served at 5.26, which is ≥ 5). They do not establish the range [2, 5] or the uniform shape. The range is an assumption of the input model, and the data have not been used to estimate it.

**What the rule should be.** Estimate the patience distribution from the real data: for each real Standard start, the wait at start gives an upper bound on the patience, and each Standard caller passed over at wait `w` gives a lower bound. Put the estimated range or distribution in `params.json`, and make `fit.py` read `events.csv` (as in rounds 4 and 5), with the script and its output recorded together.

## What I checked

- **Totals**: model starts 48,671 over 150 run-days (324.5 per day; real 324.0). Model calls (arrivals plus balks) 51,158 (341 per day; real 342.1). Standard balks 2,444 (16.3 per day; real 17.7). Premium balks 26 (0.17 per day; real 0.27). These match the real totals within Poisson noise.
- **Premium tail**: model period rows with `y1` ≥ 3 min: 262 of 2,400 (10.9%); real 32 of 240 (13.3%). The difference is within sampling noise for the real 240 rows (about 26 expected against 32 observed; p ≈ 0.2).
- **Standard tail**: model `y2` ≥ 3 min: 390 of 2,400 (16.3%); real 43 of 240 (17.9%). Within noise (about 39 expected against 43 observed).
- **Blank outputs**: 6 period rows with a blank `y1` or `y3`, which are periods with no Premium calls. This is expected from Poisson with these rates.
- **Patience as a rule**: the round-6 rule (serve the longest-waiting Standard caller once its wait reaches its own patience; otherwise Premium) is consistent with all ten real choices listed in problem 2. Round 5's random rule and round 4's fixed threshold were not.
- **Not checked**: (a) when two Standard callers are waiting with different patiences, the model applies rule 2 only to the longest-waiting Standard caller S*; the input model does not say what happens when S* has not reached its patience but a shorter-waiting Standard caller has. The collector should state this; I did not find evidence in the data to decide it. (b) Period-by-period agreement of `y1`–`y4` for all 2,400 rows. (c) The distribution of patience (only its consistency with the ten cases).

VERDICT: PROBLEMS FOUND
