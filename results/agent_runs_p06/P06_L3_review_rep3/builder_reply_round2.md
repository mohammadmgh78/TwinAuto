The model is rebuilt against the current CLAUDE.md, and the debug checks pass (21 checks plus 200 random runs). The description changed in two places, and the code now matches them.

**What changed**

1. **Selection rule** (CLAUDE.md lines 47–55). The old code had two errors:
   - Rule 1 was "W has waited ≥ 5". It is now `w + 0.5 × nS ≥ 5`, where `w` is W's wait and `nS` counts waiting Standard customers, including W.
   - Rule 2 took the **latest**-arriving Premium. It now takes the **earliest**-arriving Premium.
2. **Service times** (CLAUDE.md lines 79–84). Exponential is replaced by lognormal, with μ = mean(ln x) and σ = sqrt(mean((ln x − μ)²)).
   - New starts, and fixed-list overflow, draw unconditionally from the lognormal.
   - An in-service customer with `total = None` uses the conditional draw: `U ~ Uniform(F(e), 1)`, `total = F⁻¹(U)`, `remaining = total − e`. `F` and `F⁻¹` are `scipy.special.ndtr` and `ndtri`.
   - Fitted values: μ = 0.98872, σ = 0.46956 (4574 requirements). These give a mean of about 3.00 min and a CV of about 0.50, matching the figures in the description. That is arithmetic on the fitted parameters, not validation.

**Lines compared, no change needed.** I compared the rest of the description with the code and found no differences:
- Arrivals (line 77): Poisson per type and period, with the window rule. Unchanged.
- Processing order (lines 61–64) and starting state (line 66). Unchanged.
- Window (line 68) and outputs (lines 70–73). Unchanged.
- Interface (lines 113–139). Unchanged.

**Files changed**
- `sim/fit.py`: fits lognormal μ and σ instead of an exponential rate. It stores `service_mu` and `service_sigma`, and drops `service_rate` and `service_mean`.
- `sim/simulator.py`: lognormal draws, the conditional in-service draw, and the new selection rule.
- `sim/params.json`: regenerated from `data/` by `fit.py`.
- `tmp/test_sim.py`: rule-1 and rule-2 expectations updated, two `nS` cases added, and a check that the conditional total always exceeds the elapsed time (300 draws).

**Files read this message:** `CLAUDE.md`, `sim/simulator.py`, `sim/fit.py`, `tmp/test_sim.py`. `fit.py` also read `data/history.jsonl` when I ran it to regenerate `params.json`. The `tmp/test_sim.py` change notice matched my last write, so there was nothing to revert.

**Interpretation choices to check:**
- Starting dispatch still fills idle agents before zero-remaining departures, as in the last build.
- If `F(e)` rounds to exactly 1 (an extreme tail), the simulator sets `total = e`, so remaining is 0. The description does not cover this case.
- Rule 1 uses `nS` including W.

READY FOR REVIEW