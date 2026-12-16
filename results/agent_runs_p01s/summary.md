# Arms compared, set p01s

A = replay (our test), B = review (LLM reviewer). Medians per run.

| Level | Arm | Correct and stopped | False done | Rounds | Wall min | Checker min | Cost $ | Input | Output | of which thinking | Cache read | Cache write |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | A | 3/3 | 0 | 2, 2, 2 | 10.0 | 4.4 | 0.067 | 74.0 | 62,383 | 35,156 | 1,392,047 | 111,200 |
| 1 | B | 3/3 | 0 | 2, 2, 2 | 9.9 | 4.3 | 0.114 | 124 | 103,106 | 54,326 | 2,709,995 | 178,104 |
| 2 | A | 2/3 | 0 | 2, 2, 8 | 8.0 | 2.2 | 0.077 | 74.0 | 74,923 | 43,116 | 1,526,800 | 123,796 |
| 2 | B | 3/3 | 0 | 2, 2, 2 | 9.7 | 4.5 | 0.118 | 132 | 105,223 | 52,541 | 2,849,828 | 184,621 |
| 3 | A | 3/3 | 0 | 2, 2, 2 | 11.0 | 4.2 | 0.071 | 68.0 | 67,114 | 40,446 | 1,361,324 | 116,711 |
| 3 | B | 3/3 | 0 | 2, 2, 2 | 12.3 | 6.6 | 0.130 | 140 | 117,715 | 62,461 | 3,008,740 | 205,934 |
| all | A | 8/9 | 0 | 2.0 | 10.0 | 4.2 | 0.071 | 74.0 | 66,715 | 40,446 | 1,392,047 | 116,621 |
| all | B | 9/9 | 0 | 2.0 | 10.4 | 4.7 | 0.118 | 130 | 105,223 | 54,326 | 2,849,828 | 184,621 |

| Agent | Arm | Cost $ | Input | Output | Thinking | Cache read | Cache write |
|---|---|---|---|---|---|---|---|
| collector | A | 0.0414 | 40.0 | 40,900 | 22,724 | 806,801 | 61,603 |
| collector | B | 0.0343 | 40.0 | 32,926 | 18,826 | 713,553 | 52,187 |
| builder | A | 0.0315 | 30.0 | 27,984 | 17,645 | 595,684 | 57,151 |
| builder | B | 0.0354 | 32.0 | 32,436 | 18,212 | 743,312 | 58,746 |
| reviewer | B | 0.0529 | 54.0 | 45,510 | 19,274 | 1,340,556 | 76,728 |

Mann-Whitney two-sided p-values (A against B, all 9 runs per arm; levels are mixed, so these are descriptive):

- wall_min: A median 9.953, B median 10.45, ratio B/A 1.05, p = 0.377
- checker_min: A median 4.208, B median 4.74, ratio B/A 1.13, p = 0.112
- cost_usd: A median 0.07134, B median 0.118, ratio B/A 1.65, p = 0.006
- input_tokens: A median 74, B median 130, ratio B/A 1.76, p = 0.001
- output_tokens: A median 6.672e+04, B median 1.052e+05, ratio B/A 1.58, p = 0.000
- thinking_tokens: A median 4.045e+04, B median 5.433e+04, ratio B/A 1.34, p = 0.001
- cache_read_tokens: A median 1.392e+06, B median 2.85e+06, ratio B/A 2.05, p = 0.006
- cache_write_tokens: A median 1.166e+05, B median 1.846e+05, ratio B/A 1.58, p = 0.002
- api_calls: A median 37, B median 65, ratio B/A 1.76, p = 0.001
- tool_calls: A median 38, B median 72, ratio B/A 1.89, p = 0.000

Our test per run (A, median): step replay 2.20 s wall, 0.00 s CPU; output tests 240 s wall, 0 s CPU.

Totals: A $0.72, B $1.09; wall-clock sum A 91 min, B 97 min.