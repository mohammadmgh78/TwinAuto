The model is built in `sim/` and the debug checks pass. I did not validate it against the history.

**Files read since my last message:** `CLAUDE.md` (from disk, in full), and `data/history.jsonl` (first two lines, to confirm the format). `sim/fit.py` also reads all of `data/history.jsonl` when it runs. I ran `wc -l` on `data/events.csv` but did not read its contents. The `tmp/` debug script reads nothing from `data/`.

**CLAUDE.md check:** `sim/` was empty, so there was no existing code to reconcile. I built everything from the System description. I compared the description rule by rule, including: capacity 8 and balking when N = 8; FCFS queue; the Server 1 start rule (any time a server is idle and someone is waiting); the Server 2 start rule (idle and at least 5 waiting); the event ordering (departures first, Server 1 then Server 2, then arrivals); and the input models (Poisson arrivals per period index, exponential service with one rate).

**What I built**

- `sim/fit.py`: `fit(data_dir)` returns `arrival_rates` (16 values, λ_p = arrivals incl. balks / (30 × history periods with index p)) and `service_rate` (μ = count of service values / their sum). It also returns a few counts for transparency. Running it wrote `sim/params.json`.
  - Fitted values: μ = 0.6343 per minute (mean service about 1.58 min). λ_p runs from 0.271 (period 15) to 1.142 (period 11) per minute.
- `sim/simulator.py`: `simulate_period(...)` with the required signature. It is an event loop that always picks the earliest event, with departures ahead of arrivals at equal times. The start rules run after every processed event, Server 1 first. Simulated arrivals are drawn lazily from the supplied `rng`. The returned `events` and `state` follow the formats in the description.
- `tmp/debug_sim.py`: debug checks on made-up inputs. They confirm time ordering, the capacity limit, balking only when full, that Server 2 starts only with at least 5 waiting, that the end state matches the in-system count, and that a zero-length window gives NaN.

**Choices I made where the description was silent**

- An in-service customer whose recorded total would make it depart before `t_start` is clamped to depart at `t_start`. The description does not cover this inconsistent case.
- If a fixed service value of exactly 0 starts a customer at the same instant as an arrival, its departure is processed after that arrival rather than before it. The description's ordering would put it first. Exponential draws are never 0, so this only matters for a 0 in the fixed list.
- If a period index has no history or μ has no data, `params.json` holds `null` and the simulator raises an error rather than guessing.

**Not done:** I did not compare any simulated output with the history or the event log, per the CLAUDE.md rules. The validation team will test the model against the history.

READY FOR REVIEW