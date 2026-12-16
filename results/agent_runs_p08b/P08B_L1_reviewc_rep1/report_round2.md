# Review of round 2

## Problems found

### 1. The model balks far too rarely, for both classes (`model/sim/simulator.py` input and service parameters)

**What the model does.** Calls are generated from Poisson processes with `lambda_P = 0.2747/min` and `lambda_S = 0.4376/min` (`params.json`), and service is lognormal with `mu = 0.9966`, `sigma = 0.5299`. The balk rules (`_BALK_THRESHOLD`: 8 for Premium, 5 for Standard) are applied to the queue at arrival. With these inputs the model's queue is shorter than the real one, so it reaches the balk thresholds much less often.

**What the real system does.** The real centre balks far more Standard calls (about 18 per day) than the model does, and it balks only 4 Premium calls in 15 days. I did not measure the real queue length directly, so I cannot say how often the real queue reaches 5 or 8.

**Evidence.**
- Balks in 15 real days (`data/events.csv`): 266 Standard (8.4% of 3,151 Standard calls) and 4 Premium (0.2% of 1,978). Real balks per day: about 17.7 Standard and 0.27 Premium.
- Balks in the round-2 model, 10 runs × 15 days (`model_results/round2/events.csv`): 820 Standard and 5 Premium. Per run-day: about 5.5 Standard and 0.03 Premium. So the model balks about 3 times less often for Standard calls, and about 8 times less often for Premium calls.
- Poisson check: the 4 real Premium balks compared with the model's expected 0.5 per 15 days is very unlikely under the model. The Standard gap (266 real vs 82 expected per 15 days) is also very large.
- Examples of real Standard balks in clusters: day 1, 317.2–318.9 min (4 Standard balks, with the Standard queue at 5 or more); day 1, 394 and 403 min; day 4, 315–342 min (about 20 balks). Real `y4` in day 1, period 10 (300–330 min) is 0.235. The model's `y4` is 0.0 in that period of run 1 of round 2.
- The model's total call stream matches the data: the model's arrivals plus balks are 342.5 per day against 342.1 per day in the real data (5,129 calls in 15 days). Per-day real call counts (322, 325, 340, 348, 312, 341, 382, 321, 345, 356, 332, 337, 334, 339, 395) show mild overdispersion relative to Poisson (variance about 1.4 times the mean), but not enough on its own to explain the gap. So the shortfall is in the queue, not in the arrival totals.
- Starts: real 4,858 over 15 days (324 per day); model 50,465 over 150 run-days (336 per day). The model admits about 4% more calls than the real centre, which is exactly the balk gap.

**What I could not establish.** I did not establish the cause from the code and results. The likely suspects are:
- The service parameters. `fit.py` reads `data/history.jsonl`, which is not in `data/` (it has `events.csv` only), so `params.json` cannot be reproduced from the data folder. `params.json` is unchanged from round 1. Its counts match `data/events.csv` (1,978 Premium, 3,151 Standard, 4,858 services), but `mu` and `sigma` are not verified. My rough check of the first 10 real service times on day 1 (log-mean 0.78, against the model's 0.997; n = 10, not significant) does not decide the question.
- Real Premium waits. In day 1, real Premium callers waited 5–9 minutes at 313–326 min (callers 212, 214, 215, 216), while the model's day-level mean `y1` looked lower than the real one in the days I compared (day 1: real 1.36, model 0.70; day 3: real 1.40, model 0.54; day 2: both about 0.69). Four days is too few to call this a finding.

**What the rule should be.** Rebuild the input model from `data/events.csv` before the next round. Compute the service time of each call as `depart − start` for the same `id` and `server`, fit `mu` and `sigma` on those values, and write the result to `params.json`. Make `fit.py` read `events.csv` (or add the conversion of `events.csv` to the `history.jsonl` format). Then compare the balk rates per class and the mean waits `y1` and `y2` over all 15 days with the real ones. The balk rates per class should be within sampling error of the real rates (Standard about 18 per day, Premium about 0.3 per day).

## What I checked

- **Round-1 fix** (`simulator.py` line 169): an agent is now freed when its call ends (`busy[dep_k] = None`). The round-2 events show the agents restarting straight after a departure, e.g. day 1 `4.168278 depart 1` followed by `4.168278 start 4 server 1`, and `9.273806 arrive 7` followed at once by `start 7 server 1`. The round-1 stuck-agent problem is gone.
- **Dispatch rules** (`simulator.py` lines 130–149), checked against the real day 1 at 312–326 min: at 315.22 agent 2 took Premium 211 (Standard 209 had waited 3.05 min, under 5 min); at 317.65 agent 3 took Standard 209 (waited 5.48 min, over 5 min); at 319.13 agent 3 took Premium 212 (Standard 213 had waited 4.84 min). These are the rules in `documents/user_prompt.md` and the code applies them correctly.
- **Balk thresholds** (line 179): balk when `len(queue) >= 8` (Premium) or `>= 5` (Standard). Real balk at 317.20 (Standard 217, with about 6 waiting) is consistent.
- **Arrival stream**: the model's total calls per day (342.5) match the real total (342.1). Arrivals per half day are similar: real 2,369 (first 240 min) and 2,490 (last 240 min); model 25,425 and 25,122 per 150 run-days (169.5 and 167.5 per run-day, against 157.9 and 166.0 real per day). The model's first half is about 7% higher, which is within what the Poisson noise of 15 days could produce, so I do not count it as a problem.
- **Lognormal service and Poisson arrivals** are implemented as the documents describe (`simulator.py` lines 22–35, 87–100, 113).
- **Not checked**: the actual lognormal parameters (see problem 1), the period-by-period `y1`–`y4` agreement across all 2,400 model rows (I compared only aggregates and a sample), and any time-of-day effects beyond the first/second half split.

VERDICT: PROBLEMS FOUND
