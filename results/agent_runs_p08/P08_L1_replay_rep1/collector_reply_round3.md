Round 3 is prepared. The round 2 report had one remaining logic mismatch, and it points to a fix in the choice rule.

**What the round 2 report showed**
- Part 1: one mismatch in 10,504 steps, in the choice of Premium or Standard (C2). Day 7, period 3, t = 23.084: the real system took a Standard customer whose longest Standard wait was 5.31 min, while Premium was also waiting. The model took Premium. All other checks are clean.
- Part 2: I did not change the input models. The round 2 Part 2 results came from a logic that was not clean, so they are not yet a reliable read.

**What I changed**
- In the builder's System description, the choice rules now read in this order:
  1. The longest-waiting Standard customer has waited at least 5 minutes: take it. This is the documented rule, restored.
  2. Otherwise, it has waited at least 2 minutes and a Standard customer hung up in the last 10 minutes: take it.
  3. Otherwise, take the longest-waiting Premium customer if one is waiting.
  4. Otherwise, take the longest-waiting Standard customer.
- The check against all 1050 type choices gives 0 mismatches. There is no Premium take at a longest Standard wait of 5 minutes or more. Rule 2 covers the 2–5 minute cases. Fixed on days 1–7 and checked on days 8–15, it also has 0 mismatches.
- I checked that the builder's System description matches `spec/round3.md`. Nothing else in the builder file changed.
- I recorded the decision in `conversation.md` as taken under the decision maker note, with the evidence.

**Still open for the decision maker**
1. The hang-up route in rule 2 fits the data, but the documents do not mention hang-ups. Is it a real rule, or an artefact of something else? This is the most important question.
2. The order of simultaneous events (completion, hang-up, call) is still my provisional choice, not yet tested.
3. Whether patience and service for customers already in the system are drawn conditionally on survival.
4. The Weibull and lognormal families and the per-period arrival rates stay as the documents say. The next report will be the first clean read of the input models.

Files: `spec/round3.md`, updated `log.md` and `conversation.md`, and the check script `tmp/c2_round3_check.py`.

DESCRIPTION READY: round 3