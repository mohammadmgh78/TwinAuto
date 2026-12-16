I wrote `reports/round7.md`. Round 7 is close to the data on the wait tails and the totals. It still has one unexplained gap and one reproducibility gap.

- **Problem 1: Standard balks at 300–330 min.** The real centre balks 49 Standard calls in this window over 15 days. The model gives about 29 per 15 days. The call totals in this window match, so the gap is in the balk probability, not the arrivals. The 330–360 window matches. The same gap appeared in round 3. I cannot identify the cause from the code; the report lists candidates and the checks that would test them.
- **Problem 2: `fit.py`.** The script now fits the patience bounds (`a` = 2.0, `b` = 5.0), but it reads `history.jsonl`, which is not in `data/`. So none of the values in `params.json` can be reproduced from the data as given.
- **Fixed:** the patience carry-over error from round 6 is corrected. The Standard tail moved only slightly, as expected.
- **Within noise:** the Premium tail is 10.8% in the model against 13.3% real, and the Standard tail is 16.3% against 17.9%.

VERDICT: PROBLEMS FOUND