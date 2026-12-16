The step replay now shows no mismatches: `python check_logic.py` reports 0 of 2892 steps with a mismatch, including every C1, C2 and C3 decision, timing, and state bookkeeping. I used 2 of the 10 allowed runs.

**Files read since my last message:** `check/report.md`, `check/mismatches.csv` (first lines), `log.md`, `data/events.csv` and `data/history.jsonl` (through `tmp/analyze_c2.py`, which I wrote), and a directory listing.

**What was wrong and what I changed**

1. **Triage end dropped the patient (bookkeeping and C1).** When server 1 finished a patient, the code freed the nurse but never added the patient to the doctor queue. The description says the patient joins the doctor queue at that moment with `q` = now. I added that in `sim/simulator.py` (`run`). This removed all bookkeeping mismatches and most C1 mismatches.

2. **Doctor queue order (C2).** The description says all urgent patients go before all routine ones. The recorded data disagree. I tested candidate rules on all 961 recorded doctor starts:
   - Strict urgent-first matched 842 of 961.
   - Pure first-come-first-served matched 884 of 961.
   - A rule where a patient who has waited 30 minutes or more goes first, then urgent, then routine, matched 961 of 961.

   I implemented that rule in `_dispatch` with a helper `_doctor_key` and a constant `OLD_WAIT = 30.0`. The data cannot tell whether the boundary is "30 or more" or "more than 30", since no wait falls exactly on 30. I used "30 or more".

**Other files**
- `description.md`: I rewrote only the doctor-queue ordering sentence to match the code. The input models, headings and "Changes from the previous version" are unchanged.
- `log.md`: I appended the correction and the counts from the last check.
- `sim/fit.py`, `sim/params.json` and `surrogates/` are unchanged. No surrogate was needed.

**Last check counts:** 2892 steps, 0 with a mismatch. C1 1934/0, C2 1934/0, C3 1934/0, timing 2892/0, state bookkeeping 2892/0, no errors.