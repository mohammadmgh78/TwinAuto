I've written the round-1 System description into the builder's file. I checked that only that section changed. The same text is in `spec/round1.md`, and the reasons for each decision are in `log.md` and `conversation.md`.

**How the help desk works (from `user_prompt.md`)**
- **Queue and capacity:** two servers share one first-come-first-served queue, and a server finishes every customer it starts. At most 8 customers can be in the system; an arrival that finds 8 already there leaves (balks).
- **Server 1** takes the front customer whenever it is free.
- **Server 2** starts only if at least 5 customers are waiting. This is checked when Server 2 becomes free and whenever a customer joins the queue.

**Choices I made where the documents say nothing (under your standing note)**
- After every arrival and every departure, Server 1 takes a customer first, then the Server 2 rule is checked.
- The "5 waiting" count includes the customer who has just joined. Customers being served don't count.
- If several things happen at the same moment, departures come first (Server 1 before Server 2), then arrivals.
- Each day starts with the desk empty.

**Random inputs, chosen from the data**
- **Arrivals:** random (Poisson) arrivals with a separate rate for each of the 16 half-hour periods, the same on every day. In every period the counts vary about as much as this predicts, and arrival times are spread evenly within each period.
- **Service times:** a lognormal distribution, the same for both servers and every period. It fits the data well, and the usual alternatives (exponential, gamma, Weibull) are clearly rejected. Server 1 and Server 2 times don't differ, and the average doesn't change by period.
- **Customers already being served** at the start of a simulation get their remaining time drawn from that lognormal, given how long they have already been served.

**Open points for the validation report**
- Server 2 handles 24% of all services. The validation report will show whether the "5 waiting" rule explains that. I left it to the report because I'm not allowed to work out the rules from the event log myself.
- The report will also confirm whether the capacity of 8 is still right.
- Daily totals range from 272 to 339 customers. I haven't modelled any day-to-day difference in arrival rates.

DESCRIPTION READY: round 1