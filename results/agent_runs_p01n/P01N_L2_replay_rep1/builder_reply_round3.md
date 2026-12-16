The model now uses the gamma service distribution in the System description. I re-read CLAUDE.md from disk and compared it rule by rule with the build.

**What changed**

- **Service requirements** (`sim/fit.py`). The fitter now estimates a gamma shape k and scale θ with location fixed at 0, replacing the exponential rate μ. Closed form: θ = mean/k, and k solves ln k − ψ(k) = ln(mean) − mean(ln x) by root-finding. The fitted values in `sim/params.json` are k = 3.4962 and θ = 0.45094, so the mean kθ = 1.5766 min. That matches the sample mean of the 4,471 service values.
- **New service draws** (`sim/simulator.py`). Customers who start in the window use `rng.gamma(k, θ)`. If the fixed service list is given, it still takes precedence until it runs out.
- **Customers in service at t_start with no given total** (`sim/simulator.py`). The full requirement T is now drawn from the gamma distribution restricted to T > e. The method is inverse-distribution sampling: T = F⁻¹(1 − u·S(e)) with u ~ U(0,1]. If S(e) underflows, it falls back to rejection sampling. The customer departs at t_start + (T − e), and the recorded total is T. The old version used e plus an exponential draw.
- **Server 2 rule.** Unchanged. The current line 51 still reads "at least 3 customers are waiting in the line at that moment, counting a customer who has just joined the line", which matches the build.

**Compared and unchanged.** Lines 37–47 (entities, capacity 8, FCFS, balking), 50 (Server 1 rule), 53–59 (service and departure, simulated window, input state, ids), 62–66 (outputs and returned state), 70 (Poisson arrivals with 16 rates, unchanged), 76 (fixed service list), 78 (random numbers), and 117–132 (interface).

**Checks**

- `python tmp/debug_sim.py` passes on made-up inputs. The in-service customer with no given total departs after t_start, at a time consistent with T > e.
- Input check (allowed by CLAUDE.md): a Kolmogorov–Smirnov test of the 4,471 recorded service values against the fitted gamma gives D = 0.0274 and p = 0.0024. The gamma family fits poorly at the 5% level. I have not replaced it, as the System description requires. The validation team should weigh this.

**Files read this turn:** `CLAUDE.md` (from disk, in full); `sim/fit.py` and `sim/simulator.py` (read before editing). I also read the `service` values in `data/history.jsonl` through a short inline script, for the fit and the KS check above. I did not read `data/events.csv`.

READY FOR REVIEW