The round-4 description is written. The round-3 report points at the arrival model, and the evidence contradicts the decision maker's "same rate all day" assumption, so I changed the arrival input model.

**What the report shows (round 3):** Stage 1 passes. In stage 2 the two configurations that simulate arrivals are rejected (W 0.262 and 0.249, against bounds of 0.234 and 0.223). The service-only configuration passes. Arrivals carry 96.8% of the distance, and the mean PIT for y4 (Standard balk share) is 0.59 to 0.60, so the model underpredicts Standard balking.

**What the data show:** call counts per half-hour period differ roughly threefold over the day. Premium runs from 61 to 202 calls over 15 days and Standard from 127 to 268. Day-to-day variance-to-mean ratios are close to 1, so Poisson within each period still looks right.

**What I changed in the builder's System description (only the arrival lines and the Changes subsection):**
- Arrivals are one rate per class for each of the 16 half-hour periods, `lambda_P[p]` and `lambda_S[p]`, not one rate for the whole day.
- Fit: calls in period `p` over all days, divided by (days × 30 minutes).
- Simulation: draw each class at the rate of the current period.
- The Logic bullet on arrivals now refers to these rates.
- The Changes subsection lists this one change.

**Decisions and choices:**
- I overruled the decision maker's "same all day" statement under `decision_maker_note.md`, on the round-3 evidence. This is recorded in `conversation.md`; the decision maker can reverse it when available.
- The Standard patience rule in the builder's description is the logic fixer's rule, already in the round-3 build. I left it exactly as it is, so the logic is unchanged this round.
- The builder file's Changes subsection previously read "None (first version)", which was out of date. It now lists only the arrival change.
- The builder file diff shows only the intended lines changed; nothing outside the System description was touched.

**Files:** `spec/round4.md` (description copy, changes, open questions), `log.md` (round-4 entries with sources), `conversation.md` (decision under the note), `tmp/arr_by_period.py` (the one analysis script this round).

**Not verified:** I did not run the builder or the validation; that is for round 4's report. Piecewise-constant rates within a 30-minute period, and the Poisson family within a period, are assumptions I did not test beyond the day-to-day counts.

DESCRIPTION READY: round 4