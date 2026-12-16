I wrote `reports/round2.md`. The round-1 stuck-agent bug is fixed, but the round-2 model still balks far too rarely, so it does not reproduce the real centre.

- **Fixed:** agents are now freed when a call ends (`simulator.py` line 169). The round-2 events show agents restarting straight after a departure. The dispatch rules match the real day-1 cases I checked, around 312–326 minutes.
- **Problem: too few balks.** Real data over 15 days has 266 Standard balks (about 18 per day) and 4 Premium balks. The model over 150 run-days has 820 Standard balks (about 5.5 per day) and 5 Premium balks. The total call stream matches (342.5 per day in the model against 342.1 real), so the gap is in the queue, not the arrivals.
- **Cause not established.** The most likely suspect is the service parameters. `fit.py` reads `data/history.jsonl`, which does not exist, so `params.json` (unchanged from round 1) cannot be reproduced from the data. I could not check `mu` and `sigma` by reading. The report recommends rebuilding the fit from `events.csv` and re-checking the balk rates and mean waits.

Two claims in the report are weaker than the rest. The Premium-wait comparison rests on four days, and the per-day service check rests on 10 calls.

VERDICT: PROBLEMS FOUND