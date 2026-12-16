Files read since my last message: `builder\CLAUDE.md` (re-read from disk at the start of this build). I also ran `sim/fit.py` on `data/history.jsonl`, and ran a KS check of the service times in that file. I did not open `data/events.csv`. The `sim/` folder was empty, so nothing from earlier code was reused.

## What changed

This is the first build, so every part of the model is new. The System description is the one I compared against, and I checked each rule and input model as I wrote it:

- **Capacity and balking:** "N < 8 … joins", "N = 8 … balks" (`simulator.py`, `_arrive`).
- **FCFS and servers:** "Server 1 starts … whenever Server 1 is idle and the queue is not empty" and "at least 5 customers are waiting" for Server 2 (`_apply_start_rules`, Server 1 first, then Server 2 with the post-Server-1 queue length).
- **Event order:** departures S1 before S2, then arrivals in order (`run`).
- **Window start:** start rules are applied before events at `t_start` (`run`).
- **Outputs:** y1 is NaN when nothing departs; y2 is Server 2's busy time over the window; n_balk counts balks in the window.
- **Input models:** Poisson arrivals with one rate per period, and lognormal service with the MLE parameters.

## Files

- `sim/fit.py`: `fit(data_dir)` gives `lambda_p = arrivals_p / (15 days × 30)`, where arrivals include balkers. It also gives `mu` and `sigma` as the mean and standard deviation of log service times across all periods and both servers. Running it writes `sim/params.json`: 15 days, 4471 service times, mu = 0.30548, sigma = 0.55227.
- `sim/simulator.py`: `simulate_period(...)` with the interface from the description, including `record=True` for `events` and `state`.
- `sim/params.json`: parameters loaded once at import.
- `tmp/test_sim.py`: debug checks on made-up inputs only.

## Choices I made

- **Conditional remaining service:** I draw the conditioned requirement from the survival form, W uniform on (0, 1−F(e)], with Z = Φ⁻¹(1−W). This is the same distribution as drawing U uniformly from (F(e), 1), but it avoids rounding error when F(e) is near 1.
- **Draw order:** simulated arrivals are drawn first, then in-service remaining times, then service requirements as customers start.
- **Fixed service:** a fixed value is used for any customer who starts at or after `t_start`. Customers already in service keep their supplied total, or get a conditional draw if the total is missing.

## Checks

- **Hand-worked example:** arrivals at 1–10 min, all services 100 min. The simulator gives S1 start of customer 0 at t=1, S2 start of customer 1 at t=6, and balks of customers 8 and 9 at t=9 and t=10, as expected.
- **Window handover:** for 5 random made-up inputs, splitting the window at t=14.7 and handing off the end state gives exactly the same event log as the unsplit run, and the Server 2 busy time adds up.
- **Smoke run:** 16 periods with simulated inputs run without error.
- **Input check (not an output check):** a KS test of log service times against Normal(mu, sigma) gives D = 0.0149, p = 0.27. The lognormal family fits the recorded service times.

I did not compare simulator outputs with the history, as CLAUDE.md requires.

READY FOR REVIEW — first version of `sim/fit.py`, `sim/simulator.py` and `sim/params.json` built from the System description.