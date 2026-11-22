I've finished reviewing and am marking the model final. No structural change survived testing this round, so the model and the fitted `sim/params.json` are unchanged. The one known shortfall remains: simulated Premium waits are somewhat too low. In last round's validation the observed Premium mean wait fell inside the model's 90% range 82–84% of the time, against 89–90% for Standard.

**What I tested this round:**
- **Returning callers served first.** Callers who hung up and call back would go to the front of the queue. Results were inconsistent: it helped slightly with one random seed (error 5.72 → 5.59) and was clearly worse with another (5.28 → 5.86). I left it in `sim/simulator.py` as an option, switched off by default, with a note that the data don't support it.
- **Arrival model.** Arrival counts behave like Poisson within each half-hour (variance-to-mean ratio 0.98 for Premium, 0.91 for Standard), and arrival times are spread evenly within periods. Day-to-day totals vary no more than chance for Premium (ratio 0.62); Standard is a bit higher (1.60, mostly day 6), which is borderline with only 15 days. Poisson arrivals with a rate for each period stay.
- **Final interface test.** Using the default parameters from `sim/params.json`, the simulator handles a busy agent with unknown call length, a non-empty starting queue, and agent 2's break periods.

**What the final model contains:**
- 3 agents, with agent 2 not taking new calls between minute 150 and 210 of the day.
- The stated dispatch rule with a 3-minute cutoff, lowest-numbered free agent first.
- Lognormal call lengths: agent 3 is about 1.4× slower, and calls are about 1.45× longer when the customer waited at least 3 minutes.
- Standard customers hang up at a rate of 0.5 per minute; 75% call back after about 11 minutes on average and keep their original arrival time. Premium customers never hang up.
- Standard customers listed in the queue at the start of a period may already be away on a callback.
- Poisson arrivals with a separate rate for each period and class.

Files read since my last message: `data/history.jsonl` (through analysis scripts in `tmp/`).

FINAL