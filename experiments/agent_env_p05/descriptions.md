<!-- INCORRECT -->
The call center has three agents (Agent 1, 2 and 3) and a single queue. There are two classes of customers, **Premium** and **Standard**.

- Customers of each class arrive at random; the arrival rates change over the day. The day is split into 16 half-hour periods and starts empty. Nobody hangs up, and there is no limit on the queue.
- Service is non-preemptive. Call durations have the same distribution for both classes: lognormal, with a mean of about 3 minutes (estimate it from the data).
- When an agent becomes free (the lowest-numbered free agent first), it takes the next customer as follows:
  1. if the longest-waiting **Standard** customer has waited at least **3 minutes**, that customer;
  2. otherwise the longest-waiting **Premium** customer;
  3. otherwise the longest-waiting Standard customer.
- The cutoff is **always 3 minutes**, every day.
