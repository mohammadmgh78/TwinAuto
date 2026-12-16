A small help desk has two agents, Server 1 and Server 2, and a single first-come-first-served queue.

- Customers arrive at random; the arrival rate changes over the day. The day is split into 16 half-hour periods.
- At most **6 customers** can be in the system (waiting plus being served). A customer who arrives when 6 are in the system leaves immediately (balks) and does not return.
- Service is non-preemptive. Service times have the same distribution for both servers: an **exponential** distribution. Use an exponential distribution when you fit them.
- **Server 1** takes the next waiting customer whenever it is free.
- **Server 2** is an overflow agent: it starts serving a customer **only if at least 5 customers are waiting at that moment**. This is checked when Server 2 becomes free and whenever a customer joins the queue. Once Server 2 starts a customer, it finishes that service.
