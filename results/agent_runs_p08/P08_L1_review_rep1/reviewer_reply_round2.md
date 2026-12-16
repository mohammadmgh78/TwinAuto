I wrote `reports/round2.md`. Round 2 fixes both round-1 problems, but one smaller problem remains.

- **Fixed:** the model now uses a 2-minute Standard threshold, and its per-type patience fits match the real data (Premium scale ≈11.2 min, Standard ≈4.5 min). The hang-up rate by elapsed wait is close to the real data for both types. Arrivals, service times, agent assignment and `outputs.csv` also check out.
- **Remaining problem:** above the 2-minute threshold, the real system serves a Premium customer in about 21% of decisions (98 of 460). The model always serves Standard. I couldn't find a cause in queue length, agent, period or the Premium wait. A scratch simulation suggests this matters for outputs: adding the 21% residual moves the simulated Premium wait and hang share closer to the real values (about 0.99 min and 2.2%, against 1.02 min and 2.3% real). The report recommends describing the rule as observed, since the mechanism is unknown.
- **Borderline, not reported:** the model's Premium hang share is 3.1% against 2.3% real (p = 0.04). I treated it as part of the residual problem rather than a separate one.

I also edited `tmp/sim.py` to add the probability parameter for the residual test. That edit is mine.

VERDICT: PROBLEMS FOUND