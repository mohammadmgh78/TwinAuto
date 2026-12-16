I wrote `reports/round1.md`. The round 1 simulator follows the description, so both problems are in the description (`description/round1.md`, Server 2 rules), not in the builder's code.

1. **Server 2 threshold is 3, not 5.** Server 2 never started with exactly 2 waiting (1,115 checks), and every check with 3 or more waiting and Server 2 idle led to a start.
2. **Server 2 takes the front of the queue, not the back.** All 1,071 Server 2 starts took the customer who had waited longest.

Replayed on the 240 recorded periods, the round 1 simulator's event log differs from the real one in 164 periods. Over whole simulated days it gives 13.1 balks per day against 7.6 real, and it understates Server 2's busy fraction. A scratch copy in `tmp/` with only those two rules changed reproduces all 240 periods exactly. The report records the rest of the logic as checked: capacity and balking, the outputs, the service and arrival inputs, and the conditional remaining-service draw.

I did not run the simulator with the builder's own `fit.py` on the data; I called its `fit()` function and it reproduces `params.json`. I also did not test exponential inter-arrival times separately; the report says so.

VERDICT: PROBLEMS FOUND