I've written the round 1 System description into the builder's `CLAUDE.md`. I read the file back: only the `## System description` section changed. You weren't available, so I asked no questions. Where the documents say nothing, I chose what the data support and logged each choice (`log.md`, `conversation.md`).

**Logic (from `user_prompt.md`, as you wrote it)**
- Two servers share one first-come-first-served queue, and a server never stops a customer once it has started.
- At most 8 customers can be in the system. A customer who arrives when it is full leaves for good (balks).
- Server 1 takes the next waiting customer whenever it is free.
- Server 2 starts a customer only if at least 5 are waiting. It checks this only when it becomes free or when a customer joins the queue.

**Choices I made where the documents are silent**
- "Waiting" counts only customers in the queue, not those being served.
- When several things happen at the same moment, departures are handled first (Server 1, then Server 2), then arrivals.
- Server 1's rule is applied before Server 2's. So when a customer arrives and Server 1 is free, Server 1 takes them before Server 2 counts the queue.
- Server 2 does not check its rule when Server 1 finishes a customer, which is the literal reading of your document.
- An arriving customer is counted against the limit of 8 after any departures at the same moment.

**Input models (chosen from the recorded data)**
- **Arrivals:** random (Poisson) arrivals with a separate rate for each of the 16 half-hour periods, the same every day. Arrivals vary from day to day about as much as this model predicts, and within a period they are spread evenly.
- **Service times:** a lognormal distribution, the same for both servers and for every period and day.
  - It fits clearly better than the alternatives I tried (gamma, Weibull, exponential, normal).
  - The data show no difference between the servers or across periods and days, which matches your statement that both servers have the same service-time distribution.
- **Customers already in service at the start of a window:** their remaining service time is drawn from the same lognormal, given the time they have already been served.

**Open point to watch:** Server 2 started 24% of all services (1,071 of 4,471), which seems a lot for an overflow agent that waits for 5 in the queue. I'm not allowed to work out the rule from the event log myself, so the logic check in the first validation report will show whether the threshold of 5 is still current.

Files: `spec/round1.md`, `log.md`, `conversation.md`, scripts in `tmp/`.

DESCRIPTION READY: round 1