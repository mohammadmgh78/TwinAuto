I wrote `reports/round8.md`. Round 8 matches the totals and the wait tails within noise, but the new arrival mixing is not supported by the data, and the parameters still cannot be reproduced.

- **Problem 1: gamma arrival mixing.** The per-period shapes are unstable (25 in one period, 309 in another, from the same 15 days), and 18 of the 32 are `null`. The one pooled check I could make gives p ≈ 0.12 for overdispersion in the daily totals. The report recommends either a pooled test with one shape per class, or plain Poisson as the documents say.
- **Problem 2: Standard balks at 300–330 min.** The gap persists: 32 per 15 days in the model against 49 real. Arrival totals in that window match, so the gap is in the balk probability. The cause is still not identified.
- **Problem 3: `fit.py`.** It still reads `history.jsonl`, which is not in `data/`, so the shapes, patience bounds, rates and service parameters cannot be reproduced.
- **Checked and within noise:** starts, balks and total calls match the data. The Premium tail is 11.0% against 13.3% real, and the Standard tail is 15.0% against 17.9%.

VERDICT: PROBLEMS FOUND