I wrote the round-1 System description into the builder's instruction file. The decision maker was unavailable, so I followed their note: I chose families from the data and logged the choices.

**Logic (from `user_prompt.md`):** three agents, one queue, no abandonment, non-preemptive service. An arriving customer takes the lowest-numbered idle agent. When an agent frees up, it takes the Standard customer who has waited longest if that wait is at least 5 minutes; otherwise the Premium customer who has waited longest; otherwise the Standard customer who has waited longest. Outputs are the mean waits of Premium and Standard customers who start service in the window.

**Input models (chosen from the data):**
- **Arrivals:** independent Poisson processes per type, with a constant rate in each of the 16 half-hour periods, the same on every day. Per-period gap tests look fine. Day-to-day count variation shows nothing beyond Poisson noise.
- **Service:** lognormal, pooled over types, agents and periods. Its KS p-value is 0.97, against about 0 for exponential, gamma and Weibull. Log-parameters are stable across periods.
- **Customers already in service:** the lognormal conditioned on exceeding the elapsed time.

**My own choices, not in the documents** (logged as Medium confidence):
- Same-instant order: departures before arrivals, Premium before Standard on coincident arrivals.
- A dispatch step applied once before the first event, for start states with an idle agent and waiting customers.

**Files:**
- `builder/CLAUDE.md`: only the `## System description` section changed. I checked this against a pre-edit copy, and CRLF line endings are preserved.
- `spec/round1.md`: the description, changes, and open questions.
- `log.md` and `conversation.md`: decisions with sources and evidence, and the note that no questions were asked.
- `tmp/analyse_inputs.py` and `tmp/check2.py`: the analysis scripts.

`from_test/` is empty, so there is no validation report yet, and nothing has been tested against the simulator.

DESCRIPTION READY: round 1