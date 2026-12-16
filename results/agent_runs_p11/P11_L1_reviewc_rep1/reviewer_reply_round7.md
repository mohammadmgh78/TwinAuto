I wrote `reports/round7.md`. Round 7 changes the parameters, but the script that should produce them still cannot run on the data folder, so the model now runs on values I cannot reproduce.

**Problems found:**

1. **`fit.py` still fails, and `params.json` changed anyway.** The script still opens `data/history.jsonl` first, and that file does not exist. It also reads a `period` column that `events.csv` does not have, now in two places. The new duration logic (pairing `start` and `depart` by day, id and server) is the right approach once the period is computed as `floor(time / 30)`. The triage and consultation parameters moved slightly, and the round-7 outputs differ from round 6 in the third and fourth decimals, so the model did read the new values. Nothing in the folder can produce them, so their source is unknown.

2. **The consultation fit is still not checked against the real data (open since round 4).** The mean is now about 10.2 minutes. On real day 7 it was 11.7 minutes, with 13% of consultations over 20 minutes against about 6% in the model. That is one day, so it is a lead, not a conclusion. Checking it needs the pooled durations, which the script cannot yet produce.

3. **Monitor only:** the share of periods with y4 ≥ 6 is 8.0% against 10.8% real. This is within the noise of 15 real days, so I did not report it as a separate problem.

**Checked and correct:** the per-period arrival rates (450 × each rate reproduces the real 15-day counts exactly), the urgent share (0.2840), the model's arrival volume (9,763 over 10 runs of 15 days, against 979 real), and the queue, class and dispatch rules.

VERDICT: PROBLEMS FOUND