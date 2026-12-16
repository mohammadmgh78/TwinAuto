I wrote `reports/round5.md`. The period-level wait tails now match the real log closely, but the dispatch rule still contradicts one real start.

- **Tails:** Premium waits of 3 minutes or more are 13.5% in the model against 13% real. Standard waits of 5 minutes or more are 0.4% against 0.4%. Standard waits of 3 minutes or more are 13.9% against 18%, which is within sampling error for 240 real rows.
- **Contradiction:** at 122.39 on day 1, the real system serves Standard 66 (waited 3.84 min) while Premium 70 has waited 1.66 min. Round 5's Premium condition (at least 2 minutes) gives Premium 70 priority, so the model would make this start differently.
- **Candidate fit:** two day-1 cases suggest a Premium threshold between about 1.5 and 1.7 minutes alongside the Standard threshold near 2. That comes from two cases on one day, so the collector should test it on all 15 days.
- **Documents:** the rule now has a Premium condition the documents do not give, and the documents still state the 5-minute rule. The collector needs to rewrite the rule before the next round.

Balks and starts are unchanged from round 3, as expected with a work-conserving dispatch rule. I could not run the model. `fit.py` still reads `data/history.jsonl`, which is not in `data/`, so the service fit cannot be reproduced from the folder.

VERDICT: PROBLEMS FOUND