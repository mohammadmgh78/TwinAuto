The rebuild changed only the comment in `sim/simulator.py`. The logic is untouched, and `sim/fit.py` is unchanged.

**What the change concerns:** the window time-scale clarification. The code already compares period-relative times: completion times from `today['completions']` are used as given, and depart times are period-relative. The old comment said the window "depends only on the day-clock time" of the last call end, which contradicted that. I rewrote the comment (`sim/simulator.py` lines 74-81) to state the period-relative scale, that completion times from earlier periods are used as given (possibly negative), and that the window is never reset by a period start or by `t_start`.

**Run after the change:**
- `python sim/fit.py` on `data/` ran and saved `sim/params.json`. It fits 16 Poisson rates (λ_p, calls per minute) and the lognormal parameters `service_mu` = 1.05795 and `service_sigma` = 0.52732. It used 3945 arrivals over 7200 observed minutes and 3944 service requirements.
- `simulate_period` ran once on the first recorded state in `data/history.jsonl`, with `record=True`, using `np.random.default_rng(1)` and no fixed inputs. It returned `y` = (0.2296, 0.0, 0.0, 0.0536), 20 events, and `events`, `state` (keys `next_id`, `queue`, `servers`) and `inputs` (`arrivals`, `service`) in the required format. I did not compare these outputs with the recorded values.

**Files read in this session:**
- `C:\TwinAutoRuns\P09U_L1_reviewc_rep1\builder\CLAUDE.md`
- `C:\TwinAutoRuns\P09U_L1_reviewc_rep1\builder\sim\simulator.py`
- `C:\TwinAutoRuns\P09U_L1_reviewc_rep1\builder\sim\fit.py`
- `C:\TwinAutoRuns\P09U_L1_reviewc_rep1\builder\data\history.jsonl`, read by the test script `tmp/smoke_run.py` (the first line only) and by `sim/fit.py` (all of it)
- `data/` is also read by `sim/fit.py` via the `fit` run.

READY FOR REVIEW