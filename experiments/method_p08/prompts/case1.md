A small call centre has three agents (Agent 1, Agent 2 and Agent 3) and one waiting queue. Two types of customers call: **Premium** and **Standard**.

- Premium and Standard customers call according to independent **Poisson processes**. The day is split into 16 half-hour periods; each type has its own call rate in each period. Use Poisson processes with a separate rate per type and period when you fit them.
- There is no limit on the number waiting. A waiting customer hangs up when they run out of patience. Each customer's patience (how long they are willing to wait) is drawn when they call, and has a **Weibull** distribution, **the same for Premium and Standard customers**. Use one Weibull distribution for both types when you fit it. A customer who hangs up leaves and does not call again.
- Service is non-preemptive. Service times have the same distribution for both types and for all agents: a **lognormal** distribution. Use a lognormal distribution when you fit them.
- A customer who calls when an agent is free starts service at once, with the lowest-numbered free agent.
- When an agent becomes free and customers are waiting, the agent takes:
  1. the Standard customer who has waited longest, if that customer has waited **at least 5 minutes**;
  2. otherwise the Premium customer who has waited longest;
  3. if no Premium customer is waiting, the Standard customer who has waited longest.
