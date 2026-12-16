I've changed one line of the model to match the new description: the number waiting that lets Server 2 start a customer dropped from 5 to 3. Nothing else in the System description changed.

**Files I read since my last message:** `CLAUDE.md` (the System description section, read again from disk).

**Comparison with what `sim/` implements:**

| Item | Description now | Model before | Action |
|---|---|---|---|
| Capacity / balking | at most 8 in system; balk when 8 present, counted after same-instant departures | same | no change |
| Queue | one FCFS queue, non-preemptive, nobody leaves once admitted | same | no change |
| Server 1 | "starts serving the front customer whenever it is idle and the queue is not empty" | same | no change |
| **Server 2 threshold** | "only if it is idle and **at least 3 customers are waiting** … when the check is triggered by a customer joining, that customer is counted" | at least 5 waiting | **changed `S2_THRESHOLD` from 5 to 3** in `sim/simulator.py` |
| Server 2 check moments | only after a Server 2 departure and after an admitted customer joins; one customer per check | same | no change |
| Same-instant order | departures (Server 1 then Server 2), then arrivals one by one; Server 1's rule before Server 2's | same | no change |
| Zero service | "departs at t" | same | no change |
| Arrivals | one Poisson rate per period, 16 rates, from counts ÷ (days × 30) | same | no change |
| Service | lognormal, two parameters, maximum-likelihood fit to all service times | same | no change |
| Remaining service | lognormal conditional on S > e | same | no change |

The new wording that the joining customer is counted already matched the code. After an admitted arrival joins and Server 1 has had its chance, the count includes that customer. Because the input models didn't change, `sim/params.json` stays as it was.

**Debug check (made-up states):** Server 1 busy with 2 waiting. An arrival brings the queue to 3 and Server 2 starts the front customer. When Server 2 later finishes with 3 still waiting, it starts the next one. Both matched the new rule.

READY FOR REVIEW
Changed the Server 2 threshold from 5 to 3 waiting customers in `sim/simulator.py`. All other logic and input models were unchanged.