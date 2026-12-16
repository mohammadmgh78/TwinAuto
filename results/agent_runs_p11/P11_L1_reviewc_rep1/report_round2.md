# Review of round 2

## Problems found

### 1. The model under-produces congested days: no surge days, so the busy-period tail is missing

- **What the model does.** Arrivals are Poisson with one rate per 30-minute period, the same every day (`model/sim/simulator.py`, `_make_arrivals`, lines 157-171; `params.json` `arrival_rate`). Each day's volume therefore varies only by Poisson noise: about 65 patients a day, with a standard deviation of about 8.
- **What the real system does.** The real daily arrival counts (from `data/events.csv`, `arrive` rows per day) are: day 1: 63, day 2: 63, day 3: 50, day 4: 60, day 5: 60, day 6: 65, day 7: 54, day 8: 70, day 9: 62, **day 10: 99**. Day 10 is about 5 standard deviations above the other days. Its busy spell is clear in the outputs: in periods 5–15 of day 10 the real y1 is 25–61 minutes and y4 is 5–13 patients, with 74 arrivals between 120 and 480 minutes against about 47 expected at the fitted rates. Days 7, 11 and 13 also have long congested spells (for example day 13 periods 4–10: y1 up to 93.5 minutes).
- **Evidence (round-2 results against the real outputs).** The model matches the real arrival volume overall (9,670 arrivals in 10 runs of 15 days, about 967 per 15 days, against 979 real), so the mean load is right. But the congested tail is much rarer in the model:

  | Share of 30-minute periods with | Real (240 periods) | Model round 2 (2,400 periods) |
  |---|---|---|
  | y4 >= 1 (someone waiting) | 79 (33%) | 610 (25%) |
  | y4 >= 6 | 26 (10.8%) | 30 (1.3%) |
  | y3 > 0 (someone waited over 30 min) | 42 (17.5%) | 179 (7.5%) |

  The model can only produce these long congested spells when a stochastic run happens to cluster arrivals, and that is rare with a fixed daily pattern. The real tail comes almost entirely from a few busy days.
- **What the rule should be.** This is a question for the collector, and the description is the thing to change, not the code. The description (`documents/user_prompt.md`) says a Poisson process with one rate per period. Either:
  (a) the clinic has a day-level demand factor (for example, the rates on busy days are higher), and the description should say so, with a rule for when it applies, and the fit should estimate it; or
  (b) day 10 is a one-off, and the description should say the model is not meant to reproduce surge days, and the collector should record that the model will understate the congested tail.
  I cannot tell from the data alone which is true, since 15 days contain only one clear surge day. The collector should check with the decision maker and record the choice in the description.

### 2. `fit.py` still cannot reproduce `params.json` from the data folder (open from round 1)

- `model/sim/fit.py` still reads `data/history.jsonl` (line 19), and `data/` still contains only `events.csv` and `outputs.csv`. The script now expects per-day `starts` records (lines 58-62), which the data folder does not have either.
- `params.json` changed between rounds: `consult.sigma` went from 0.5094241958444689 to 0.509424195844469. So the parameters were refitted somewhere I cannot see. I cannot check them against the data.
- What the rule should be: fit from `data/events.csv` (triage and consultation durations from each patient's `start`/`depart` pairs, per-period arrival rates from `arrive` times, `p_urgent` from the `cls` column), and make the script read the file that exists. Then re-run and check that the output matches `params.json`.

## What I checked

- **Round-1 problem is fixed.** When triage ends, the patient now joins the doctor queue with `q = now`, keeping `id`, `arr` and `cls` (`simulator.py`, lines 207-214). The dispatch then runs (line 224). The round-2 events file has 19,017 server 2/3 `start`/`depart` rows, and the outputs are no longer blank or zero. I did not find the round-1 defect anywhere else.
- **Doctor queue order.** Doctors take the doctor queue by urgent first, then longest waiting (`q`, then `id`) (lines 136-146). This matches the description.
- **Wait and output definitions.** `wait = now - q` is the time from joining the doctor queue to the start of the consultation. y1, y2 (routine only), y3 (strictly more than 30 minutes) and y4 (time-average of the doctor queue, integrated before each event) match the definitions (lines 229-237).
- **Dispatch order.** The triage nurse is offered patients first, then Doctor 2, then Doctor 3, after each event (lines 128-146). This matches.
- **Triage.** First come, first served by `(q, id)`; lognormal triage times from `params['triage']`. This matches the description. My spot-check of the first 10 real patients' triage times (2.1–4.3 minutes, mean about 3.1) is consistent with the fitted triage lognormal (mean about 3.1).
- **Consultations.** One lognormal for both classes (`params['consult']`). This matches the description. A spot-check of 9 real consultations gave a mean of about 8 minutes against the fitted mean of about 10.2. The sample is too small to conclude anything, so I did not report it as a problem; the consultation parameters are part of the check in Problem 2.
- **Arrival volume.** Matches the real total (see Problem 1).
- **Structure of the results.** 10 runs x 15 days x 16 periods = 2,400 rows with the right columns.

Not checked: the per-period shape of arrivals in the model against the real data (I did not count arrivals per period for every day), and the lognormal parameters against the full real data (see Problem 2). I could not run the code, so the checks of its behaviour are by reading.

VERDICT: PROBLEMS FOUND
