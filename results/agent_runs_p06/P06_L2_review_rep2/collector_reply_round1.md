Round 1 is written and the description is in the builder's instruction file. The decision maker was unavailable, so I followed `documents/decision_maker_note.md` and asked nothing.

**The main conflict: service times are not exponential in the data.** The documents say exponential, and I kept it. The recorded service times (4,574 of them, mean 3.00 min) have a CV of 0.50 where an exponential has 1.0. The 5th percentile is 1.26 min, against 0.15 min for an exponential with the same mean. A KS test rejects the exponential (p < 0.001), and so does a gamma fit. A lognormal fits well (p ≈ 0.97), but that is indicative only, since its parameters were fitted to the same data. The note allows a change only on a validation report, and there is none yet, so the exponential stays. Please decide whether to keep it or switch the service family.

**What the description says**
- **Logic:** the documents' rules as written: lowest-numbered idle agent; the three queue rules with the 5-minute threshold, checked only when an agent becomes free; non-preemptive service.
- **Arrivals:** independent Poisson processes per type, with one rate per type per half-hour period, the same on every day. The data support this: interarrival CVs within periods are 0.80–1.08 against 1 for Poisson.
- **Service:** one common exponential rate for both types, all agents and all periods. Mean service is flat across periods, so I did not add period dependence.
- **Remaining service** of a customer already in service is a fresh Exp(μ), by memorylessness.
- **Outputs:** wait counts toward the period in which service starts, including time before that period. I checked this by hand against period 0 of day 1 (y2 = 0.4806 matches).

**My choices, which you may want to change**
- Each day starts empty and days are independent. Customers still waiting at the end of period 15 are dropped. The data show empty starts only, so the end-of-day handling is an assumption.
- At the same instant, departures are processed before arrivals, and Premium arrivals before Standard. Ties have probability zero with continuous times.
- `y1`/`y2` are NaN when no customer of that type starts in a period. No such period exists in the data.

**Files written**
- `builder/CLAUDE.md`: only the `## System description` section changed. I diffed it against a backup; the other sections are untouched.
- `collector/spec/round1.md`: the description, changes and open questions. The description matches the builder file exactly.
- `collector/log.md` and `collector/conversation.md`: the decisions, their sources and how sure I am of each.

Open questions for you are in `spec/round1.md`: the service family, confirming Poisson arrivals, the end-of-day handling, simultaneous events, and the NaN case.

DESCRIPTION READY: round 1