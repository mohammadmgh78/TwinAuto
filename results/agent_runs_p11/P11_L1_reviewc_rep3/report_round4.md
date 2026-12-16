# Review of round 4

## Problems found

### 1. The model is still far less congested than the data (unchanged since round 3)

- **What the model does:** Round 4 gives the same results as round 3. The code in `model/sim/simulator.py` and the parameters in `model/sim/params.json` are the same as the round-3 files. The outputs match round 3 exactly: the first 12 rows of `model_results/round4/outputs.csv` and `events.csv` are identical to round 3, and the counts agree (9,574 doctor starts, 9,664 nurse starts, 9,670 arrivals, 2,742 urgent arrivals). So the round-3 model has not been changed, and the congestion problem reported in round 3 has not been addressed.
- **What the real system does:** The real clinic has long afternoon peaks (`data/outputs.csv`). Day 13: y1 = 60.0, 73.8, 93.5 and 67.4 minutes in periods 7 to 10. Day 10: y1 = 40 to 61 minutes in periods 6 to 15.
- **Evidence (counts over all periods; data 15 days × 16 = 240 periods, model 10 runs × 15 days × 16 = 2,400 periods):**

  | Statistic | Data | Model round 4 |
  |---|---|---|
  | y1 ≥ 60 min | 6 (2.5%) | 0 (0%) |
  | y1 ≥ 30 min | 30 (12.5%) | 55 (2.3%) |
  | y3 > 0 | 23 (9.6%) | 34 (1.4%) |
  | y4 ≥ 5 | 31 (12.9%) | 64 (2.7%) |

- **Likely cause (a lead, not established):** The consultation mean implied by `params.json` is exp(2.190 + 0.509²/2) ≈ 10.2 minutes. In a hand count of about 45 consultations on day 13, the mean is about 12 minutes (from the start and depart times at servers 2 and 3 in `data/events.csv`). That gap would load the doctors about 20% more than the model does, enough to create the peaks the model lacks. The sample is small, so this is a lead. `model/sim/fit.py` cannot reproduce `params.json` in this folder, because it reads `data/history.jsonl`, which is not in `data/`.
- **What the rule should be:** The builder should refit the consultation and triage lognormals from `data/events.csv`, computing each consultation as the depart time minus the start time at servers 2 and 3, and check that the fitted mean and spread match the data. The `fit.py` input path must be changed to one that exists. Then the model should be rerun and its tail counts compared with the table above.

## What I checked

- **Round-4 change:** None in the code. The round-3 priority rule (urgent patients, and routine patients who have waited at least 30 minutes, first, earliest first) is still in place (`simulator.py:116-120`, `143-150`). I traced the same day-13 dispatch decisions as in round 3, and they match this rule (see `reports/round3.md`).
- **Triage-end and wait fixes from rounds 1 and 2:** still correct (`simulator.py:217-222`).
- **Arrivals and urgent share:** 9,670 arrivals, 2,742 urgent (28.4%). Data: 979 arrivals, 278 urgent (28.4%). Consistent.
- **Doctor starts:** 9,574 (5,214 Doctor 2, 4,360 Doctor 3). Data: 961 (531 and 430). Consistent.
- **Dispatch order and output definitions:** nurse, then Doctor 2, then Doctor 3; y2 routine only, y3 waits strictly above 30 minutes, y4 time-average doctor queue. Correct.
- **Documents:** `documents/user_prompt.md` still states strict urgent priority, which the model no longer follows (the round-3 rule differs). The collector has not yet written the 30-minute rule into the description. The collector needs to record it, with the evidence and the threshold basis, in `conversation.md` under the decision maker's note.
- **Not checked:** the per-day driver (not in `model/sim/`), the 30-minute threshold on the other 14 days, and the lognormal parameters against the full data.

VERDICT: PROBLEMS FOUND
