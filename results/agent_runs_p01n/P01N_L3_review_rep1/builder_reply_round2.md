I re-read `CLAUDE.md` from disk and compared it with the model. Four things had changed, and I've updated the model to match. Nothing else differed.

**What changed in `sim/`:**
1. **Capacity (line 37, 39):** now 8 in system (6 waiting plus 2 in service). A customer balks when the count is 8 or more. Previously 6.
2. **Rule 2 (line 45):** Server 2 starts when 3 or more customers are waiting, the front one included. Previously 5.
3. **Service family (line 71):** now lognormal. `fit.py` estimates `m` as the mean of the logs and `s` as their standard deviation with divisor n, pooled over both servers and all periods. The simulator draws each new service from `rng.lognormal(m, s)`. Previously an exponential with rate `μ`.
4. **In-service customers at `t_start` (line 73):** when the total is not given, the total is drawn from the lognormal conditioned on exceeding the elapsed time `e`. The code computes `F(e)`, draws `u` uniformly on `(F(e), 1)`, and sets the total to `F⁻¹(u)`. It does not use an exponential draw. Previously exponential.

Unchanged and checked: arrivals (Poisson with per-period rates, line 69), the completion-before-arrival order (lines 52–56), Rule 1 and the check points (lines 44, 48–50), the window start and outputs (lines 58–65), and the recording format and `ids` (lines 113–127).

**Parameters (`sim/params.json`):** the arrival rates are unchanged. The service parameters are now `service_m = 0.30548` and `service_s = 0.55227`. The `service_rate` key is gone.

**Checks I ran (debug only, no comparison with history outputs):**
- Balking and Rule 2: 10 arrivals with 8 in capacity give 2 balks, and Server 2 starts at 3 waiting, as expected.
- Tie at the same instant: with 8 in system just before a completion, the arrival joins after the completion frees a place. With no completion, it balks.
- Split versus single run: identical event lists and additive `y2`.
- Conditioned in-service draws: 0 of 8000 totals were at or below the elapsed time.
- Input checks: arrival gaps vs Exp(1) give KS p = 0.009, the same small deviation as before. Service times vs the lognormal give KS p = 0.27, which fits acceptably.

**Files read in this session:** `CLAUDE.md` (from disk), `sim/simulator.py`, `sim/fit.py`, `tmp/debug_sim.py`, `tmp/check_inputs.py`. Scripts also read `data/history.jsonl`. I did not read `data/events.csv`. I also ran `tmp/smoke.py`, which I did not re-read.

READY FOR REVIEW — the model now matches the updated System description: capacity 8, Rule 2 at 3 waiting, lognormal service with the conditioned in-service draw.