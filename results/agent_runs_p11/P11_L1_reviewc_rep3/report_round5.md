# Review of round 5

## Problems found

### 1. The model is still far less congested than the data (unchanged since rounds 3 and 4)

- **What the model does:** Round 5 gives the same results as rounds 3 and 4. The code in `model/sim/simulator.py` is the same as in round 3, and `model/sim/params.json` has the same values (the consultation sigma differs only in its last digits of floating-point representation). The outputs match: the first 12 rows of `model_results/round5/outputs.csv` and `events.csv` are identical to round 3 and round 4, and the counts agree (9,574 doctor starts, 9,670 arrivals, 2,742 urgent arrivals, 34 periods with a wait over 30 minutes, 55 periods with a wait of 30 minutes or more). The congestion problem has therefore not been addressed in four rounds.
- **What the real system does:** The real clinic has long afternoon peaks (`data/outputs.csv`). Day 13: y1 = 60.0, 73.8, 93.5 and 67.4 minutes in periods 7 to 10. Day 10: y1 = 40 to 61 minutes in periods 6 to 15.
- **Evidence (counts over all periods; data 15 days × 16 = 240 periods, model 10 runs × 15 days × 16 = 2,400 periods):**

  | Statistic | Data | Model round 5 |
  |---|---|---|
  | y1 ≥ 60 min | 6 (2.5%) | 0 (0%) |
  | y1 ≥ 30 min | 30 (12.5%) | 55 (2.3%) |
  | y3 > 0 | 23 (9.6%) | 34 (1.4%) |
  | y4 ≥ 5 | 31 (12.9%) | 64 (2.7%) |

- **Likely cause (a lead, not established):** The consultation mean implied by `params.json` is exp(2.190 + 0.509²/2) ≈ 10.2 minutes. In a hand count of about 45 consultations on day 13, the mean is about 12 minutes (from the start and depart times at servers 2 and 3 in `data/events.csv`). That gap would load the doctors about 20% more than the model does, enough to create the peaks the model lacks. The sample is small, so this is a lead. `model/sim/fit.py` cannot reproduce `params.json` in this folder, because it reads `data/history.jsonl`, which is not in `data/`.
- **What the rule should be:** The builder should refit the consultation and triage lognormals from `data/events.csv`, computing each consultation as the depart time minus the start time at servers 2 and 3, and check that the fitted mean and spread match the data. `fit.py` must read a file that exists. Then the model should be rerun and its tail counts compared with the table above. If the refit does not close the gap, the builder should report which other input (arrivals, triage, or the carry-over of queues between periods) differs.

## What I checked

- **Round-5 change:** None in the code or the parameters. The round-3 priority rule (urgent patients, and routine patients who have waited at least 30 minutes, first, earliest first) is still in place (`simulator.py:116-120`, `143-150`). I traced the same day-13 dispatch decisions as in round 3, and they match this rule (see `reports/round3.md`).
- **Triage-end and wait fixes from rounds 1 and 2:** still correct (`simulator.py:217-222`).
- **Arrivals and urgent share:** 9,670 arrivals, 2,742 urgent (28.4%). Data: 979 arrivals, 278 urgent (28.4%). Consistent.
- **Doctor starts:** 9,574 (5,214 Doctor 2, 4,360 Doctor 3). Data: 961 (531 and 430). Consistent.
- **Dispatch order and output definitions:** nurse, then Doctor 2, then Doctor 3; y2 routine only, y3 waits strictly above 30 minutes, y4 time-average doctor queue. Correct.
- **Documents:** `documents/user_prompt.md` still states strict urgent priority, which the model no longer follows. The collector has not yet written the 30-minute rule into the description, and needs to, with the evidence and the threshold basis, recorded in `conversation.md` under the decision maker's note.
- **Not checked:** the per-day driver (not in `model/sim/`), the 30-minute threshold on the other 14 days, and the lognormal parameters against the full data.

VERDICT: PROBLEMS FOUND
