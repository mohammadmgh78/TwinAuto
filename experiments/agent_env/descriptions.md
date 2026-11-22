<!-- CLEAR -->
A small help desk has two agents, Server 1 and Server 2, and a single first-come-first-served queue.

- Customers arrive at random; the arrival rate changes over the day. The day is split into 16 half-hour periods.
- At most **8 customers** can be in the system (waiting plus being served). A customer who arrives when 8 are in the system leaves immediately (balks) and does not return.
- Service is non-preemptive, and service times have the same distribution for both servers.
- **Server 1** takes the next waiting customer whenever it is free.
- **Server 2** is an overflow agent: it starts serving a customer **only if at least 3 customers are waiting at that moment**. This is checked when Server 2 becomes free and whenever a customer joins the queue. Once Server 2 starts a customer, it finishes that service.
<!-- VAGUE -->
A small help desk has two agents, Server 1 and Server 2, and a single first-come-first-served queue.

- Customers arrive at random; the arrival rate changes over the day. The day is split into 16 half-hour periods.
- At most **8 customers** can be in the system (waiting plus being served). A customer who arrives when 8 are in the system leaves immediately (balks) and does not return.
- Service is non-preemptive, and service times have the same distribution for both servers.
- **Server 1** is the main agent.
- **Server 2** is a backup agent who helps out when the desk gets busy.
<!-- WRONG -->
A small help desk has two agents, Server 1 and Server 2, and a single first-come-first-served queue.

- Customers arrive at random; the arrival rate changes over the day. The day is split into 16 half-hour periods.
- At most **10 customers** can be in the system (waiting plus being served). A customer who arrives when 10 are in the system leaves immediately (balks) and does not return.
- Service is non-preemptive, and service times have the same distribution for both servers.
- Waiting customers are served by whichever agent becomes free.
