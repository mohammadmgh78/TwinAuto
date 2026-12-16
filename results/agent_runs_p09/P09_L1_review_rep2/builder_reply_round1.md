Files read since my previous message: `CLAUDE.md` (re-read from disk as the build requires), the builder folder listing, `data/history.jsonl` (first line, then in full via `tmp/check_fits.py` for the fit checks), and `sim/params.json`, which I wrote and read back through the simulator. I also created the scratch files `tmp/test_sim.py`, `tmp/dbg_split.py` and `tmp/check_fits.py`.

## Built: `sim/` (no prior model existed, so this is a first build)

There was no `sim/` folder, so every rule in the System description was implemented from scratch. I did not compare against any earlier code. I re-read `CLAUDE.md` and implemented it section by section:

- **Logic:** Rule 1(a) (Agents 1, then 2, take a free slot), 1(b) (queue join, Agent 3 pulls the head when the queue reaches 4 and it is in the back office), 2(a) and 2(b) (completions, with Agent 3 returning to the back office only when nobody waits), 3 (FCFS), 4 (non-preemptive), 5 (completions before arrivals at the same instant, agents in number order), 6 (waits). Agent 3 is treated as in the back office exactly when `servers[2]` is `None`, which is consistent with the rule that Agent 3 is never free on the phones.
- **Inputs:** Poisson arrivals with per-period rate `λ_p`, drawn from `t_start` on when not fixed. Lognormal service via `rng.lognormal`. For calls in service with `total = None`, the remaining time is drawn from the lognormal conditioned on `X > e`, using `rng` and the upper-tail form of the conditional distribution.
- **Outputs and record:** `y1` to `y4` are computed over `[t_start, t_stop)`. `events` and the end `state` are recorded, with `total` filled in for every call in service.
- **Fit:** `sim/fit.py` estimates `λ_p` as arrivals divided by observed minutes (30 per record). It estimates `μ` and `σ` by maximum likelihood (ddof 0) over all log service times. It reads only `history.jsonl`. Running it wrote `sim/params.json`: `μ = 1.0832`, `σ = 0.5396`, `n = 3885`.

## Checks I ran (debugging only, not validation)

- A hand-worked scenario gave the expected starts, Agent 3 pull, departures and `y` values.
- Splitting a run at `t = 15` and continuing from the end state reproduced the full run's events and end state exactly.
- A state with `total = None` runs and records a total for every server.
- The conditional remaining-time draw matches the analytic conditional CDF at several points.
- I did not compare `y1` to `y4` or events against the recorded data.

## Fit observations (not changed)

- Lognormal: KS p = 0.16 for `ln(service)` against the fitted normal, so it fits adequately.
- Poisson arrivals: the index of dispersion of per-period daily counts is mostly near 1. Periods 7, 9 and 10 run a little high (1.5 to 1.6), which is plausible with only 15 days.

## Notes

- `today` is accepted but not used, because no rule depends on earlier history in the day.
- If a period has no records, its rate is set to 0.

READY FOR REVIEW: first build of `sim/fit.py`, `sim/simulator.py` and `sim/params.json`, implementing the System description as read from disk.