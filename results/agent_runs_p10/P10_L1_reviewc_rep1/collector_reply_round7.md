Round 7 is prepared, but the description is unchanged, and I want to be clear about why.

**What the round 6 report contains**

It is the round 5 report repeated word for word, with a note that the description was not changed. It has no new model output, so it gives no new evidence. The two problems it lists are the same ones as before:
- Technician 3 takes 28.2% of starts in the model, against 25.0% in the real data.
- `params.json` has not been regenerated.

**Why the description is still unchanged**

- The repair-time rule is already correct. The fit from our `events.csv` matches the reviewer's own `params.json` to three decimals, so the real repairs are not shorter than the model's.
- The builder has to run `fit.py` on `data/` itself. The description cannot make it do that.
- The only input with evidence behind it is the job-type mix. The real arrivals are A 38.7%, B 40.0% and C 21.4%, against the one third each you stated. Changing that would overrule the decision maker, and no report clearly contradicts it.

So the loop will repeat until one of these happens:
- the decision maker decides on the job-type mix;
- the builder runs `fit.py` and reports values different from round 3.

**Prepared, not applied**

`spec/round7_alt_job_mix.md` is a version of the description that fits the three type probabilities from the data. It is ready to apply if you or the decision maker approve it. Say so and I will apply it to the builder's file, with its `Changes` line, and prepare round 8.

**Files**

- `spec/round7.md`: the round 7 description copy, with its changes and open questions.
- `spec/round7_alt_job_mix.md`: the unapplied alternative.
- `log.md` and `conversation.md`: round 7 entries.

DESCRIPTION READY: round 7