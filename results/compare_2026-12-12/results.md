# Comparison: our procedure (validation as feedback, with the logic fixer) against LLM review (logs, outputs and code)

Setup: experiments/method_p10_12/COMPARE_2026-12-11.md. Four errors per problem; every run starts from the problem's shared first model. Held-out = days 16–30. Costs are per run and exclude the shared first model (one collector and one builder turn per problem, $0.174 for all five).

## Pooled over the five problems

| Approach | Runs | Median cost ($) | Median time (min) | Median total tokens (M) | Median output tokens (k) | Median rounds | Mean held-out tests rejected (of 12) | Mean joint configurations rejected | Runs with exact held-out logic | Median distance to true model (× noise floor) |
|---|---|---|---|---|---|---|---|---|---|---|
| Validation as feedback (ours) | 15 | 0.068 | 12.7 | 1.50 | 53 | 3 | 0.53 | 0.13 (0/3, 0/3, 0/3, 1/3, 1/3, 0/3, 0/3, 0/3, 0/3, 0/3, 0/3, 0/3, 0/7, 0/7, 0/7) | 14 of 15 | 1.32 |
| LLM review (logs, outputs and code) | 15 | 0.663 | 21.5 | 10.13 | 184 | 8 | 2.60 | 1.47 (0/3, 0/3, 2/3, 2/3, 3/3, 2/3, 2/3, 1/3, 2/3, 0/3, 0/3, 0/3, 4/7, 0/7, 4/7) | 3 of 15 | 2.12 |

## Permutation tests (Validation as feedback (ours) − LLM review (logs, outputs and code), labels permuted within problem, 20,000 draws)

| Measure | Difference in means | p |
|---|---|---|
| held-out tests rejected (of 12) | -2.067 | 0.0013 |
| joint configurations rejected | -1.333 | 0.0008 |
| held-out logic mismatch steps | -301.467 | 0.0000 |
| rank of the distance to the true model among the six runs of the two arms (1-6) | -2.200 | 0.0011 |
| log distance to the true model (log of W2 / noise floor) | -0.249 | 0.0003 |
| cost ($) | -0.702 | 0.0000 |
| time (min) | -6.667 | 0.0201 |
| total tokens | -7288611.600 | 0.0000 |

## P1 call centre

| Approach | Runs | Median cost ($) | Median time (min) | Median total tokens (M) | Median output tokens (k) | Median rounds | Mean held-out tests rejected (of 12) | Mean joint configurations rejected | Runs with exact held-out logic | Median distance to true model (× noise floor) |
|---|---|---|---|---|---|---|---|---|---|---|
| Validation as feedback (ours) | 3 | 0.096 | 16.7 | 2.29 | 77 | 4 | 0.00 | 0.00 (0/3, 0/3, 0/3) | 2 of 3 | 2.11 |
| LLM review (logs, outputs and code) | 3 | 1.346 | 28.5 | 16.74 | 260 | 8 | 1.33 | 0.67 (0/3, 0/3, 2/3) | 0 of 3 | 2.33 |

| Run | Rounds | Ended | Cost ($) | Time (min) | Total tokens (M) | Output tokens (k) | Held-out tests rejected (of 12) | Joint configurations rejected | Held-out logic mismatch steps | Input streams rejected | Distance to true model (W2; × noise floor) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| shared first model (round 1 of every run) | – | – | 0.033 | – | – | – | 12 | 3/3 | 4907 | 19 | 39.0296 |
| P08B_L1_twofix_rep1 | 4 | own report clean | 0.096 | 19.0 | 2.29 | 77 | 0 | 0/3 | 12 | 6 | 1.9124 (2.578×) |
| P08B_L1_twofix_rep2 | 3 | own report clean | 0.077 | 16.7 | 1.96 | 62 | 0 | 0/3 | 0 | 6 | 1.5616 (2.106×) |
| P08B_L1_twofix_rep3 | 4 | own report clean | 0.103 | 14.3 | 2.58 | 84 | 0 | 0/3 | 0 | 6 | 1.2251 (1.652×) |
| P08B_L1_reviewc_rep1 | 8 | max rounds | 1.566 | 35.2 | 18.73 | 340 | 0 | 0/3 | 300 | 7 | 1.8829 (2.539×) |
| P08B_L1_reviewc_rep2 | 8 | max rounds | 1.346 | 28.5 | 16.74 | 260 | 0 | 0/3 | 184 | 6 | 1.6892 (2.278×) |
| P08B_L1_reviewc_rep3 | 8 | max rounds | 0.663 | 21.5 | 10.13 | 184 | 4 | 2/3 | 352 | 6 | 1.7278 (2.33×) |

Distance to the true model: mean over the held-out periods kept (175/240; a period is skipped when an output of the true model is undefined), R = 100 draws per period. Noise floor (true model against itself): 0.7417.

## P2 help desk

| Approach | Runs | Median cost ($) | Median time (min) | Median total tokens (M) | Median output tokens (k) | Median rounds | Mean held-out tests rejected (of 12) | Mean joint configurations rejected | Runs with exact held-out logic | Median distance to true model (× noise floor) |
|---|---|---|---|---|---|---|---|---|---|---|
| Validation as feedback (ours) | 3 | 0.064 | 12.9 | 1.35 | 51 | 3 | 0.67 | 0.67 (1/3, 1/3, 0/3) | 3 of 3 | 2.16 |
| LLM review (logs, outputs and code) | 3 | 0.825 | 23.8 | 11.05 | 234 | 8 | 5.33 | 2.33 (2/3, 3/3, 2/3) | 2 of 3 | 2.37 |

| Run | Rounds | Ended | Cost ($) | Time (min) | Total tokens (M) | Output tokens (k) | Held-out tests rejected (of 12) | Joint configurations rejected | Held-out logic mismatch steps | Input streams rejected | Distance to true model (W2; × noise floor) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| shared first model (round 1 of every run) | – | – | 0.038 | – | – | – | 12 | 3/3 | 1750 | 15 | 1.4388 |
| P09U_L1_twofix_rep1 | 3 | own report clean | 0.052 | 10.1 | 1.11 | 40 | 1 | 1/3 | 0 | 12 | 0.8578 (2.162×) |
| P09U_L1_twofix_rep2 | 3 | own report clean | 0.064 | 12.9 | 1.35 | 51 | 1 | 1/3 | 0 | 12 | 0.8697 (2.192×) |
| P09U_L1_twofix_rep3 | 4 | own report clean | 0.096 | 19.9 | 2.40 | 76 | 0 | 0/3 | 0 | 1 | 0.4576 (1.154×) |
| P09U_L1_reviewc_rep1 | 8 | max rounds | 0.825 | 23.8 | 11.05 | 234 | 2 | 2/3 | 0 | 4 | 0.9371 (2.362×) |
| P09U_L1_reviewc_rep2 | 2 | own report clean | 0.047 | 4.0 | 0.82 | 38 | 12 | 3/3 | 149 | 15 | 1.1362 (2.864×) |
| P09U_L1_reviewc_rep3 | 8 | max rounds | 2.610 | 29.0 | 17.30 | 281 | 2 | 2/3 | 0 | 4 | 0.9412 (2.373×) |

Distance to the true model: mean over the held-out periods kept (240/240; a period is skipped when an output of the true model is undefined), R = 100 draws per period. Noise floor (true model against itself): 0.3967.

## P3 repair shop

| Approach | Runs | Median cost ($) | Median time (min) | Median total tokens (M) | Median output tokens (k) | Median rounds | Mean held-out tests rejected (of 12) | Mean joint configurations rejected | Runs with exact held-out logic | Median distance to true model (× noise floor) |
|---|---|---|---|---|---|---|---|---|---|---|
| Validation as feedback (ours) | 3 | 0.050 | 7.3 | 1.27 | 46 | 2 | 2.00 | 0.00 (0/3, 0/3, 0/3) | 3 of 3 | 1.32 |
| LLM review (logs, outputs and code) | 3 | 0.352 | 13.1 | 8.17 | 131 | 8 | 2.67 | 1.67 (2/3, 1/3, 2/3) | 0 of 3 | 1.45 |

| Run | Rounds | Ended | Cost ($) | Time (min) | Total tokens (M) | Output tokens (k) | Held-out tests rejected (of 12) | Joint configurations rejected | Held-out logic mismatch steps | Input streams rejected | Distance to true model (W2; × noise floor) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| shared first model (round 1 of every run) | – | – | 0.034 | – | – | – | 12 | 3/3 | 1331 | 10 | 2.6304 |
| P10_L1_twofix_rep1 | 2 | own report clean | 0.050 | 8.7 | 1.27 | 46 | 2 | 0/3 | 0 | 3 | 0.6602 (1.32×) |
| P10_L1_twofix_rep2 | 2 | own report clean | 0.033 | 6.4 | 0.84 | 27 | 2 | 0/3 | 0 | 3 | 0.6612 (1.322×) |
| P10_L1_twofix_rep3 | 3 | own report clean | 0.071 | 7.3 | 1.70 | 63 | 2 | 0/3 | 0 | 3 | 0.6659 (1.331×) |
| P10_L1_reviewc_rep1 | 8 | max rounds | 0.352 | 13.1 | 8.17 | 131 | 5 | 2/3 | 207 | 3 | 0.8093 (1.618×) |
| P10_L1_reviewc_rep2 | 8 | max rounds | 0.725 | 23.5 | 10.66 | 214 | 1 | 1/3 | 207 | 0 | 0.7119 (1.423×) |
| P10_L1_reviewc_rep3 | 3 | own report clean | 0.087 | 8.2 | 2.15 | 67 | 2 | 2/3 | 207 | 2 | 0.7231 (1.445×) |

Distance to the true model: mean over the held-out periods kept (138/240; a period is skipped when an output of the true model is undefined), R = 100 draws per period. Noise floor (true model against itself): 0.5003.

## P4 clinic

| Approach | Runs | Median cost ($) | Median time (min) | Median total tokens (M) | Median output tokens (k) | Median rounds | Mean held-out tests rejected (of 12) | Mean joint configurations rejected | Runs with exact held-out logic | Median distance to true model (× noise floor) |
|---|---|---|---|---|---|---|---|---|---|---|
| Validation as feedback (ours) | 3 | 0.021 | 4.0 | 0.62 | 16 | 2 | 0.00 | 0.00 (0/3, 0/3, 0/3) | 3 of 3 | 1.24 |
| LLM review (logs, outputs and code) | 3 | 1.120 | 24.4 | 11.05 | 217 | 8 | 1.67 | 0.00 (0/3, 0/3, 0/3) | 1 of 3 | 2.12 |

| Run | Rounds | Ended | Cost ($) | Time (min) | Total tokens (M) | Output tokens (k) | Held-out tests rejected (of 12) | Joint configurations rejected | Held-out logic mismatch steps | Input streams rejected | Distance to true model (W2; × noise floor) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| shared first model (round 1 of every run) | – | – | 0.031 | – | – | – | 12 | 3/3 | 990 | 6 | 1.5626 |
| P11_L1_twofix_rep1 | 2 | own report clean | 0.021 | 2.5 | 0.63 | 14 | 0 | 0/3 | 0 | 7 | 0.2782 (1.243×) |
| P11_L1_twofix_rep2 | 2 | own report clean | 0.021 | 4.4 | 0.41 | 17 | 0 | 0/3 | 0 | 7 | 0.2724 (1.217×) |
| P11_L1_twofix_rep3 | 2 | own report clean | 0.022 | 4.0 | 0.62 | 16 | 0 | 0/3 | 0 | 7 | 0.279 (1.247×) |
| P11_L1_reviewc_rep1 | 8 | max rounds | 1.120 | 24.4 | 14.45 | 234 | 3 | 0/3 | 50 | 7 | 0.4952 (2.213×) |
| P11_L1_reviewc_rep2 | 2 | own report clean | 0.063 | 4.9 | 1.55 | 46 | 1 | 0/3 | 50 | 7 | 0.4741 (2.119×) |
| P11_L1_reviewc_rep3 | 8 | max rounds | 1.470 | 24.9 | 11.05 | 217 | 1 | 0/3 | 0 | 7 | 0.2883 (1.289×) |

Distance to the true model: mean over the held-out periods kept (76/240; a period is skipped when an output of the true model is undefined), R = 100 draws per period. Noise floor (true model against itself): 0.2237.

## P5 warehouse

| Approach | Runs | Median cost ($) | Median time (min) | Median total tokens (M) | Median output tokens (k) | Median rounds | Mean held-out tests rejected (of 12) | Mean joint configurations rejected | Runs with exact held-out logic | Median distance to true model (× noise floor) |
|---|---|---|---|---|---|---|---|---|---|---|
| Validation as feedback (ours) | 3 | 0.068 | 14.3 | 1.62 | 59 | 3 | 0.00 | 0.00 (0/7, 0/7, 0/7) | 3 of 3 | 1.22 |
| LLM review (logs, outputs and code) | 3 | 0.188 | 9.0 | 2.81 | 104 | 3 | 2.00 | 2.67 (4/7, 0/7, 4/7) | 0 of 3 | 1.77 |

| Run | Rounds | Ended | Cost ($) | Time (min) | Total tokens (M) | Output tokens (k) | Held-out tests rejected (of 12) | Joint configurations rejected | Held-out logic mismatch steps | Input streams rejected | Distance to true model (W2; × noise floor) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| shared first model (round 1 of every run) | – | – | 0.039 | – | – | – | 10 | 7/7 | 3239 | 9 | 3.4591 |
| P12_L1_twofix_rep1 | 3 | own report clean | 0.068 | 14.3 | 1.62 | 53 | 0 | 0/7 | 0 | 5 | 0.7234 (1.234×) |
| P12_L1_twofix_rep2 | 3 | own report clean | 0.068 | 12.7 | 1.50 | 59 | 0 | 0/7 | 0 | 5 | 0.7161 (1.221×) |
| P12_L1_twofix_rep3 | 3 | own report clean | 0.076 | 14.3 | 1.92 | 59 | 0 | 0/7 | 0 | 5 | 0.7142 (1.218×) |
| P12_L1_reviewc_rep1 | 2 | own report clean | 0.148 | 9.0 | 2.40 | 104 | 3 | 4/7 | 678 | 6 | 1.0442 (1.781×) |
| P12_L1_reviewc_rep2 | 3 | own report clean | 0.188 | 10.5 | 3.50 | 114 | 0 | 0/7 | 678 | 5 | 0.7109 (1.212×) |
| P12_L1_reviewc_rep3 | 3 | own report clean | 0.246 | 7.0 | 2.81 | 73 | 3 | 4/7 | 1472 | 9 | 1.0386 (1.771×) |

Distance to the true model: mean over the held-out periods kept (186/240; a period is skipped when an output of the true model is undefined), R = 100 draws per period. Noise floor (true model against itself): 0.5864.

