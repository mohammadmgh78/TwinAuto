# Review of round 5

## Problems found

### 1. The new rule 4 (random choice when 2 ≤ w < 5) moves the gap to Standard waits: the model now serves Standard callers too rarely (`model/sim/simulator.py`, `dispatch`, lines 143–156; `params.json` `p_choice`)

**What the model does.** The dispatch now has four rules. Rule 1 applies when no Premium caller is waiting. Rule 2 applies when the longest-waiting Standard caller S* has waited at least 5 minutes. Rule 3 gives the Premium caller when S* has waited under 2 minutes. Rule 4 applies when S* has waited 2 ≤ w < 5 minutes: the model draws one uniform number and takes S* with probability `p_j`, where `j = min(number of Premium waiting, 4)`. The fitted values are `p_choice = [0.363, 0.655, 0.766, 0.982]`. The documented rule is different: a Premium caller is taken whenever S* has waited less than 5 minutes (`documents/user_prompt.md`, items 8–10).

**What the real system does.** The real centre sometimes starts a Standard caller with 2 ≤ w < 5 ahead of waiting Premium callers, and sometimes not. From the real `start` rows in `data/events.csv` (for the choices I could read by hand):

| Day | Time (min) | Agent | S* waited (w) | Premium waiting (j) | Outcome |
|---|---|---|---|---|---|
| 4 | 311.33 | 1 | 3.58 (S210) | 1 | Premium 213 started |
| 4 | 314.52 | 3 | 3.91 (S212) | 3 | Premium 215 started |
| 4 | 314.95 | 2 | 4.34 (S212) | 2 | Premium 217 started |
| 4 | 324.36 | 1 | 2.80 (S227) | 1 | Standard 227 started |
| 4 | 325.58 | 1 | 3.09 (S228) | 1 | Standard 228 started |
| 4 | 327.13 | 1 | 2.77 (S233) | 1 | Standard 233 started |
| 4 | 330.78 | 1 | 2.35 (S238) | 1 | Standard 238 started |
| 1 | 315.22 | 2 | 3.05 (S209) | 3 | Premium 211 started |
| 1 | 318.37 | 2 | 4.08 (S213) | 4 | Standard 213 started |
| 1 | 334.17 | 3 | 2.05 (S230) | 1 | Premium 232 started |

Identical states give different outcomes (for example, day 4 at 311.33 and 324.36 both have one Premium waiting; the first gave Premium, the second Standard), so a rule that depends only on j and a random draw is consistent with these cases, but so is a rule that depends on something I have not identified. I did not establish either.

**Evidence in the round-5 results** (`model_results/round5/outputs.csv`, 10 runs × 15 days; real `data/outputs.csv`, 15 days):
- Period rows with Premium mean wait `y1` ≥ 3 min: real 32 of 240 (13.3%); round 5 model 332 of 2,400 (13.8%). This now matches. (Rounds 3–4: 7–8%.)
- Period rows with Standard mean wait `y2` ≥ 3 min: real 43 of 240 (17.9%); round 5 model 307 of 2,400 (12.8%). The model's Standard waits are now too short. (Round 4: 20%, which matched.) The Poisson check is roughly 30.7 expected against 43 observed for the real 240 periods, p ≈ 0.01.

So the new rule has fixed the Premium side and overshot on the Standard side. The average `p_j` values appear too low for the Standard callers to be served at the rate the real data show. The six choices I could read by hand with j = 1 gave 4 Standard starts out of 6, against `p_1 = 0.363` in `params.json`. My sample is small and not random (I chose the cases), so this is a hint to check, not a finding in itself.

**What the rule should be.** The collector should fit `p_j` (or whatever rule the data support) from all real choices where a Premium and a Standard caller are both waiting and S* has waited 2 ≤ w < 5, and check whether `p_j` depends on w. The fit should be checked against the Standard wait tail in the same way as the Premium tail above. The model's rule should be whichever one matches both tails.

### 2. The service and choice parameters cannot be reproduced from the data as given (`model/sim/fit.py`, `params.json`)

**What the code does.** `fit.py` reads `data/history.jsonl` for the arrivals, the service starts and the choice records (lines 97–117, 25–91). `history.jsonl` is not in `data/`, which has `events.csv` and `outputs.csv` only, so the script cannot be run on the data as given. The round-4 fit of service times from `events.csv` (which I flagged as wrong for the data format) is gone.

**What the values show.** `params.json` now has `mu = 0.9966187460095496` and `sigma = 0.5298555773436032`. These are the round-1 values, not the round-4 values (`0.99579`, `0.52946`), and the round-5 change does not explain why. `n_service = 4858` matches the number of `start` rows in `data/events.csv`. The per-period counts in `lambda_P` and `lambda_S` match the data (202 Premium calls in period 4, 61 in period 15, 75 in period 0, 112 Standard in period 0). `p_choice` cannot be checked by code, for the reason above.

**What the rule should be.** Make `fit.py` read `data/events.csv` for everything it can (the arrivals per period, the service times as `depart − start` per call, and the choice outcomes from the `start` rows with the waiting callers reconstructed from `arrive` and `balk`), and regenerate `params.json` from that script. Record which script produced each value.

## What I checked

- **Arrival rates**: the per-period `lambda_P` and `lambda_S` match the real per-period counts I checked (see problem 2).
- **Totals**: model starts 48,993 over 150 run-days (327 per day; real 324). Model calls (arrivals plus balks) 51,419 (343 per day; real 342.1). Standard balks 2,392 (16.0 per day; real 17.7). Premium balks 29 (0.19 per day; real 0.27). These match the real totals within Poisson noise.
- **Premium tail**: matches (problem 1).
- **Standard tail**: does not match (problem 1).
- **Blank outputs**: 4 period rows with a blank `y1` or `y3` (no Premium calls in that period, expected from Poisson with these rates). The real outputs have no blanks; I accept this as consistent.
- **Dispatch rules 1–3 as written** (`simulator.py` lines 143–148, 157): match the code's intent, and rule 2 (w ≥ 5) matches the documents. The departure from the documents is rule 3 (w < 2 gives Premium, as the documents say, but rule 4 for 2 ≤ w < 5 is new and random).
- **Not checked**: whether any real Standard start with w < 2 occurs while a Premium caller waits (this would test rule 3), period-by-period agreement of `y1`–`y4` for all 2,400 rows, and the value of `p_choice`.

VERDICT: PROBLEMS FOUND
