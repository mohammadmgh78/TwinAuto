Round 1 is written. The builder's System description now holds the description, and `spec/round1.md`, `log.md` and `conversation.md` record the decisions.

**The main issue: the service family conflicts with the data.** The documents require an exponential, and your note says to follow the documents unless a validation report contradicts them. There is no report yet, so I kept the exponential. The recorded service times do not fit it: the coefficient of variation is 0.58 where an exponential has 1, and a Gamma fit gives shape ≈ 3.5. The two servers have the same service times, and per-period means show no trend, so one shared rate is supported. Whether to keep the exponential is the first thing to decide when you're back. If you change it, the builder's input-model section and the remaining-service rule both change.

**What the description says**
- **Logic:** capacity of 8 in the system, with balking at 8. Server 1 takes the head of the queue whenever it is idle. Server 2 starts only when it is idle and at least 5 customers are waiting, and that rule is checked only when Server 2 becomes free or a customer joins the queue. Service is non-preemptive.
- **Arrivals:** Poisson within each period, with one rate per period, the same on every day. The data support this: per-period counts are consistent with Poisson, and arrival times are uniform within each period.
- **Service:** exponential with one rate for both servers and all periods. A customer already in service at the start of a window gets a fresh exponential draw for its remaining time.
- **Outputs:** the definitions of `y1`, `y2` and `n_balk`.

**Choices I made that the documents don't settle**
- The order of processing at a shared instant: departures first (Server 1 before Server 2), then arrivals. After each event the Server 1 rule is applied before the Server 2 threshold is counted. This only matters at window starts, so it is a likely source of problems if a validation report finds one.
- A possible day-level arrival effect (daily totals dispersion ≈ 1.6, p ≈ 0.08). I did not model it, but it is a watch item.

I checked the service durations by server against `events.csv`. That is input analysis of recorded service times, not a reconstruction of the logic.

Changes to the builder file: I replaced only the 56 lines of the `## System description` section and kept the file's CRLF line endings. The read-back matches the spec text.

DESCRIPTION READY: round 1