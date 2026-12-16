The model is rebuilt to the current CLAUDE.md, which differs from my previous build in three places. I re-read CLAUDE.md from disk before comparing.

**Files read since my last message:** `CLAUDE.md` (full read from disk), `sim/fit.py`, `sim/simulator.py`. The debug test file `tmp/test_sim_debug.py` also changed on disk; I used the current content as shown.

**What changed**

1. **Server 2 threshold: 5 → 3.** CLAUDE.md line 55: "at least 3 customers are waiting in the queue". Line 57: "even if the number waiting falls below 3 afterwards". I changed `S2_MIN_WAITING` to 3.
2. **Service family: exponential → lognormal.** CLAUDE.md line 85: "Family: lognormal. A service requirement S satisfies ln(S) ~ Normal(m, s²)". Line 86: "m = mean of ln(S), and s = standard deviation of ln(S) with divisor n". Line 87: "S = exp(m + s·Z)".
   - `sim/fit.py` now returns `lognormal_m` and `lognormal_s` instead of `service_rate`.
   - The simulator draws `exp(m + s·Z)` at each service start.
   - Fitted values: m ≈ 0.30548, s ≈ 0.55227 (n = 4,471 service observations).
3. **In-service customers with no requirement given.** CLAUDE.md lines 88–90 specify the draw from the lognormal conditioned on exceeding `e`: u ~ Uniform(F(e), 1), requirement = F⁻¹(u), and unconditional when e = 0. I implemented this with `scipy.special.ndtr` and `ndtri`. The old Exp(μ) draw is gone.

**Compared and unchanged**

- Arrivals, line 79–81: non-homogeneous Poisson, piecewise-constant rate, Exp interval restarted at period boundaries. Unchanged.
- Capacity and balking, lines 37–50: unchanged.
- Server 1 rule, line 54; the once-per-event checks, lines 56 and 61–67: unchanged.
- Outputs, lines 71–73, and the Interface section: unchanged.

**Tests (debug only, made-up inputs)**

- The hand-traced case passes. With threshold 3 Server 2 starts the customer at t=4, and the expected events and `y2 = 26/30` are updated to match.
- Splitting a run at t=14 and resuming from the recorded state reproduces the whole run's events.
- 50 random runs keep the system within 8 and keep the end state consistent.
- The in-service conditional draw gives requirements always above the elapsed time, across 2,000 seeds.

I did not validate the model against the history, and I did not check the lognormal fit against the recorded service times. The validation team will do that.

READY FOR REVIEW