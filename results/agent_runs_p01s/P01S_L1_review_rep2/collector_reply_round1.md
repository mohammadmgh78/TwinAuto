Round 1 is written. The builder's System description is in place, and I checked that only that section changed.

**What I wrote (main decisions)**

- **Logic:** Server 1 takes the head of the queue whenever it is free. Server 2 starts only when at least 5 customers are waiting, and is checked only when it completes a service or a customer joins. Arrivals balk when 8 are in the system, counting the queue plus busy servers. Each day starts empty and the state carries across the 16 periods.
- **Arrivals:** Poisson, with a separate constant rate per period, the same on every day. Dispersion of the period counts is near 1, and arrival times within each period look uniform.
- **Service:** lognormal, one distribution shared by all periods and both servers. Among the candidates I compared, lognormal had the lowest AIC, and the period dependence test was not significant (Kruskal p = 0.54).
- **Customers already in service at a window start:** the remaining time is drawn from the lognormal conditioned on exceeding the elapsed service.

**Decisions I made where the documents were silent**

- The order of events at the same instant: completions first (Server 1, then Server 2), then arrivals one at a time.
- The Server 2 threshold counts only waiting customers, not those in service.

The decision maker was unavailable, so I did not ask questions. Under the standing note I took these choices and recorded them in `conversation.md`. The open questions are listed in `spec/round1.md`.

**Limits**

- I did not check the server or balking logic against `events.csv`, because CLAUDE.md forbids reconstructing logic from the event log. The first validation report will be the first real test of that logic.
- The input families come from the data analysis in `tmp/analyse_inputs.py`. I did not check the model's outputs.

Files written: `spec/round1.md` (the description copy, changes, open questions), `log.md`, `conversation.md`, and `tmp/analyse_inputs.py`.

DESCRIPTION READY: round 1