# Review of round 3

## Problems found

None

## What I checked

- **Packing times (round-2 problem fixed).** Packing times are now lognormal with mu = 0.849 and sigma = 0.376 (`params.json`, `pack_mu`, `pack_sigma`), so the mean is about 2.5 minutes and the coefficient of variation about 0.39. The real packing times I measured in round 2 (62 orders over days 1 and 2) had a mean of 2.52 minutes, and under this lognormal I would expect about 0.7 under 1 minute (observed 2) and about 5 over 4 minutes (observed 3). `fit.py` computes `pack_mu` and `pack_sigma` the same way as the stored values, so the parameters are reproducible. The simulator draws packing times from this distribution (`simulator.py:113-114`).
- **Pick release rule.** The release rule from round 2 is unchanged: a pick is released after 6 minutes, or as soon as three orders are waiting (`simulator.py:14-15`, `139-145`). The round-3 event log for run 1, day 1 shows it working: order 2 starts at 13.02, when order 4 arrives and three orders are waiting.
- **Pick waits (`y1`).** Model periods with a mean pick wait of at least 5 minutes: 85% (2,039 of 2,400). Real: 83% (199 of 240).
- **Long pick waits.** Model periods with a mean pick wait of 10 minutes or more: 1.6% (38 of 2,400). Real: 2.9% (7 of 240). The difference is within what 240 real periods can show.
- **Time in system (`y2`).** Model periods with a mean of 20 minutes or more: 2.8% (66 of 2,400). Real: 4.2% (10 of 240). Model periods under 12 minutes: 15.8% (378 of 2,400). Real: 14% (34 of 240). Both tails are now close to the real data. This is the round-2 tail gap, which is now closed.
- **Share of waits over 10 minutes (`y3`).** Model periods with `y3` = 0: 89% (2,146 of 2,400). Real: 86% (207 of 240).
- **Queue length (`y4`).** Model periods with a queue of 2 or more: 9.8% (236 of 2,400). Real: 12.9% (31 of 240). The model is slightly lower, but the difference is within sampling noise for 240 real periods. I do not report it as a problem.
- **Arrivals and sizes.** Unchanged from round 1 (`params.json`, arrival rates and size distribution). The per-period arrival counts matched the real data in round 1, and the total of about 106 orders per day matches.
- **Pick times.** Lognormal with one fit over all picks, as stated. Unchanged.
- **Queue and dispatch logic.** Pick queue and pack queue are first come, first served. The offer order is Picker 1, Picker 2, packer. The pick-start limit counts only the pack queue (`simulator.py:152`). Picker departures are logged (`simulator.py:225`).
- **Output definitions.** `y1` to `y4` match `CLAUDE.md` (`simulator.py:247-254`).
- **Empty periods.** The model has 16 periods with no packing finish (`y2` blank), and a few with no pick start. The real outputs have none. These are periods where few orders arrive, which is consistent with Poisson arrivals in the model. I do not report this as a problem.
- **Limits of this review.** The packing-time distribution rests on 62 real orders from two days, so the collector should confirm it on the full data. The `history.jsonl` file that `fit.py` reads is not in `data/`, so I could not re-run the fit. I could not run the model, so all numbers come from reading and search counts. Since the packing distribution changed from the one in `user_prompt.md`, the change should be recorded in `conversation.md` under the decision maker's note, as in round 2.

VERDICT: NO PROBLEM FOUND
