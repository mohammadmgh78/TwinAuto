# Round 3 review

## Problems found

None.

Caveats (not problems in the model's logic, but not fully verified; see "What I checked"):
- The round-3 repair-time model treats type-B repairs by Technician 3 as a separate lognormal group (`B3`, mu 2.68, sigma 0.88), and type-B repairs by Technician 2 with their own group (`B`, mu 2.37, sigma 0.46). The documents say one lognormal per type, the same for every technician. A split by technician is supported only by a small sample of the real log, so the collector should confirm it with a full fit to `data/events.csv` before the model is used.
- `model/sim/fit.py` reads `history.jsonl`, which is not in `data/`. I could not check that `params.json` comes from the real log.

## What I checked

- **Round-2 defect remains fixed:** finished jobs leave the shop (`simulator.py` line 185). Round 3 has 12,413 departures against 12,572 arrivals, one departure per job, with the rest still in service at day ends.
- **Arrivals:** 12,572 arrivals over 150 day-runs (83.8 per day), against 1,254 over 15 days in the real log (83.6 per day). The arrival code is unchanged.
- **Technician 3 share:** round 3 gives 3,044 of 12,562 repairs (24.2%). The real log gives 311 of 1,245 (25.0%). Round 2 was 28.7%, so the gap that I flagged in round 2 has closed. The real starts by technician are 533 (Technician 1), 401 (Technician 2) and 311 (Technician 3); the model's by-technician split was not counted in full.
- **Dispatch logic:** the only change to `simulator.py` since round 2 is the service-time key (`_service_key`, lines 22–26, 73, 107–108, 128). Eligibility (`CAN`), type-C-first selection, the 1-2-3 offer order, completion-before-arrival ordering, and the no-break behaviour are unchanged and match the description. The round-2 trace of run 1, day 1 agreed with these rules.
- **Outputs:** run 1, day 1 values are in the real range: y1 between 0 and 4.9 minutes, y2 between 0 and 0.4, y3 between 0 and 0.1, and y4 between 0 and 1.4. Real day 1 has y1 up to 20.8, y2 up to 1.0 and y4 up to 3.7. The model does not grow through the day.
- **B3 split (partial check):** I compared a sample of day-1 type-B repairs in the real log. Technician 3 repairs (such as job 4, 26.8 min; job 16, 37.0 min) look longer than Technician 2 repairs (such as job 1, 4.8 min; job 9, 13.4 min; job 14, 16.7 min). The sample is small (about 4 and 5 repairs) and the evidence is weak. I did not compute the full per-group fit.
- **Not verified:** the per-group repair-time parameters (see the caveat above) and the per-period arrival rates. The arrival-rate per period was not checked one by one against the real log.

VERDICT: NO PROBLEM FOUND
