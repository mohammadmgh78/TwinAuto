The model is built in `sim/`, and it passes my hand-checked logic tests. Nothing was validated against history, as CLAUDE.md requires.

**Files read since the start of this session:** `CLAUDE.md` (full file, re-read from disk), `data/history.jsonl` (first two lines only), and the `data/` listing via Glob. `sim/fit.py` reads `data/history.jsonl` only, and I ran it once to write `sim/params.json`. I did not read `data/events.csv`.

**CLAUDE.md check:** This is the first build. `sim/` did not exist, so there was no earlier code to diff. The System description I implemented matches the version in `CLAUDE.md` as read from disk. Key lines I implemented against:
- "take the Standard customer who has waited longest" when `t - arr >= 5` (rule 1), then Premium (rule 2), then Standard (rule 3).
- "all departures at that instant... in order of agent number... Then the arrivals... Premium arrivals before Standard arrivals."
- "μ = (number of requirements) divided by (their sum)" and "exponential distribution with rate μ" for remaining service.

**What I built**
- `sim/fit.py`: `fit(data_dir)` estimates `lam_p` and `lam_s` per period (arrivals ÷ (days × 30)) and a common `mu` (count ÷ sum of service requirements).
- `sim/params.json`: fitted from `data/`. 15 days, 4,574 service requirements, μ ≈ 0.3332 /min.
- `sim/simulator.py`: `simulate_period(...)` with the required signature. It is event-driven: the next event is the earliest departure or arrival, departures come before arrivals at the same instant, and the queue rules follow the spec exactly.

**Tests (in `tmp/test_logic.py`, all passing)**
- Hand-traced scenarios cover rule 1 vs rule 2 vs rule 3, agent-order departures, and the `t_start`/`t_stop` window boundaries.
- The end state is recorded correctly, including elapsed times and filled-in totals.
- Fixed arrival ids are positions in the whole period.
- Arrivals before `t_start` are skipped.
- A 16-period chained run completes without error.

**Choices I made where the description was open. Please redirect if any are wrong:**
1. If both arrival lists are fixed, ids are positions among all arrivals of the period. If only one list is fixed, ids for all arrivals from `t_start` on are numbered 0, 1, 2… in time order.
2. Remaining service for an in-service customer with `total` = `None` is drawn at `t_start`, using agent order. It is drawn only for those customers.
3. The fixed `service` list is consumed only by customers who start service inside the window. Customers already in service at `t_start` do not consume it.
4. The caller must shift the previous period's end state by −30 minutes before chaining it into the next period, because state times are relative to the period start. My first smoke run forgot this and produced negative waits. The shifted rerun gives non-negative waits.

**Not done:** I did not check the exponential service fit or the Poisson arrival fit against the recorded inputs. That is optional under CLAUDE.md, and I left it to the validation team.

READY FOR REVIEW. Built `sim/fit.py`, `sim/simulator.py` and `sim/params.json` from the System description, with no prior code to reconcile. Logic tests in `tmp/` pass. Nothing was validated against history.