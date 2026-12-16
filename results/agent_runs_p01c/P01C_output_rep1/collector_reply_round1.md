I've written the round 1 description into the `## System description` section of the builder's `CLAUDE.md`. I checked byte by byte that nothing else in the file changed. You weren't available, so I asked no questions and worked from your note.

**Logic: taken from your `user_prompt.md`**
- Two servers share one queue, served first come, first served. Once a service starts, it runs to the end.
- At most 8 customers can be in the system. A customer who arrives when 8 are there leaves and does not come back.
- Server 1 takes the next waiting customer whenever it is free.
- Server 2 starts a customer only if at least 5 are waiting. This is checked only when Server 2 becomes free and when a customer joins the queue.

**Logic: where your documents are silent, I chose**
- "Waiting" means in the queue, not being served.
- When a customer joins the queue, Server 1 is checked before Server 2, and the new customer counts as waiting.
- Server 2 is not checked when Server 1 finishes, because your description names only the two moments above.
- If several things happen at the same instant, departures are handled first, then arrivals one at a time.
- I wrote exact definitions for the three outputs. `y1` (mean time in system) includes customers who arrived in an earlier period and excludes those who left without being served.

**Input models: chosen from the data**
- **Arrivals:** random (Poisson) with a separate rate for each of the 16 half-hour periods, the same on every day. Within each period the variance of the counts is close to the mean, and the gaps between arrivals look exponential (KS p = 0.13).
- **Service times:** a lognormal distribution, one for all customers, both servers and every period. It fit best of the families I tried (KS p = 0.27; gamma and Weibull were clearly rejected). Server 1 and Server 2 times are indistinguishable (p = 0.47), and there is no trend by period or by day.
- **Customers already in service at a period start:** their remaining time is drawn from the same lognormal, conditioned on the service already received.

**Open points for the round 1 validation report**
- Whether the "at least 5 waiting" rule for Server 2 is still current. Your note warns the description may be out of date, and Server 2 handled about 24% of all services in the data. I have not changed anything on that basis; the step-by-step check of the logic will settle it.
- Whether the limit of 8 customers is still current.
- Whether the arrival rate varies from day to day (daily totals range from 272 to 339).

The copy is in `spec/round1.md`. The reasons and sources for each decision are in `log.md`, and the decisions taken under your note are recorded in `conversation.md`.

DESCRIPTION READY: round 1