# Review of round 1

## Problems found

### 1. Picks start at once in the model; in the real warehouse they wait about 6 minutes

- **What the model does.** A free picker takes the first waiting order immediately. `simulator.py:136-148` (`offer`) runs at every arrival, pick end and pack end, and starts a picker on the queue head at that instant. In `model_results/round1/events.csv` every arrival is followed at the same time by a picker `start`, so the pick wait is 0. Examples in run 1, day 1: order 1 arrives 3.10 and starts 3.10; order 2 arrives 8.71 and starts 8.71; order 3 arrives 12.53 and starts 12.53.
- **What the real system does.** Picking does not start when a picker is free. Real orders wait about 6 minutes from arrival, even when a picker is idle:
  - Day 1, order 3 arrives 12.01. Picker 1 is free at 15.02 (`depart,1,1`), and no other order is ahead of it. It starts at 18.01.
  - Day 1, order 4 arrives 15.00. Picker 2 is free at 15.80 (`depart,2,2`), and it starts at 21.00.
  - Day 1, order 6 arrives 33.19. Picker 2 has been idle since 26.22, and order 6 starts at 39.19 on picker 1.
  - In day 1, orders 1, 2, 3, 4, 5 and 6 all start exactly 6.00 minutes after arrival.
  - The pack queue does not explain these waits. In each case it is empty or holds one order, so the limit of 4 is not reached.
- **Evidence from the outputs.**
  - Real `y1` (mean pick wait): 199 of 240 periods have a mean of at least 5 minutes, 47 periods are exactly 6.0, and the lowest is 4.02.
  - Model `y1`: 2,219 of 2,400 run-day-period results are below 5 minutes, and most are 0.0 to 2. Only 174 are 5 or more.
- **Knock-on differences.** Real `y2` (mean time from arrival to end of packing) averages roughly 13 minutes; the model's averages roughly 9. Real `y4` (orders waiting to be picked) is typically 1 to 1.5; the model's is typically 0.1 to 0.3. Both gaps are what the missing wait would produce, so they should close once the wait is fixed. I did not separately verify the pack-queue limit against busy real periods.
- **Exceptions in the real data.** Some real picks start earlier than 6 minutes. Seven of the roughly 105 day-1 orders waited 1.8 to 5.8 minutes: orders 7, 8, 14, 15, 18, 21 and 22. Each of these starts at the same instant as another order's arrival (orders 9, 10, 16, 17, 20, 23 and 24). That pattern does not hold everywhere: order 4 was still waiting at 19.20, when order 5 arrived, and it started only at 21.00. So the exact rule is not settled by my reading.
- **What the rule should be.** The most likely rule supported by the evidence is that an order cannot be started by a picker until about 6 minutes after it arrives. Among the orders that are eligible, the free picker takes the one that has waited longest, subject to the pack-queue limit. The collector should check this against the real mechanism, since the seven early starts above contradict a hard 6-minute floor. Recording this decision in `conversation.md` under the decision maker's note is also needed, because it overrides `user_prompt.md`.

### 2. Minor: the model's event log has no picker `depart` rows

- The real `events.csv` has `depart` rows for servers 1 and 2 (for example `15.022223,depart,1,1`).
- The model's `events.csv` has `depart` rows only for server 3 (`simulator.py:212`).
- `CLAUDE.md` says a picked order joins the pack queue "with no separate event". The real log contains picker `depart` rows anyway, so the output format should match the real log. The collector should decide which format is intended.

## What I checked

- **Arrivals.** The model draws arrivals from a Poisson process with one rate per 30-minute period (`simulator.py:161-179`). The rates match the real data: there are 75 real arrivals in period 0 over 15 days (fitted rate 0.1667/min × 30 × 15 = 75), and 133 in period 3 (fitted 133). Total volume also matches: about 105 orders per day in the real log, and about 106 per day in the model's log.
- **Order sizes.** The model draws sizes from the pooled empirical distribution (`fit.py`, `simulator.py:177`). I did not check the fitted probabilities, because `history.jsonl`, which `fit.py` reads, is not in `data/`.
- **Pick times.** Pick times are lognormal with one fit over all picks (`fit.py`; `params.json` gives mu = 1.421, sigma = 0.454, mean about 4.6 minutes). Spot checks of real start-to-end pick times on day 1 gave 2.6 to 6.9 minutes, which is consistent. I did not check the full fit.
- **Pack times.** Pack times are exponential with rate 0.398 per minute (mean about 2.5 minutes), as the description says. Real day-1 pack times in spot checks were about 0.9 to 3.1 minutes, which is consistent.
- **Queue and dispatch logic.** The pick queue and the pack queue are both first come, first served (`simulator.py:115`, `127`). The offer order is Picker 1, Picker 2, packer, repeated until nothing starts (`simulator.py:136-148`). The pick-start limit counts only the pack queue, not the order being packed, so the code matches the description.
- **Output definitions.** `y1` to `y4` in `simulator.py:226-233` match the definitions in `CLAUDE.md`.
- **Not checked.** Whether the pack-queue limit behaves correctly in busy real periods (for example day 8, periods 4 to 7, where real waits reach 26 minutes). The fitted parameters, since `history.jsonl` is not available. I could not run the model, so all numbers come from reading and from line counts with search.

VERDICT: PROBLEMS FOUND
