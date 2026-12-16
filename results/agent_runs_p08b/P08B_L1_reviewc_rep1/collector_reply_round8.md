Round 8 is blocked. I have not changed the builder's description, because I have no evidence-backed change for the report's first problem, and the second problem is about the builder's copy of the data.

**Problem 1 (Standard balks 300–330 min about 40% too few): cause not found.** Here is what I ruled out:
- **Service longer in that window.** Period 10 is at the average, so this is not the cause.
- **Batch arrivals.** No two arrivals share an exact timestamp.
- **Load-dependent service.** Mean log-service does not rise steadily with the queue length.

The one candidate left is day-to-day variation in call rates. Periods 10 and 11 vary more across days than Poisson allows. That is not conclusive, since it shows up in one period out of 16, and changing it would replace your stated Poisson family. Under the decision maker note I would only follow clear evidence, and this is not clear enough.

**Problem 2 (fit.py cannot run on the data as given): not a description issue.** The report's copy of `data/` has `events.csv` and `outputs.csv` and no `history.jsonl`. My copy has `history.jsonl` and `events.csv` with a `period` column, and the builder's own instructions list `history.jsonl`. I can't tell which copy the builder sees, so this needs checking on your side.

**Questions for you when available:**
1. Do call rates vary from day to day, or are they fixed per period? The data lean towards variation in periods 10–11.
2. Is one lognormal for all periods right? The period means differ (p about 0.015), but the evidence is moderate and your stated family is explicit.
3. Which copy of `data/` does the builder see?

The round 8 spec, log and conversation entries record these checks and questions. The builder's description is the same as round 7.