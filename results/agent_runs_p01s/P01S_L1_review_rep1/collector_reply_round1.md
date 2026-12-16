Round 1 is written and the builder's System description is updated. The decision maker was unavailable, so I followed their note: I filled gaps from the data and logged each choice.

**What I wrote** (`collector/spec/round1.md`, and the same text in the builder's `## System description`):
- **Logic**: as in `user_prompt.md`. Capacity 8 with balking, FCFS queue, non-preemptive service, Server 1 whenever free, Server 2 only when at least 5 are waiting, checked when it becomes free and on each join. It also has the exact outputs `y1`, `y2`, `n_balk`, and the state output.
- **Input models**:
  - **Arrivals:** Poisson with one rate per period (16 rates), fitted as count ÷ (30 × days). Inter-arrival CV is about 1 in every period, and per-period dispersion shows no overdispersion.
  - **Service:** lognormal, one (μ, σ) shared by both servers and all periods. It fits best by AIC (exponential clearly rejected; KS p ≈ 0.27), and period means show no trend.
  - **Remaining service** of a customer already in service: a lognormal draw conditioned on exceeding the elapsed time.

**Choices I made where the documents are silent** (each is in `log.md` and listed as open in `spec/round1.md`):
- Processing order at one instant: departures (Server 1 first), then starts, then arrivals one at a time.
- The Server 2 waiting count includes the arriving customer.
- Server 1 goes first at simultaneous departures. This only matters at exact ties.

**What I did not do:** I did not check the logic against `events.csv`, since `CLAUDE.md` forbids reconstructing logic from the event log. The validation team's report is the test of it. There is also a weak sign of day-to-day variation in arrival totals (rough p ≈ 0.08). I did not model it, and it is flagged as open.

**Verification:** the builder section and `spec/round1.md` match exactly, and the `## Data` heading and all later sections moved only by the size of the new text. I did not keep a backup of the builder file before splicing, so I could not diff it against the original.

DESCRIPTION READY: round 1