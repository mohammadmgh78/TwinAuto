# Arms compared, set p06

A = replay (our test), B = review (LLM reviewer). Medians per run.

| Level | Arm | Correct and stopped | False done | Rounds | Wall min | Checker min | Cost $ | Input | Output | of which thinking | Cache read | Cache write |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | A | 3/3 | 0 | 2, 2, 2 | 12.7 | 7.3 | 0.066 | 68.0 | 65,570 | 38,322 | 1,224,656 | 114,892 |
| 1 | B | 3/3 | 0 | 2, 2, 2 | 10.2 | 4.7 | 0.121 | 138 | 106,782 | 50,140 | 3,010,301 | 188,237 |
| 2 | A | 3/3 | 0 | 3, 3, 3 | 14.4 | 6.6 | 0.112 | 120 | 92,754 | 47,003 | 3,323,267 | 163,160 |
| 2 | B | 3/3 | 0 | 2, 2, 2 | 13.4 | 6.1 | 0.169 | 170 | 146,969 | 73,366 | 4,223,283 | 232,871 |
| 3 | A | 3/3 | 0 | 3, 3, 3 | 13.0 | 4.6 | 0.122 | 124 | 99,690 | 51,343 | 3,674,936 | 177,410 |
| 3 | B | 3/3 | 0 | 3, 4, 2 | 18.3 | 10.0 | 0.485 | 228 | 182,846 | 89,180 | 7,805,814 | 314,874 |
| all | A | 9/9 | 0 | 3.0 | 13.0 | 7.0 | 0.112 | 120 | 92,754 | 47,003 | 3,254,689 | 163,160 |
| all | B | 9/9 | 0 | 2.0 | 13.2 | 6.1 | 0.169 | 170 | 140,796 | 65,798 | 4,223,283 | 232,871 |

| Agent | Arm | Cost $ | Input | Output | Thinking | Cache read | Cache write |
|---|---|---|---|---|---|---|---|
| collector | A | 0.0533 | 52.0 | 48,816 | 25,932 | 1,277,244 | 77,392 |
| collector | B | 0.0356 | 42.0 | 33,669 | 17,066 | 758,668 | 53,074 |
| builder | A | 0.0525 | 64.0 | 39,059 | 20,142 | 1,738,985 | 81,218 |
| builder | B | 0.0480 | 44.0 | 42,282 | 19,146 | 1,212,659 | 72,516 |
| reviewer | B | 0.0753 | 74.0 | 57,947 | 27,013 | 2,080,011 | 94,606 |

Mann-Whitney two-sided p-values (A against B, all 9 runs per arm; levels are mixed, so these are descriptive):

- wall_min: A median 12.97, B median 13.16, ratio B/A 1.01, p = 0.724
- checker_min: A median 6.972, B median 6.068, ratio B/A 0.87, p = 0.930
- cost_usd: A median 0.1118, B median 0.1689, ratio B/A 1.51, p = 0.013
- input_tokens: A median 120, B median 170, ratio B/A 1.42, p = 0.004
- output_tokens: A median 9.275e+04, B median 1.408e+05, ratio B/A 1.52, p = 0.001
- thinking_tokens: A median 4.7e+04, B median 6.58e+04, ratio B/A 1.40, p = 0.005
- cache_read_tokens: A median 3.255e+06, B median 4.223e+06, ratio B/A 1.30, p = 0.077
- cache_write_tokens: A median 1.632e+05, B median 2.329e+05, ratio B/A 1.43, p = 0.001
- api_calls: A median 60, B median 85, ratio B/A 1.42, p = 0.004
- tool_calls: A median 58, B median 105, ratio B/A 1.81, p = 0.004

Our test per run (A, median): step replay 2.70 s wall, 2.60 s CPU; output tests 400 s wall, 386 s CPU.

Totals: A $0.96, B $2.43; wall-clock sum A 124 min, B 119 min.