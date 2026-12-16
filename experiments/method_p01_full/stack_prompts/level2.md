A small help desk has two agents, Server 1 and Server 2, and a single queue.

- Customers arrive at random; the arrival rate changes over the day. The day is split into 16 half-hour periods.
- At most **8 customers** can be in the system (waiting plus being served). A customer who arrives when 8 are in the system leaves immediately (balks) and does not return.
- Service is non-preemptive, and service times have the same distribution for both servers.
- **Server 1** takes the customer who has waited longest whenever it is free.
- **Server 2** is an overflow agent: it starts serving a customer **only if at least 5 customers are waiting at that moment**. This is checked when Server 2 becomes free and whenever a customer joins the queue. When it starts, it takes the customer who **joined the queue most recently**. Once Server 2 starts a customer, it finishes that service.
