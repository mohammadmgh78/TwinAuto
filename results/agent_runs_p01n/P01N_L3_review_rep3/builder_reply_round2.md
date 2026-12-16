I re-read `CLAUDE.md` from disk and compared it with the model rule by rule. Five things had changed, and I updated the model for each.

**What changed**

1. **Queue capacity (line 37, 39, 50).** Was "at most 6 customers in the system", now "queue holds at most 6 waiting customers … Customers in service do not count against the 6". The code now balks when `len(queue) >= 6`.
2. **Server 2 threshold (line 45).** Was "at least 5 customers are waiting", now "at least 3". Now `R2_THRESHOLD = 3`.
3. **Service distribution (line 64).** Was exponential with rate μ, now lognormal `S = exp(M + σZ)`. Service draws use `rng.standard_normal()`. `sim/params.json` now holds `M` and `sigma` instead of `mu`.
4. **Fit (line 64).** `M` is the mean of `ln(s)`, and `σ` is the population SD (divided by count). Applied in `sim/fit.py`. Refit on `data/`: M ≈ 0.3055, σ ≈ 0.5523, from 4,471 service values over 15 days.
5. **Remaining service for `total=None` (line 66).** Was a memoryless exponential draw. Now `U ~ Uniform(F(e), 1)` and `total = F⁻¹(U)`, with `F` the fitted lognormal CDF. This is conditional on exceeding `e`. For `e=0` it is unconditional. A check of 20,000 draws each at e = 0, 0.5, 2 and 5 found no draw at or below `e`.

**Checked and unchanged:** R1 (line 43), the processing order (lines 47–52), the output definitions (lines 54–58), the Poisson arrival model and λ_p fit (line 62), the interface and `record` contents (lines 96–122), and the `fixed` handling (lines 111–114).

**Verification (debug only, not validation):** `tmp/smoke2.py` on made-up inputs. Customer 1 starts on Server 2 at 1.2, when the third customer is waiting. Balks start at 1.7, when six are waiting. The recorded state and `n_balk` are consistent with those events. I did not compare any output with `data/`.

**Notes**
- My earlier zero-service-time convention still applies. A departure at an instant is processed before arrivals at that instant.
- I did not run fit diagnostics against the recorded service times. The lognormal fit is unchecked and is for the validation team to assess.

**Files read this round:** `CLAUDE.md` (from disk). The fit script read `data/history.jsonl` for the `arrivals` and `service` fields only. I did not open `data/events.csv`.

**Files written:** `sim/fit.py`, `sim/simulator.py`, `sim/params.json` (regenerated), `tmp/smoke2.py`.

READY FOR REVIEW — the model now follows the updated System description: queue cap 6 waiting, R2 threshold 3, lognormal service fitted as (M, σ), and conditional lognormal remaining-service draws.