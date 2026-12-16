# Review of round 3

## Problems found

### 1. The model is still far less congested than the data

- **What the model does:** Round 3 changes only the doctor dispatch order (`model/sim/simulator.py:115-120` and `143-150`). The arrivals, triage and consultation draws are the same as in round 2 (same counts of nurse starts, doctor starts and arrivals in `model_results/round3/events.csv`), and the parameters are unchanged (`model/sim/params.json`). The congestion in the outputs is still very low.
- **What the real system does:** The real clinic has long afternoon peaks (`data/outputs.csv`): day 13, y1 = 60.0, 73.8, 93.5 and 67.4 minutes in periods 7 to 10; day 10, y1 = 40 to 61 minutes in periods 6 to 15.
- **Evidence (counts over all periods; data 15 days × 16 = 240 periods, model 10 runs × 15 days × 16 = 2,400 periods):**

  | Statistic | Data | Model round 3 |
  |---|---|---|
  | y1 ≥ 60 min | 6 (2.5%) | 0 (0%) |
  | y1 ≥ 30 min | 30 (12.5%) | 55 (2.3%) |
  | y3 > 0 | 23 (9.6%) | 34 (1.4%) |
  | y4 ≥ 5 | 31 (12.9%) | 64 (2.7%) |

  The round-2 problem is unchanged. The new dispatch rule could not fix it, because a change in order alone does not change how many patients are waiting in total. y4 is identical to round 2, as expected.
- **Likely cause (a lead, not established):** The consultation mean implied by `params.json` is exp(2.190 + 0.509²/2) ≈ 10.2 minutes. In a hand count of about 45 consultations on day 13 (from the start and depart times at servers 2 and 3 in `data/events.csv`), the mean is about 12 minutes. That is a 20% difference in the doctors' workload, which is enough to produce much longer queues at the peaks. My sample is small and may be unrepresentative of 15 days, so this is a lead. `model/sim/fit.py` cannot reproduce `params.json`, because it reads `data/history.jsonl`, which is not in `data/`.
- **What the rule should be:** The builder should refit the consultation (and triage) lognormal from `data/events.csv`, computing each consultation as the depart time minus the start time for servers 2 and 3, and check that the fitted mean and spread match the data. The collector should describe where the consultation durations come from. After that, the model's y1, y3 and y4 should be compared against the data again, with the same tail counts as above.

## What I checked

- **Priority rule in round 3:** The doctor queue now serves urgent patients and routine patients who have waited at least 30 minutes at the dispatch instant first (earliest queue entry first among them), and then the rest (earliest first). This is not in `documents/user_prompt.md`, which still says strict urgent priority. I checked it against the day-13 dispatch decisions in `data/events.csv`. Each doctor start I traced (about 25 decisions, from 171 to 325 minutes) is the one this rule predicts. Examples: at 171.55 routine patient 24 (waited 41 minutes) is seen ahead of urgent patients 28, 31 and 33, which were all queued after 24's arrival in the queue; at 262.68 routine patient 37 (waited 81 minutes) is seen ahead of urgent patient 38 (queued later); at 307.08 urgent patient 44 is seen after routine patient 43 had already started at 304.45. The rule therefore fits the one day I could trace. I could not test the threshold of 30 minutes, or the rule on the other 14 days. The collector should write the rule into the description, with the evidence and the threshold basis, and record the decision in `conversation.md` under the decision maker's note.
- **Triage-end and wait fixes from rounds 1 and 2:** still correct (`simulator.py:217-222`; the patient's `q` is reset to the triage-end time).
- **Arrivals and urgent share:** round 3 has 9,670 arrivals (9,664 nurse starts), of which 2,742 are urgent (28.4%). In the data, 278 of 979 arrivals are urgent (28.4%). Consistent.
- **Doctor starts:** 9,574 (5,214 Doctor 2, 4,360 Doctor 3), against 961 in the data (531 and 430). Consistent.
- **Dispatch order:** nurse, then Doctor 2, then Doctor 3, offered after every event (`_dispatch`, called at line 234). Correct.
- **Output definitions:** y2 routine only, y3 waits strictly above 30 minutes, y4 time-average doctor queue. Correct.
- **Not checked:** the per-day driver (not in `model/sim/`), the priority rule beyond day 13, and the lognormal parameters against the full data.

VERDICT: PROBLEMS FOUND
