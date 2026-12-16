Round 8 is prepared, with no change to the description. The report repeats the round 5 problems again, and nothing in it changes the picture.

**What the round 7 report says**

It is the round 5 report again, with the round 6 note and a round 7 header on top. There is no new model output, and it repeats the same two problems:
- Technician 3 takes 28.2% of starts in the model, against 25.0% in the real data.
- `params.json` has not been regenerated.

**Why I have not changed the description**

- The repair-time rule matches the data. The fit from our `events.csv` agrees with the reviewer's own `params.json` to three decimals, so the report's suggested cause does not hold.
- The builder has to run `fit.py` on `data/` itself. The description cannot do that.
- The only change with evidence behind it is the job-type mix (A 38.7%, B 40.0%, C 21.4% in the real arrivals, against your stated one third each). Under the decision maker's note, I can only act on that if a report clearly contradicts the stated input, and none does. You have also not approved it.

So the run is blocked on that decision, not on a missing rule. Until it is made, each round will produce the same report.

**To unblock**

Either approve `spec/round7_alt_job_mix.md` (I will apply it, check it, and prepare round 9), or confirm that one third stays and the Technician 3 gap is accepted as a limitation. The builder should also run `fit.py` on `data/` and report the values.

**Files**

- `spec/round8.md`: the round 8 description copy, with its changes and open questions.
- `log.md` and `conversation.md`: round 8 entries.

DESCRIPTION READY: round 8