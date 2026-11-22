<!-- CORRECT -->
The call center has three agents (Agent 1, 2 and 3) and a single queue. There are two classes of customers, **Premium** and **Standard**.

- Customers of each class arrive at random; the arrival rates change over the day. The day is split into 16 half-hour periods and starts empty. Nobody hangs up, and there is no limit on the queue.
- Service is non-preemptive. Call durations have the same distribution for both classes: lognormal, with a mean of about 3 minutes (estimate it from the data).
- When an agent becomes free (the lowest-numbered free agent first), it takes the next customer as follows:
  1. if the longest-waiting **Standard** customer has waited at least the **current threshold**, that customer;
  2. otherwise the longest-waiting **Premium** customer;
  3. otherwise the longest-waiting Standard customer.
- **Current threshold** = θ − 0.5 × (number of Standard customers waiting at that moment), but never below 1 minute.
- **θ** is set by the supervisor each morning and stays fixed for the whole day. It is uniformly distributed between 3 and 7 minutes, independently from day to day, and it is **not recorded** anywhere in the data.
<!-- VAGUE -->
The call center has three agents (Agent 1, 2 and 3) and a single queue. There are two classes of customers, **Premium** and **Standard**.

- Customers of each class arrive at random; the arrival rates change over the day. The day is split into 16 half-hour periods and starts empty. Nobody hangs up, and there is no limit on the queue.
- Service is non-preemptive. Call durations vary, typically around 3 minutes.
- Premium customers generally go first, but Standard customers aren't left waiting too long.
<!-- INCORRECT -->
The call center has three agents (Agent 1, 2 and 3) and a single queue. There are two classes of customers, **Premium** and **Standard**.

- Customers of each class arrive at random; the arrival rates change over the day. The day is split into 16 half-hour periods and starts empty. Nobody hangs up, and there is no limit on the queue.
- Service is non-preemptive. Call durations are **exponential with a mean of 3 minutes**, for both classes.
- Premium customers always have **strict priority**: an agent takes a Standard customer only when no Premium customer is waiting. Within each class, customers are served first come, first served. When several agents are free, the lowest-numbered one takes the call.
