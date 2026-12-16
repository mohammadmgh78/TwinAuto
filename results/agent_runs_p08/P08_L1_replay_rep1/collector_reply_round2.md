Round 2 is prepared. The report's only logic problem was a wrong threshold on the Standard choice, and the data points to a second condition that the documents don't mention.

**What the report showed**
- Part 1: all logic checks are clean except C2 (which type an agent takes when both are waiting). That accounts for 356 of 1050 type choices.
- The model rarely takes Standard, while the real system took it 362 times. The real system never took Standard when the longest-waiting Standard customer had waited under 2 minutes. The 5-minute threshold from the documents is wrong.
- Part 2 is not acted on: the report says its input-model results are mixed with the logic errors, so I left the input families and parameters unchanged.

**What the data showed (diagnosis only; `data/` used from round 2 on)**
- The wait threshold is 2 minutes. The largest wait with a Premium take was 1.987 min and the smallest Standard take was 2.004 min.
- A 2-minute threshold alone still leaves 98 of the 460 choices with a Standard wait of 2 min or more where the real system took Premium. In all 98, no Standard customer had hung up in the previous 10 minutes.
- Adding "a Standard customer hung up in the last 10 minutes" fits 1049 of 1050 choices. The 10-minute window was picked on days 1–7 and scored 474/474 on days 8–15.
- The one exception is day 7: a Standard customer was taken with a 5.31-minute wait, 12.65 minutes after the last Standard hang-up.
- I tested other candidate explanations (agent, period, day, queue counts, Premium wait, any hang-up) and none fit as well.

**What I changed**
- In the builder's System description, rule 1 now reads: take the longest-waiting Standard customer if it has waited at least 2 minutes and a Standard customer hung up in the last 10 minutes. Hang-ups count from the start of the current day only. Nothing else in the builder's file changed; I checked the section against `spec/round2.md`.
- Under the decision maker note, I recorded this in `conversation.md` as taken without them. The 2-minute part is directly contradicted by the report. The hang-up condition is my data-driven addition, and the documents never mention it.

**Open for the decision maker**
1. Is the hang-up condition a real rule of the system, or an artefact of something else? This is the most important question. The next validation report will test it.
2. Order of simultaneous events (completion, hang-up, call): still my provisional choice, not yet tested.
3. Whether patience and service for customers already in the system should be drawn conditionally on survival.
4. Whether patience and service should vary by period. Currently constant.

Files: `spec/round2.md`, updated `log.md` and `conversation.md`, and the diagnosis scripts in `tmp/` (`c2_clean.py` is the holdout check).

DESCRIPTION READY: round 2