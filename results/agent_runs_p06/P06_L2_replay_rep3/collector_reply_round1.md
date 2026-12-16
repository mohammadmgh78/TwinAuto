Round 1 is written. The description is in the builder's `## System description` section, and a copy is in `spec/round1.md`. The one open issue is that the recorded service times contradict the documented exponential family, and I kept exponential because the rules require it.

**Decision needed: service time distribution.** The documents say service is exponential. The 4,574 recorded service requirements are not:
- CV is 0.50 (an exponential has 1.0).
- KS against an exponential with the same mean gives D ≈ 0.29, p ≈ 0.
- A lognormal fits the same values at p ≈ 0.97.

You were not available, and the collector rules keep a documented family until a validation report contradicts it, so the description stays exponential. If you confirm the data are right, I'll switch the family to lognormal (or whichever you choose) in the next round.

**Main decisions in the description:**
- **Selection rule:** as you wrote it. Take the oldest Standard customer if it has waited at least 5 minutes; otherwise the oldest Premium; otherwise the oldest Standard. The check runs only when an agent becomes free.
- **Arrivals:** independent Poisson processes for each type, with one rate per half-hour period (16 periods × 2 types), fitted by maximum likelihood. The data support this: per-period dispersion is Poisson-like, and arrival times look uniform within each period.
- **Service:** one exponential rate for all types and agents. Customers already in service at a simulation start get a fresh exponential remaining time, or total minus elapsed when the total is given.
- **Order at equal instants:** departures (agents 1, 2, 3) before arrivals (Premium before Standard). Your document is silent on this, so it is a convention I chose.
- **Outputs:** y1 and y2 are mean arrival-to-service-start waits, NaN when no customer of that type starts in the period.

**Checks:** the builder file has one changed hunk, and only the System description section was replaced. The other headings are unchanged. No validation report exists yet, so `from_test/` is empty.

Files: `spec/round1.md`, `log.md`, `conversation.md`, and the scripts in `tmp/`.

DESCRIPTION READY: round 1