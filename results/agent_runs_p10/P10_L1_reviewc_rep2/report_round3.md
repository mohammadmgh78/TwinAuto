# Review of round 3

## Problems found

### 1. Technician 3 takes a larger share of starts in the model than in the real shop (cause not established)

- **What the model does:** Technician 3 is offered work after Technicians 1 and 2 at every event, as `documents/user_prompt.md` says (simulator.py:76-88). Service times are one lognormal per type, the same for all technicians (params.json, `service`), and the same parameters are used for every server.
- **What the real shop does:** in the real data Technician 3 starts fewer jobs than the model does.
- **Evidence (starts by technician):**
  - Real, 1,245 starts over 15 days: Technician 1 533 (42.8%), Technician 2 401 (32.2%), Technician 3 311 (25.0%).
  - Round 3, 10 runs x 15 days, 12,458 starts: Technician 1 5,073 (40.7%), Technician 2 3,625 (29.1%), Technician 3 3,760 (30.2%).
  - The gap for Technician 3 is 5.2 points. With a binomial standard error of about 1.2 points on the real share, that is about 4 standard errors. Daily clustering in the real data would make the real standard error larger, so the true significance is lower than 4 standard errors, but the gap is still well beyond noise. Round 2 showed the same direction (28.7% for the model), so the gap did not come from the type mix alone: the type mix was corrected in round 3, and Technician 3's share went up, not down.
- **What is not established:** I have not identified the mechanism. Two explanations fit the direction of the gap, and I cannot tell them apart from the data I have:
  1. Technician 3's repairs take longer than the pooled lognormal implies, so it is busy longer and takes fewer jobs. This would contradict "the same for every technician" in `user_prompt.md`.
  2. Technician 3 is not available for some of the day (for example, a break). This would contradict "no breaks" in `user_prompt.md`.
- **What would settle it:** pair each real `start` with its `depart` (same id and server) and compare the mean and log-mean service time for Technician 3 with Technicians 1 and 2, by type. Then look for real periods in which a job waits while Technician 3 is idle, which would show it is unavailable. Until one of these is done, I cannot state the rule. The likely rule is either per-technician service times or a Technician 3 availability pattern, but this is a hypothesis.

### 2. `fit.py` still reads `history.jsonl`, which is not in `data/` (model/sim/fit.py:24) — carried over from rounds 1 and 2

- **What the code does:** `_read_history` opens `data_dir/history.jsonl`. This round added the type-probability estimate, but it still reads that file.
- **What is in the folder:** `data/` contains only `events.csv` and `outputs.csv`. The fit cannot be run on the supplied data, and the service-time parameters in `params.json` (unchanged since round 1) cannot be traced to `data/`.
- **What the rule should be:** estimate from `data/events.csv`. The type probabilities are the share of `arrive` events of each type. The arrival rate for period p is the number of arrivals with time in [30p, 30p+30) divided by (15 days x 30 min). A job's service time is its `depart` time minus its `start` time (same id and server), and mu and sigma for each type come from the logs of those service times.

## What I checked

- **Type-probability fix (params.json, simulator.py:142):** the type probabilities are now estimated from the data (A 0.387, B 0.400, C 0.214). The round-3 model draws types with `rng.choice(3, p=type_probs)`. The round-3 arrival types are A 4,771 (38.2%), B 5,131 (41.0%), C 2,601 (20.8%), against real A 38.7%, B 40.0%, C 21.4%. The mix now matches within noise, so the round-2 type-mix problem is resolved.
- **Arrival rate:** round 3 has 12,503 arrivals over 150 model days (83.4 per day), against 83.6 per day in the real data. The per-period rates in params.json are unchanged and matched the real counts for four periods in round 1 (51, 103, 129 and 41).
- **Round-1 re-queue bug (simulator.py:175):** still fixed. Round 3 has 12,458 starts and 12,299 departures. The gap of 159 is about one job in service at each day's end, and the real data has a similar gap (1,245 starts and about 1,226 departures).
- **Dispatch rules (simulator.py:67-88):** unchanged since round 2, and they match the spec: type C first, then the longest-waiting job; offers in order 1, 2, 3.
- **No breaks and no queue limit:** the code has no break logic and no queue cap, which matches the spec.
- **Output definitions (simulator.py:189-199):** unchanged and consistent with `data/outputs.csv`.
- **Not checked:** the per-type and per-technician service times against the real repairs (this needs pairing of 1,226 start and depart rows, which I could not do reliably by reading). The harness that runs the 15 days and carries state between periods (not in `model/sim/`). The per-period y1–y4 values against the real outputs, period by period.

VERDICT: PROBLEMS FOUND
