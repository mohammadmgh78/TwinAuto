**Round 1 is written, but the service-time family conflicts with the data and needs your decision.** The documents say exponential. The recorded service times do not fit that: the coefficient of variation is 0.58 (an exponential has 1.0), and a gamma with shape about 3.5 fits much better. Following the standing note and the CLAUDE.md rule, I kept the documented exponential. Nothing else has been decided on this point.

**What I wrote into the builder's System description**
- **Logic:** capacity 6 with balking, non-preemptive first-come-first-served queue, Server 1 takes the front customer whenever it is free, Server 2 starts only when at least 5 are waiting. The check runs when Server 2 becomes idle and when a customer joins the queue while Server 2 is idle. Output definitions for `y1`, `y2` and `n_balk` are included.
- **Arrivals:** Poisson with one constant rate per half-hour period, the same on every day. The documents say only that arrivals are random and vary over the day. Within-period arrival times look uniform and the rescaled interarrival CV is about 1.0.
- **Service:** exponential with one rate for both servers, across all periods. The mean is flat across periods (1.51–1.70 min). A customer already in service at `t_start` gets a fresh exponential remaining time.

**Decisions I made that the documents don't settle**
- At equal instants, departures are processed before arrivals. After each event, the Server 1 rule is applied before the Server 2 rule. Ties are rare with continuous times, but this matters for fixed arrivals and for events at `t_start`.
- Balked customers are counted in the arrival process.

**Open for you**
1. **Service family.** Keep exponential as documented, or switch to a gamma/Erlang family with fitted shape. Evidence: 4,471 service times, mean 1.58, CV 0.58, skewness 1.76, KS p ≈ 1e-242 against an exponential. Scripts are in `tmp/`.
2. The same-instant ordering above.

**Files**
- Builder `CLAUDE.md`: only the System description section changed. The lines outside it are identical to the original.
- `spec/round1.md`: copy of the description, changes, and open questions. It matches the builder file exactly.
- `log.md` and `conversation.md`: each decision with its source and evidence.

DESCRIPTION READY: round 1