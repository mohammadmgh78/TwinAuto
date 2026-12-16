The round-1 System description is in the builder's instruction file, and the copy is in `spec/round1.md`.

The decision maker was unavailable, so I made every decision under their standing note and did not ask questions. No data or document contradicted what they wrote, so nothing was overridden.

**What I wrote**
- **Logic:** 8-customer capacity counting customers in service; balkers are counted in `n_balk`. Server 1 takes the longest-waiting customer. Server 2 starts only when at least 5 are waiting, and takes the most recent joiner. Its check runs only when it becomes free or when a customer joins, and the joining customer counts. Service is non-preemptive. Simultaneous events are ordered: departures before arrivals, Server 1 before Server 2.
- **Outputs:** `y1`, `y2` and `n_balk` are defined over `[t_start, t_stop)`, with NaN for `y1` when nobody departs.
- **Input models:**
  - Arrivals: Poisson with one rate per 30-minute period, the same on every day. Within-period gaps are exponential, and count dispersion is near 1.
  - Service: lognormal for both servers, the same in every period. Exponential is clearly rejected (KS p ≈ 0). Lognormal fits best, with KS p = 0.27, against p = 0.002 for gamma.
  - Customers already in service at `t_start` with unknown total: draw from the lognormal conditioned on exceeding the elapsed time, by inversion.

**Other decisions (all logged in `log.md`)**
- Every day starts empty, and the data agree: all 15 period-0 starts are empty.
- Customers still in the system at the end of period 15 (five days in the data) are dropped. The documents are silent on this, and no recorded output depends on them. This is open question Q1 in `conversation.md`.

I read `builder/CLAUDE.md` only, and replaced only the placeholder line under `## System description`. The headings are unchanged. I did not use the event log to check the logic.

DESCRIPTION READY: round 1