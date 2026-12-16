A small IT help desk has three agents (Agent 1, Agent 2 and Agent 3; servers 1, 2 and 3 in the data) and one waiting queue for callers.

- Callers call according to a **Poisson process**. The day is split into 16 half-hour periods, and the call rate is the same all day. Use a Poisson process with one rate for the whole day when you fit it.
- There is no limit on the number waiting, and callers do not hang up. Waiting callers are served first come, first served.
- Service is non-preemptive. Service times have the same distribution for all agents: a **lognormal** distribution. Use one lognormal distribution for all agents when you fit them.
- Agents 1 and 2 always answer the phones. Agent 3 does back-office work and helps on the phones only when the queue gets long:
  - whenever **4 or more callers are waiting**, Agent 3 (if it is not on a call) takes the caller who has waited longest;
  - after finishing a call, Agent 3 takes the caller who has waited longest, if anyone is waiting; **if nobody is waiting, Agent 3 goes back to the back office at once.**
- Whenever something happens (a caller calls or a call ends), the free agents on the phones are offered callers in the order Agent 1, Agent 2, Agent 3. So a caller who calls when an agent on the phones is free starts at once, with the lowest-numbered free agent on the phones.
