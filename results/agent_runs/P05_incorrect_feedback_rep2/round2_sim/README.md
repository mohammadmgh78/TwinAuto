# Call-center simulation model

`fit.py` estimates the parameters (`python sim/fit.py` writes `sim/params.json`).
`simulator.py` simulates one 30-minute period: `simulate_period(state, period, fixed, rng, params=None)`.

## Where the data contradict the manager's description

| Description | Evidence from data/history.jsonl | Model |
|---|---|---|
| Nobody hangs up | 646 of 4423 arrivals (15%) never start service and are not in a later queue | Standard customers hang up after Exp(mean 1 min) patience. With prob. 0.85 they call back after Exp(mean 3 min), keeping their original arrival time. Customers who are away still appear in `state['queue']`. Premium customers never hang up: a Premium customer was never served ahead of an older Premium customer. |
| Single-queue rule always applied | Snapshots show Standard customers served ahead of older Standard customers, Premium customers served while a Standard customer who had waited ≥3 min was listed, and an agent idle while a Standard customer was listed | These are explained by Standard customers being away (hung up, waiting to call back). The dispatch rule itself is as described, with a 3-minute cutoff. |
| 3 agents all day | Agent 2 is idle at minutes 180 and 210 on every day, even with a long queue. Period-5 and period-7 outputs fit only a break of [150, 210) | Agent 2 starts no new call during minutes [150, 210) and finishes any call in progress at 150. |
| Service lognormal, mean ≈3 for both classes | Periods where nobody waited: log-mean 1.00, so the mean is ≈3 min. Calls of customers who waited ≥3 min are about 1.67× longer (step at 3 min, both classes) | Two lognormals: (mu0, sig0) if the wait was <3 min, (mu1, sig1) if it was ≥3 min. |
| Arrivals | Per-period counts have dispersion ≈1 | Poisson, rate per class and half-hour period |
