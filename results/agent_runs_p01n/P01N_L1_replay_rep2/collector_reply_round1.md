Round 1 is written. The builder's System description is in place, and the spec copy, log, and conversation entries are saved.

**What I wrote**
- **Logic:** the documents' rules, stated exactly: capacity 8 (an arrival balks when 8 are in the system), a first-come-first-served queue, non-preemptive service, Server 1 starts the front customer whenever it is free, and Server 2 starts only when at least 5 are waiting, checked when it frees and when a customer joins.
- **Input models:** these are not named in the documents, so I chose them from the recorded times.
  - **Arrivals:** a Poisson process with one constant rate per half-hour period, the same on every day. Within each period the arrival times are uniform given the count, and the day-to-day count dispersion is about 1.
  - **Service:** one lognormal distribution for both servers. It fits the recorded service times (KS p = 0.27), while exponential (p ≈ 1e-242), gamma (p ≈ 0.002) and Weibull (p ≈ 2e-12) are rejected.
  - **Residual service** of a customer already in service at a period start: drawn from the lognormal conditioned on exceeding the elapsed time.

**Decisions I made where the documents are silent**
- Order of processing at the same instant: departures first (Server 1, then Server 2), then arrivals in id order. Ties should be measure-zero, so this is unlikely to matter.
- The start checks are applied once at the start of a simulated part.
- `y1` uses arrival times that can be negative for customers from earlier periods.

**Checks and limits**
- The builder file changed only inside the System description section. The text before and after it is byte-identical to a backup I took first, and the line endings are still CRLF.
- No validation report exists yet, so nothing has been tested against the simulator.
- Under the decision maker's note, I asked no questions. The lognormal choice and the same-instant order are listed as open in `spec/round1.md` for them to confirm.

DESCRIPTION READY: round 1