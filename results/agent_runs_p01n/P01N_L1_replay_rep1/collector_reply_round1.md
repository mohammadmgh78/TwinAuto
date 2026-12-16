Round 1 is done. The System description is written into the builder's `CLAUDE.md`, and the rest of that file is unchanged (line endings kept, and I read the file back to confirm).

**Logic, taken from `user_prompt.md`:**
- Capacity is 8 for both servers together. An arrival that finds 8 in the system balks and has no effect.
- One first-come-first-served queue. Server 1 starts the front customer whenever it is idle and the queue is non-empty.
- Server 2 starts only when it is idle and at least 5 customers are waiting (customers in service are not counted). Once started, service is non-preemptive.

**Choices the documents didn't settle:**
- **Same-instant order:** departures first (Server 1 before Server 2), then arrivals; Server 1's rule is applied before Server 2's test. Ties are measure-zero except at a window start, so this is mainly for determinism.
- **Server 2 test timing:** applied after every event and at window start. Under the stated rules this is equivalent to checking only when Server 2 frees or a customer joins, since Server 2 is idle only while the queue is at most 4.

**Input models, chosen from the recorded arrival and service times (documents name no family):**
- **Arrivals:** non-homogeneous Poisson with one rate per half-hour period (16 rates), balked customers included. Per-period tests on the arrival times were consistent with this; the weakest was period 14 (exponential gaps, p = 0.08).
- **Service:** one lognormal (location zero) for both servers, all periods and days. It fits better than exponential, Weibull or gamma (KS p = 0.27 against 0.002 for gamma). Kruskal-Wallis shows no period or day effect (p = 0.54 and 0.85).
- **Remaining service** for a customer already in service: drawn from the lognormal conditioned on exceeding the elapsed time.

**Files:**
- `spec/round1.md`: the description, changes, and open questions.
- `log.md`: each decision with its source and confidence.
- `conversation.md`: the decision maker was unavailable, so no questions were asked. Their note says to choose from the data and log it.
- `tmp/`: the analysis scripts. They use only arrival and service values, not the event log.

There is no validation report yet, so nothing has been tested. Everything above is unverified until round 1 comes back.

DESCRIPTION READY: round 1