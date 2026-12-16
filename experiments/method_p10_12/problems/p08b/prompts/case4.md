A small call centre has three agents (Agent 1, Agent 2 and Agent 3; servers 1, 2 and 3 in the data) and one waiting queue. Two types of callers call: **Premium** and **Standard** (in the data: `cls` = `P` or `S`).

- Premium and Standard callers call according to independent **Poisson processes**. The day is split into 16 half-hour periods, and each type's call rate is the same all day. Use Poisson processes with one rate per type for the whole day when you fit them.
- There is no limit on the number waiting, and waiting callers do not hang up. But a caller who calls when the queue is long **balks**: leaves at once, without joining the queue, and does not call again. A Premium caller balks if **8 or more** callers are waiting; a Standard caller balks if **5 or more** callers are waiting.
- Service is non-preemptive. Service times have the same distribution for both types and for all agents: a **lognormal** distribution. Use one lognormal distribution for all calls when you fit it.
- Whenever something happens (a caller calls or a call ends), the free agents are offered callers in the order Agent 1, Agent 2, Agent 3. So a caller who calls when an agent is free starts service at once, with the lowest-numbered free agent.
- An agent who is offered callers takes:
  1. the Standard caller who has waited longest, if that caller has waited **at least 5 minutes**;
  2. otherwise the Premium caller who has waited longest;
  3. if no Premium caller is waiting, the Standard caller who has waited longest.
