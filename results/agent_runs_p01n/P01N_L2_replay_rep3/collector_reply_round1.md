Round 1 is written. The builder's System description is replaced, and the round copy, log and conversation notes are in the collector folder. The decision maker was unavailable, so I followed their standing note and made the open calls myself.

**What the builder's description now says**
- **Logic:** 8-customer capacity with balking; first-come-first-served queue; Server 1 takes the head customer whenever it is free; Server 2 starts only when it is free and at least 5 customers are waiting. Each rule is checked at the triggers the documents name.
- **Same-instant order:** departures first (Server 1, then Server 2), then arrivals. Server 1's check runs before Server 2's.
- **Outputs:** `y1`, `y2` and `n_balk` are defined over the window.
- **Input models:**
  - Arrivals: Poisson with one rate per half-hour period, fitted as arrivals per period divided by exposure.
  - Service: exponential with one rate for the whole day, the same for both servers.
  - Customers already in service: remaining time drawn fresh from the exponential, because it has no memory.

I checked the builder's file after splicing. Only the System description section changed; the headings and all other text are byte-identical.

**Main decisions taken under the note**
- **Service family kept as exponential, against the data.** The recorded service times have CV 0.58 where an exponential has CV 1, and a KS test gives p ≈ 0. The documents name the family and no validation report exists yet, so I kept it. This is the first thing to check when the round 1 report arrives.
- **Same-instant order and starting state** are my choices; the documents are silent. Order matters only when both servers finish at the same instant with 5 or 6 waiting.
- **Constant service rate over the day** is my choice. The per-period means (1.51–1.70) show no clear trend.

Files are in `C:\TwinAutoRuns\P01N_L2_replay_rep3\collector`: `spec/round1.md`, `log.md`, `conversation.md`, and the scratch scripts in `tmp/`.

DESCRIPTION READY: round 1