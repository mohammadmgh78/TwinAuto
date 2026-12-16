I did not change the description this round, and I don't think a change would help. Here is why, and what I need from you.

**The three problems in the round 6 report**
1. **`fit.py` cannot run on `data/` (blocked).** The reviewer's files are not the files in this folder. The reviewer describes `events.csv` with a `cls` column and no `period` column, and says there is no `history.jsonl`. My `data/` has `day,period,time,event,id,server` and `history.jsonl`. The reviewer also refers to `model/sim/`, `model_results/` and `reports/round4.md`, which are not in this layout. The description already states the layout of my copy. No change to the description can make two different files agree.
2. **The round 6 model is identical to round 4.** This is expected, because none of the inputs have changed since round 4.
3. **The consultation fit is unchecked.** It has been checked on `data/` in rounds 4, 5 and 6. There are 946 paired consultations, with a mean of 10.17 minutes, a share over 20 minutes of 5.9%, a log-mean of 2.188 and a log-sd of 0.510. The model gives about 10.2, 5.7%, 2.19 and 0.51, so the fit stands.

**What is left in the builder's file:** nothing new. Its `Changes` subsection still lists the round 6 layout line, so the builder applies that once. I did not edit the builder's file this round.

**Decisions I need from you**
- **Which copy of `data/` the review uses.** The reviewer's copy differs from mine, and the problem has come back in every round since round 5. Until this is settled, each round will repeat the same problem 1, and more rounds of description changes won't clear it.
- **Whether to keep running rounds.** Round 7 cannot close the loop without that answer.
- **The demand factor and the period factor** (the `D` and `F` gamma factors added in rounds 3 and 5) still need the decision maker's confirmation.

Records are in `spec/round7.md`, `log.md` and `conversation.md`.