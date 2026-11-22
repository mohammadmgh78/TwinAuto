Files read since my previous message: `data/history.jsonl` and `sim/params.json` (through analysis scripts in `tmp/`). I made no direct file reads.

## Round 2

**Reading of the feedback:** one configuration is rejected (Premium arrivals simulated, the rest from history; p = 0.035), and 86% of the misfit is attributed to the logic. This matches what I had already seen: the simulator gave Standard callers slightly too much priority, so their waits (y2) came out too short in busy periods.

**What I tried:**
- **Patience shape:** Weibull with k from 0.5 to 1.5, each recalibrated to the observed abandonment count. Exponential is still the best fit.
- **Rule variants:**
  - other Agent 3 rules
  - per-agent cutoffs
  - a cutoff drawn at random per period
  - a fallback that takes the oldest Standard when it is the oldest customer overall

  None fixes the bias structurally.
- **Extra breaks:** none. All agents are busy whenever customers wait, except Agent 2 in periods 6–7.

**Changes:**
1. **The cutoff is now estimated, not fixed at 3.** `fit()` tries cutoffs of 2.5, 3.0, 3.5, 4.0 and 4.5 for Agents 1 and 2. For each it recalibrates the patience mean, replays the history and keeps the best match. On `data/` it picks **3.5 min**, with Standard patience averaging **16.5 min**. Because the cutoff is now re-estimated in each validation refit, the p-values also account for uncertainty in it. `fit()` takes about 25 s.
2. **Service means recalibrated:** the per-agent lognormal means are shifted together so the agent mix matches the overall mean of the recorded durations. The shift turned out to be tiny.

**Effect in my own check:**
- Standard-wait bias drops in the arrival-simulated configurations. For the previously rejected one, the y2 misfit falls from 0.069 to 0.051 (mean deviation of the percentiles from uniform; lower is better).
- With simulated service, y1 is a little worse than before: simulated Premium waits run slightly short.
- A small y2 bias remains (average percentile about 0.55 instead of 0.50), so the logic is still not fully pinned down.

READY FOR REVIEW
Summary: same model structure. The Agents 1/2 cutoff is now estimated by `fit()` (3.5 min on the history) with the patience mean recalibrated alongside it (16.5 min), and the per-agent service means are recalibrated to the overall recorded mean.