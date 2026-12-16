Round 3 is ready. The round-2 report failed stage 2, and the arrival input model was the cause, so I changed it. The decision maker is unavailable, so I acted under `decision_maker_note.md`.

**What the report showed:** Stage 1 passed. Stage 2 rejected configurations 1 and 2, and arrivals carry 96.8% of the importance. The mean PIT for y4 (Standard balk share) is 0.59–0.60, so the model underpredicts balking.

**What the data shows:** Arrival counts per half-hour period differ strongly, with the same time-of-day shape for both classes. Premium averages 4–13.5 calls per period and Standard 7.5–17.9. Variance-to-mean per period is about 1, so a Poisson process per period fits. A single constant rate per class averages out the peaks, and balking is convex in the rate, which matches the underprediction.

**What I changed in the builder's System description (Input models 1 and the Arrivals bullet in Logic):**
- Rate: one rate per class per half-hour period, `lambda_P[p]` and `lambda_S[p]`, fitted as calls ÷ (days × 30 min).
- Simulation: draw each class's arrivals over `[t_start, t_stop)` at `lambda_c[period]`. The Poisson family is unchanged.
- Changes-from-previous-version section lists these three lines. The logic-fixer's dispatch rule 2 and the other logic rules are untouched. I read the file back and only the intended spots differ.

**Decisions to review:**
- This contradicts `user_prompt.md` para 3 ("each type's call rate is the same all day"). I recorded it in `conversation.md` as taken under the decision maker's note. If you overrule it, the arrival model goes back to one rate per class.
- I used one script, `tmp/arr_check.py`, for the count table.

**Gaps:**
- No `spec/round2.md` was saved. The round-2 description in the builder file already had dispatch rule 2 before this session, and I did not write that rule. I noted this in `spec/round3.md` and `log.md`.

Files: `spec/round3.md`, `log.md` (round 3 rows), `conversation.md` (round 3 entry), and the builder's `CLAUDE.md` System description.

DESCRIPTION READY: round 3