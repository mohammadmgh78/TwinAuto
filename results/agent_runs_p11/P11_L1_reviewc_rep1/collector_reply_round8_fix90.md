I still have not changed the description, and I have now checked the only place in the report that points at the model. Changing it would mean adding something the data does not show.

- **The one model-level lead (day 7 consultations, problem 2).** I tested whether consultation durations vary from day to day more than the single lognormal allows. They don't: the day means are consistent with it (chi-square 17.6 on 14 degrees of freedom, p = 0.22). Day 7 (13% over 20 minutes) is within the spread, as days 13 and 2 are too. So a day-level consultation factor, the analogue of the arrival factor, is not supported. Adding one would change the model against the documents without evidence.
- **Problem 1 (`fit.py` cannot run on `data/`).** This is the reviewer's copy of the files, not the description. The reviewer's `events.csv` has a `cls` column and no `period`, and its paths (`model/sim/`, `model_results/`) are not in this folder. I have not opened the builder's `data/`, which may be the copy the reviewer reads. Its `events.csv` header would settle this.
- **Problem 3 (tail a little low).** The report marks it as monitor-only, within noise.

The description and the builder's file are unchanged this round. The log and conversation are updated.

I can't justify a change here without new evidence. If you want the review to continue regardless, tell me which change you want, such as a day-level consultation factor, and I'll make it and record that it is not supported by the data.