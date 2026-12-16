The round-1 report is at `reviewer/reports/round1.md`. The simulator's Server 2 overflow threshold is wrong: the code and the description use 5 waiting customers, but the real help desk starts Server 2 with 3.

- **Evidence:** Server 2 starts in the log at 3, 4, 5 and 6 waiting (739, 153, 98 and 81 starts), never fewer. It is never idle with 3 or more waiting.
- **Effect:** With the threshold at 5, the builder's code matches the real event sequence in 76 of 240 periods. With the threshold at 3, the same code matches all 240 periods exactly, including `y1`, `y2` and balks.
- **Rule:** When Server 2 is idle and at least 3 customers are waiting, it starts the one at the front of the queue.

Everything else I checked matches the real system: the same-instant order, capacity 8 and balking, Server 1 behaviour, the output definitions, partial windows (720 tested), the arrival rates (including balkers), and the lognormal service fit. The report's "What I checked" section lists these and the two things the data cannot test: the `total = None` branch of the in-service residual draw, and whether Server 2 is checked on Server 1 completions.

The builder's code and files are unchanged. My scripts are in `reviewer/tmp/`.

VERDICT: PROBLEMS FOUND