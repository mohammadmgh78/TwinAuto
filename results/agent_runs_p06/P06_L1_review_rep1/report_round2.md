# Validation report, round 2

## Problems found

None

## What I checked

- **Change from round 1.** The description now makes the Standard threshold 5 − 0.5 × n_S, where n_S counts the Standard customers waiting at the moment of the choice, including the earliest one. This is the change I found in round 1 (`reports/round1.md`). The round-2 code differs from round 1 only in the dispatch function: it counts n_S before the chosen customer leaves the queue and uses threshold 5 − 0.5 × n_S. Rules 2 and 3, the event ordering, the arrival and idle-agent logic, and `fit.py` and `params.json` are unchanged.
- **Replay against the real log.** I replayed the round-2 simulator on all 240 recorded periods, each from its recorded start state with the recorded arrivals and service times. Every period's event log (event, customer, agent, type, and time within 1e-5) matches `data/events.csv`, and every y1/y2 matches the recorded values in `data/history.jsonl`.
- **Model log.** `model_log/round2.csv` matches my own replay event for event in all 240 periods, so the log is a faithful record of the submitted code.
- **Dispatch rule on the real decisions.** Reconstructing the queue at each of the 2,236 departures with a non-empty queue, the round-2 rule explains all 1,091 decisions in which both a Premium and a Standard customer were waiting. The round-1 rule (fixed 5 minutes) explained 834 of them.
- **Limit of the evidence for n_S ≥ 6.** The data do not pin down the threshold when six or more Standard customers wait. There are 25 such decisions with a Premium also waiting, all of which chose Standard, and the smallest Standard wait among them is 3.02 minutes. So the data are consistent with the description's values (2 minutes for six, 0 or less for ten or more), but they do not test them, because no decision in that range had a Standard wait below 3.02 minutes. I do not count this as a problem, since the simulator implements the description and the data do not contradict it. The collector may want to treat those values as an extrapolation.
- **Input models.** Unchanged from round 1 and still consistent with the data: the arrival rates follow the described fit (counts divided by 15 days × 30 minutes); the lognormal service fit (μ = 0.9887, σ = 0.4696, from all 4,574 recorded requirements) passes a Kolmogorov–Smirnov test on the logs (p = 0.97). The remaining-service draw for customers already in service matches the lognormal conditioned on exceeding the elapsed time (KS p = 0.46, 0.93, 0.86 at elapsed 0.5, 2.0, 4.0).

VERDICT: NO PROBLEM FOUND
