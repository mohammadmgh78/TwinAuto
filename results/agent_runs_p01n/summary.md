# Arms compared, set p01n

A = replay (our test), B = review (LLM reviewer). Medians per run.

| Level | Arm | Correct and stopped | False done | Rounds | Wall min | Checker min | Cost $ | Input | Output | of which thinking | Cache read | Cache write |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | A | 3/3 | 0 | 2, 2, 2 | 10.7 | 4.8 | 0.077 | 70.0 | 68,227 | 38,324 | 1,527,888 | 118,615 |
| 1 | B | 3/3 | 0 | 2, 2, 2 | 9.3 | 4.0 | 0.114 | 132 | 102,093 | 51,000 | 2,681,610 | 182,970 |
| 2 | A | 3/3 | 0 | 3, 3, 3 | 12.1 | 5.6 | 0.088 | 90.0 | 77,415 | 43,413 | 2,080,825 | 144,200 |
| 2 | B | 3/3 | 0 | 2, 2, 2 | 11.9 | 5.7 | 0.131 | 140 | 117,492 | 62,507 | 3,215,298 | 204,114 |
| 3 | A | 3/3 | 0 | 3, 3, 3 | 11.4 | 5.3 | 0.086 | 84.0 | 77,530 | 37,835 | 1,882,601 | 143,729 |
| 3 | B | 3/3 | 0 | 2, 2, 2 | 11.3 | 5.9 | 0.121 | 134 | 114,810 | 58,552 | 2,861,362 | 193,748 |
| all | A | 9/9 | 0 | 3.0 | 11.4 | 5.4 | 0.079 | 84.0 | 75,130 | 39,923 | 1,882,601 | 134,346 |
| all | B | 9/9 | 0 | 2.0 | 11.3 | 5.3 | 0.128 | 134 | 117,486 | 58,552 | 2,873,731 | 198,751 |

| Agent | Arm | Cost $ | Input | Output | Thinking | Cache read | Cache write |
|---|---|---|---|---|---|---|---|
| collector | A | 0.0417 | 44.0 | 40,291 | 21,616 | 938,252 | 62,695 |
| collector | B | 0.0376 | 40.0 | 36,273 | 19,967 | 728,671 | 56,580 |
| builder | A | 0.0397 | 32.0 | 31,288 | 17,963 | 792,401 | 74,785 |
| builder | B | 0.0396 | 36.0 | 34,725 | 17,769 | 868,631 | 67,430 |
| reviewer | B | 0.0481 | 58.0 | 41,460 | 20,435 | 1,323,226 | 71,266 |

Mann-Whitney two-sided p-values (A against B, all 9 runs per arm; levels are mixed, so these are descriptive):

- wall_min: A median 11.36, B median 11.25, ratio B/A 0.99, p = 0.791
- checker_min: A median 5.398, B median 5.277, ratio B/A 0.98, p = 0.860
- cost_usd: A median 0.07909, B median 0.1283, ratio B/A 1.62, p = 0.006
- input_tokens: A median 84, B median 134, ratio B/A 1.60, p = 0.004
- output_tokens: A median 7.513e+04, B median 1.175e+05, ratio B/A 1.56, p = 0.001
- thinking_tokens: A median 3.992e+04, B median 5.855e+04, ratio B/A 1.47, p = 0.001
- cache_read_tokens: A median 1.883e+06, B median 2.874e+06, ratio B/A 1.53, p = 0.008
- cache_write_tokens: A median 1.343e+05, B median 1.988e+05, ratio B/A 1.48, p = 0.001
- api_calls: A median 42, B median 67, ratio B/A 1.60, p = 0.004
- tool_calls: A median 43, B median 74, ratio B/A 1.72, p = 0.006

Our test per run (A, median): step replay 2.10 s wall, 1.90 s CPU; output tests 314 s wall, 306 s CPU.

Totals: A $0.81, B $1.12; wall-clock sum A 105 min, B 100 min.