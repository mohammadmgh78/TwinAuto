# True description of the P01 help desk

This is the system that generated the data (`problems/P01_helpdesk/reference/sim.py`). It is for the user only. No agent should read this folder.

## System description

A small help desk has two agents, Server 1 and Server 2, and a single first-come-first-served queue.

- Customers arrive at random; the arrival rate changes over the day. The day is split into 16 half-hour periods.
- At most **8 customers** can be in the system (waiting plus being served). A customer who arrives when 8 are in the system leaves immediately (balks) and does not return.
- Service is non-preemptive, and service times have the same distribution for both servers.
- **Server 1** takes the next waiting customer whenever it is free.
- **Server 2** is an overflow agent: it starts serving a customer **only if at least 3 customers are waiting at that moment**. This is checked when Server 2 becomes free and whenever a customer joins the queue. Once Server 2 starts a customer, it finishes that service.

## True input models (not part of the description; the builder estimates these from data)

- **Arrivals:** Poisson, with a constant rate within each half-hour period (customers per minute):

  | Period | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 |
  |---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
  | Rate | 0.30 | 0.40 | 0.60 | 0.90 | 1.15 | 0.90 | 0.50 | 0.35 | 0.40 | 0.60 | 0.95 | 1.20 | 0.95 | 0.60 | 0.40 | 0.30 |

- **Service:** lognormal with mean 1.6 min and coefficient of variation 0.6 (log-scale μ = 0.316, σ = 0.555), the same for both servers. A job already in service at a period start has its remaining time drawn from the lognormal conditional on the time already served.
- **Day:** 16 periods of 30 minutes; each day starts empty.
