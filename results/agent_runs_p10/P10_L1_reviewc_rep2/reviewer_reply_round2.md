I wrote `reports/round2.md`. The round-1 re-queue bug is fixed, but the model's job-type mix does not match the real shop.

**Problems found**

1. **Job-type mix (`simulator.py:141`).** The model draws each arrival's type uniformly, one third each, as `user_prompt.md` says. The real shop does not: of 1,254 real arrivals, 485 were type A (38.7%), 501 type B (40.0%) and 268 type C (21.4%). Type C is about 9 standard errors below one third. The rule should use the observed shares, which are 0.387 for A, 0.400 for B and 0.214 for C. This is a change to the description, so under the decision maker's note the collector should record it in `conversation.md`. I did not write that file, since it belongs to the collector.

2. **`fit.py` still reads `history.jsonl` (carried over from round 1).** That file is not in `data/`, so the fit cannot be reproduced from the supplied data. `params.json` is unchanged from round 1.

**What checks out:** the round-1 bug is fixed. Departures are no longer re-queued, and starts exceed departures by only 143 over 150 simulated days, about one job in service at each day's end. I traced the dispatch order and type-C priority against real examples, and the arrival rate matches the real data.

**Possible knock-on effect:** Technician 3 takes 28.7% of starts in the model against 25.0% in the real data. I have not shown that the type mix causes this, only that the mix is wrong.

**Not checked:** the per-type service parameters against the real repairs, and the harness that carries state between periods, since it is not in `model/sim/`.

VERDICT: PROBLEMS FOUND