Round 4 is ready. The report showed that the arrival model is the only input model causing the stage 2 rejection, and the data confirms that the constant daily rate is wrong.

**What the report shows.** Stage 1 passes. Stage 2 rejects the two configurations that simulate arrivals, and arrivals carry 96.8% of the distance. The mean PIT for y4 (Standard balk share) is 0.60 and 0.59, so the model underpredicts it.

**What the data shows.** Calls per period vary strongly over the day. Premium runs from 0.14 to 0.45 calls per minute and Standard from 0.25 to 0.60. A chi-square test of equal rates across the 16 periods gives p ≈ 0 for both classes. The constant 0.44 Standard rate is too low for the peak periods, which fits the underprediction of y4.

**What I changed.** The description in the builder's `CLAUDE.md` has changed in two places:
- **Input model 1 (arrivals):** one rate per class for each of the 16 half-hour periods, `lambda_P[p]` and `lambda_S[p]`. The fit is calls in that period over all days, divided by (days × 30 minutes). The simulator uses the rate of the `period` it is given, since each window lies inside one period.
- **Logic, arrivals bullet:** the sentence saying the rate is the same in all 16 periods now points to the per-period rates. I changed it so the description does not contradict itself. The balking and dispatch rules are unchanged, including the round-2 surrogate for which class is taken.

I only changed the System description section. The file keeps its CRLF line endings, and the script checked that everything outside the section is unchanged. The `### Changes from the previous version` section now lists these two changes.

**Decision you should review.** Your `user_prompt.md` (para 3) says one rate per type for the whole day. The round-3 evidence contradicts that clearly, so I followed the note and changed it. I recorded this as taken under `decision_maker_note.md` in `conversation.md`. If you want the constant rate back, tell me and I will revert it.

**Open question.** Standard arrivals in periods 9–11 show more variation across days than Poisson would give (variance up to about 1.7 times the mean). I kept the Poisson family because the report points to the rate, not the family. If round 4 still rejects on arrivals, this is the next thing to check.

**Housekeeping.** Rounds 2 and 3 were never written to `spec/` or `log.md`. I added a short entry for them to `log.md`, and `spec/round4.md` holds the round-4 copy. I did not run the builder or any simulator checks, since that is the validation team's job.

DESCRIPTION READY: round 4