The model is built in `sim/`, fitted to `data/history.jsonl`, and passes my debug checks on made-up inputs. Nothing has been validated against history.

**Files read since my last message:** `CLAUDE.md` (re-read from disk at the start of this build). I also listed `data/history.jsonl` and `data/events.csv` but did not open them. `sim/fit.py` reads `history.jsonl` when run; I did not read `events.csv`.

**CLAUDE.md check:** `sim/` did not exist, so everything is new. The System description on disk matches the copy I had, and I built from it. Key lines I implemented from:
- Capacity: "At most 7 customers can be in the system… If the count is 7, the arrival balks"
- Server 2: "It starts a customer only if it is idle **and at least 5 customers are waiting**… removes the customer at the **back**"
- Same-instant order: "Departures at time `t`, Server 1 first and then Server 2… Arrivals at time `t`, one at a time in order of customer id"
- Input models: Poisson arrivals with per-period `λ_p`; lognormal service with rules (a)–(d).

**What I built**
- `sim/fit.py`: `fit(data_dir)` returns `{'lambda': [16 rates], 'mu', 'sigma'}`. `λ_p` is balked-inclusive arrivals in period `p` divided by (distinct days × 30). `μ` and `σ` are the mean and population std of `ln(s)` over the `service` lists. Running `python sim/fit.py data sim/params.json` writes the parameters.
- `sim/simulator.py`: `simulate_period(...)` with the required signature, `record=True` output, and only `params.json` loaded at import.
- `sim/params.json` (fitted on `data/`): `mu = 0.30548`, `sigma = 0.55227`, `lambda` ranging from 0.27 to 1.14 arrivals/min across the 16 periods.

**Debug checks (`tmp/smoke.py`, made-up inputs only)**
- Replaying my own events confirmed: no admission with 7 in system, no S2 start with fewer than 5 waiting, and departures match the server's customer.
- Fixed arrivals before `t_start` are skipped, and arrivals at or after `t_stop` are dropped.
- A zero-remaining service departs at `t_start`.
- A conditioned in-service customer gets `total > elapsed`, and `elapsed` in the output state is reported as specified.
- The overflow case starts customer 4 on Server 2 only when the 5th waiting customer joins.
- All checks passed.

**Choices I made where the description was silent**
- RNG order: conditioning draws for initial customers (Server 1, then Server 2), then simulated arrivals, then service draws in start order.
- I process the initial state as given and do not enforce server rules on it. If the initial state has an idle Server 1 with customers waiting, nothing starts until an event occurs.
- Zero-length services are not expected (lognormal is positive). If one occurred, the same-instant handling is approximate.

**Not done:** I did not check the fitted lognormal or Poisson rates against the recorded inputs. That check is allowed, but I skipped it to keep this round to the build.

READY FOR REVIEW