A small call centre has three agents (Agent 1, Agent 2 and Agent 3) and one waiting queue. Two types of customers call: **Premium** and **Standard**.

- Premium and Standard customers call at random, independently of each other; the call rates of both types change over the day. The day is split into 16 half-hour periods.
- There is no limit on the number waiting, and nobody hangs up.
- Service is non-preemptive. Service times have the same distribution for both types and for all agents: an **exponential** distribution. Use an exponential distribution when you fit them.
- A customer who calls when an agent is free starts service at once, with the lowest-numbered free agent.
- When an agent becomes free and customers are waiting, the agent takes:
  1. the Standard customer who has waited longest, if that customer has waited **at least 5 minutes**;
  2. otherwise the Premium customer who **called most recently**;
  3. if no Premium customer is waiting, the Standard customer who has waited longest.
