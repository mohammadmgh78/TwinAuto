I wrote `reports/round1.md`. The round-1 model has a logic bug that means no patient ever sees a doctor.

**Main problem:** in `model/sim/simulator.py`, when triage ends (lines 207–211), the patient is removed from the nurse but never added to `doctor_q`. Nothing else adds to that queue, so the doctor branch never runs.

**Evidence:**
- `model_results/round1/events.csv` has 19,576 server 1 rows and zero rows for server 2 or 3, across all 10 runs and 15 days.
- `model_results/round1/outputs.csv` has 2,400 rows. Every y1 and y2 is blank, every y3 is 0.0, and every y4 is 0.0.
- The real `data/events.csv` has 1,907 server 2/3 rows. The real `data/outputs.csv` has y1 up to 93.5 minutes, y3 up to 1.0, and y4 up to about 13 patients waiting.
- Arrival volume is about right: 9,822 arrivals in 10 runs of 15 days, against 979 real arrivals in 15 days.

**Rule to fix:** when triage ends, append the patient to `doctor_q` with `q = now` before dispatching. The existing doctor dispatch order (urgent first, then longest waiting) is correct as written.

**Second issue (traceability):** `model/sim/fit.py` reads `data/history.jsonl`, which does not exist. The parameters in `params.json` therefore cannot be regenerated from the data folder. I could not check where they came from. The parameters look plausible: the arrival rates give about 65 patients a day, which matches the real count, and the few triage times I spot-checked are in the same range.

**Checked and found correct:** the Poisson arrivals per period, the urgent/routine split, triage first come first served, the doctor queue order, the dispatch order nurse → Doctor 2 → Doctor 3, the single shared consultation lognormal, and the y1–y4 definitions. The routine-only y2 is correct as written but never runs because of the first problem.

**Not checked:** I could not run `fit.py`, and I did not verify the lognormal parameters against every real duration.

VERDICT: PROBLEMS FOUND