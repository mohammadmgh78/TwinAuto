# P07 case 1: usage and accuracy

Accuracy is scored the same way for both arms (step replay and the 14 output tests); arm B never sees it.

| | A: our framework | B: LLM review |
|---|---|---|
| Rounds | 2 | 2 |
| Total time (min) | 25.8000 | 20.4000 |
| Input tokens (not cached) | 102 | 160 |
| Output tokens | 91,473 | 144,547 |
| of which thinking | 50,494 | 75,477 |
| Cache-read tokens | 2,520,652 | 3,333,793 |
| Cache-write tokens | 162,645 | 215,083 |
| Cost ($) | 0.1035 | 0.1486 |
| API calls | 51 | 80 |
| Tool calls | 53 | 86 |
| Logic mismatches by round (days 1-15) | 143, 0 | 143, 159 |
| Output tests rejected by round (of 14) | 2, 0 | 1, 0 |
| Held-out logic mismatches | 0 | 149 |
| Held-out output tests rejected (of 14) | 0 | 1 |
| Held-out CRPS / true model (y1, y2) | 0.993, 1.001 | 0.980, 0.992 |

## Every step of the sequence

| Run | Seq | Round | Actor | Input | Output | Cache read | Cache write | Cost ($) | Time (s) | Tool calls | Logic mismatches | Tests rejected | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A | 1 | 1 | collector | 18 | 16,382 | 190,554 | 28,826 | 0.0159 | 135.7 | 9 |  |  |  |
| A | 2 | 1 | builder | 44 | 35,556 | 938,137 | 54,237 | 0.0380 | 283.3 | 22 |  |  |  |
| A | 3 | 1 | test |  |  |  |  |  | 343.2 |  | 143 | 2 | problems |
| A | 4 | 2 | collector | 28 | 30,558 | 950,754 | 54,453 | 0.0357 | 184.6 | 13 |  |  |  |
| A | 5 | 2 | builder | 12 | 8,977 | 441,207 | 25,129 | 0.0139 | 82.2 | 9 |  |  |  |
| A | 6 | 2 | test |  |  |  |  |  | 512.5 |  | 0 | 0 | clean |
| B | 1 | 1 | collector | 18 | 11,806 | 179,981 | 23,562 | 0.0124 | 89.5 | 9 |  |  |  |
| B | 2 | 1 | builder | 18 | 31,409 | 313,265 | 45,244 | 0.0279 | 162.9 | 13 |  |  |  |
| B | 3 | 1 | free runs |  |  |  |  |  | 3.5 |  |  |  |  |
| B | 4 | 1 | reviewer | 64 | 41,940 | 1,053,726 | 57,430 | 0.0430 | 541.1 | 32 | 143 | 1 | PROBLEMS FOUND |
| B | 5 | 2 | collector | 26 | 28,674 | 594,458 | 39,323 | 0.0281 | 186.8 | 12 |  |  |  |
| B | 6 | 2 | builder | 14 | 20,922 | 490,230 | 35,352 | 0.0224 | 118.6 | 9 |  |  |  |
| B | 7 | 2 | free runs |  |  |  |  |  | 3.0 |  |  |  |  |
| B | 8 | 2 | reviewer | 20 | 9,796 | 702,133 | 14,172 | 0.0148 | 107.1 | 11 | 159 | 0 | NO PROBLEM FOUND |
