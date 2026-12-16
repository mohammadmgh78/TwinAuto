I wrote `reports/round1.md`. The round-1 model never seats a patient with a doctor, so the model's outputs cannot match the real clinic.

**The problem:** when triage ends, the patient is removed from the nurse but never added to the doctor queue (`model/sim/simulator.py`, lines 207–211). Nothing else in the code adds to that queue, so the doctors are never offered a patient.

**The evidence:**
- Across the 10 runs × 15 days in `model_results/round1/events.csv`, there are 9,767 triage completions and zero doctor starts or departures.
- All 2,400 rows of `model_results/round1/outputs.csv` have y1–y3 empty and y4 = 0.0.
- The real clinic has 961 doctor starts over 15 days, with waits up to 93.5 minutes (day 13, period 9).

**What the rule should be:** on triage end, append the patient to the doctor queue with its queue time set to that moment and its urgency kept.

**What I checked and found correct:** the nurse and doctor dispatch order, the urgent-first and longest-waiting doctor rule, the single consultation distribution, the triage distribution, the output definitions, and the arrival totals (about 65 per day in both). The urgent share matches (28.4% real, 27.7% model).

**Not checked:** the doctor logic is verified only by reading, since the round-1 results never exercise it. Triage and consultation durations against the data, per-period arrival counts, and multi-period state carry-over are also still open.

VERDICT: PROBLEMS FOUND