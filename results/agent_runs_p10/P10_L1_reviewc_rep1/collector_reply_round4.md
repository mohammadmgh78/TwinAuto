Round 4 is prepared. The System description changed only in its two fit rules, and the rest of the builder's file is unchanged (verified by diff). I did not change the dispatch rule.

**What the round 3 report raised**

1. **Technician 3 share too high (28.2% in the model vs 25.0% in the data).** The report asks for the source of the gap. The repair-time fit is not the cause: the reviewer's `params.json` means (A 2.0107, B 2.4680, C 1.6375) match the fit from our data (A 2.011, B 2.468, C 1.637). Real Technician 3 shares by type are A 22%, B 35%, C 12%. I could not compare these with the model's per-type shares, since I cannot run the model.

2. **`fit.py` cannot run on the reviewer's `data/` (no `history.jsonl`, no `period` column, `time` already on the day clock).** Our `events.csv` has a `period` column, and its `time` is relative to the period start. I verified this earlier: depart minus start matches the recorded service time only with the 30 × `period` offset. The reviewer's layout is different from ours, so the description now covers both layouts:
   - Period: from the `period` column, or floor(`time` / 30) if there is no `period` column.
   - Day clock: `time` + 30 × `period` when there is a `period` column, otherwise `time`.
   - Job type: from the `arrive` row (the `type` column, or `history.jsonl`).

**A finding for the decision maker (not changed)**

In the real data, 20 of the 311 Technician 3 starts happened while a specialist who could take the job was free just before the start. For example, on day 1, job 77 (type B) waited while Technician 2 was free from 427.25, and Technician 3 started it at 429.16. The documents say Technician 3 takes a job only when no specialist is free. These cases would raise the real Technician 3 share, so they do not explain the model's higher share. No report contradicts the dispatch rule, so I did not change it. The question is whether the real shop works this way.

**Things to confirm**

- Which `events.csv` layout the builder is given. The reviewer's folder and mine differ.
- Whether the real shop lets Technician 3 take jobs while a specialist is free.

**Files**

- `spec/round4.md`: description copy, changes and open questions.
- `log.md` and `conversation.md`: round 4 entries.
- `tmp/r4_check.py`: the check for Technician 3 starts.

DESCRIPTION READY: round 4