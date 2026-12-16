Round 2 is done. The validation report found one real error, and I've fixed it in the builder's System description.

**Change made**

- **Server 2 threshold: 5 → 3 waiting customers.** The queue length counted before the start includes the customer Server 2 takes. The report reproduces all 240 recorded periods with threshold 3. Its evidence is clear, and the cited event checks out in `events.csv`: at t = 3.419411 on day 1, period 3, Server 2 starts customer 2 with customers 2 and 3 already waiting.
- I followed the report under the decision maker's standing note. The decision is recorded in `conversation.md`, and the evidence in `log.md`.

**Unchanged**

- The rest of the logic: the Server 1 rule, the check triggers, the same-instant order, and the output definitions. The report confirms these reproduce the data.
- All input models: Poisson arrivals with a rate per period, and a lognormal service distribution shared by all periods and servers.

**Not covered by the data**

- The conditional lognormal draw for a customer already in service with `total` = None is not exercised by the data. The report says the code matches the description, so I did not change it.

**Open questions (for the decision maker, when available)** are in `spec/round2.md`. The same-instant ordering is still my choice. The report says the builder's code reproduces the real data with it.

Files: builder's `## System description` updated (threshold lines only, verified against `spec/round2.md`), `spec/round2.md`, and entries in `log.md` and `conversation.md`.

DESCRIPTION READY: round 2