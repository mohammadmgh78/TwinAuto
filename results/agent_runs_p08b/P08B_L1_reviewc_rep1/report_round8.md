# Review of round 8

## Problems found

### 1. The gamma mixing of arrivals is not supported by the data strongly enough, and its per-period shapes are too noisy to use (`model/sim/fit.py`, `_fit_shapes`, lines 83–102; `simulator.py` lines 96–100; `params.json` `k_P`, `k_S`)

**What the model does.** Round 8 replaces the Poisson arrivals of the documents with a gamma-mixed Poisson process. For each simulated period, each class draws a mixing factor `G ~ Gamma(k, 1/k)` (mean 1), and the arrival rate is `lambda × G`. The shape `k_{c,p}` is estimated per class and period from the sample mean `m` and variance `v` of the 15 daily counts: `k = m² / (v − m)` if `v > m`, otherwise infinite (plain Poisson, stored as `null`).

**What the data show.** The fitted shapes are unstable and mostly rest on noise:
- `k_S` is 25.0 in period 0 and 24.7 in period 10, but 309.7 in period 2 and 295 (P) in period 10. Shapes of 25 mean the variance is about 15% above the mean; shapes of 300 mean no measurable overdispersion. These differences are within the noise of 15 daily counts per period.
- Sample variance from 15 values has a relative standard error of about sqrt(2/14) ≈ 38%, so each `k` estimate carries that much uncertainty, and `v − m` is a small difference of two noisy numbers.
- Eighteen of the 32 shapes are `null` (plain Poisson; nine for each class), so the model mixes the arrivals in some periods and not others, with no evidence for that pattern.
- The one pooled check I could make supports little overdispersion. The total daily call counts (15 days, real `data/events.csv`) have mean 342.1 and sample variance 491.6, a variance-to-mean ratio of 1.44. Under Poisson, 14 × 1.44 = 20.2 on 14 degrees of freedom gives p ≈ 0.12. This is not evidence of overdispersion at the usual level.

The model's day-level totals and tails also do not improve with the mixing (see "What I checked"), so the mixing has not yet shown a benefit.

**What the rule should be.** Either (a) show that overdispersion is real with a pooled test (for example a dispersion index for each class pooled over the 16 periods, with the mixing applied to all periods alike), and fit a single shape per class from the pooled data, or (b) use plain Poisson arrivals, as the documents say, and record the decision. Per-period shapes fitted from 15 days should not be used. If a shape is kept, the fit should be checked against the daily total variance in the simulation (the simulated daily-total variance should be near the real 491.6 for the total), and that check should be reported.

### 2. Standard balks in the 300–330 minute window are still too few in the model (`model/sim/simulator.py`, balking, lines 203–206)

**What the model does.** Standard callers balk when 5 or more callers are waiting. Arrivals in this window have the right total count: calls (arrivals plus balks) in 300–330 min are about 424 per 15 days in the model, against about 426 real.

**Evidence.** Standard balks in 300–330 min: 324 in 10 runs, which is 32.4 per 15 days; the real count is 49. The model's balk share in this window is about 7.6%, against about 11.5% real. Round 3: 29; round 7: 29.4; round 8: 32.4. The gap has moved only slightly through several rounds. The 330–360 window matches (round 7: 48.4 against 52 real).

Poisson check: 49 against 32.4 gives z ≈ 2.9. The real balks cluster in time and across days, so the real count is overdispersed in this window; the Poisson z-score overstates the evidence, but the gap is still about 50% above the model.

**What the rule should be.** The cause is still not identified. The collector should compare the queue length of Standard callers at each arrival in 300–330 min between the real data and the model, and check whether the real centre's service durations or patience in this window differ from the model's. Note that overdispersion of arrivals (problem 1) would make balks more likely in bursts, so the same comparison should be made for any change to the arrival model.

### 3. The fit script still cannot reproduce the parameters (`model/sim/fit.py`, `params.json`)

**What the code does.** `fit.py` reads `data/history.jsonl` (line 108), which is not in `data/`. The data folder has `events.csv` and `outputs.csv` only, so the script cannot be run on the data as given. The arrival shapes `k_P`, `k_S`, the patience bounds, the per-period rates, `mu` and `sigma` in `params.json` cannot be reproduced from the code.

**What the rule should be.** As in rounds 4 and 7: make the script read `data/events.csv`. Daily per-period counts come from the `arrive` and `balk` rows (time divided into 30-minute periods, days from the `day` column), patience from the queue reconstructed from the `arrive`, `start` and `balk` rows, and service times from `depart − start`. Regenerate `params.json` from that script and record which script and data produced it.

## What I checked

- **Totals**: model starts 48,932 over 150 run-days (326 per day; real 324). Model calls (arrivals plus balks) 51,498 (343 per day; real 342.1). Standard balks 2,522 (16.8 per day; real 17.7). Premium balks 28 (0.19 per day; real 0.27). These match.
- **Premium tail**: model period rows with `y1` ≥ 3 min: 263 of 2,400 (11.0%); real 32 of 240 (13.3%). Within noise (about 26 expected against 32 observed; p ≈ 0.2).
- **Standard tail**: model `y2` ≥ 3 min: 360 of 2,400 (15.0%); real 43 of 240 (17.9%). Within noise (about 36 expected against 43; p ≈ 0.2). The model's Standard tail is slightly lower than in round 7 (16.3%), and the change is within noise.
- **Patience and dispatch**: unchanged from round 7 and consistent with the earlier checks.
- **Blank outputs**: 7 period rows with a blank `y1` or `y3`, which are periods with no Premium calls (expected from Poisson at these rates). The real outputs have no blanks; I accept this as consistent.
- **Not checked**: the period-by-period agreement of `y1`–`y4` for all 2,400 rows; the behaviour of the gamma mixing across days (the simulator draws the factor per period per run, so it does not model a day-level shared factor); and the gamma fit itself (its input file is absent).

VERDICT: PROBLEMS FOUND
