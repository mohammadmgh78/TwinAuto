The bookkeeping bug is fixed, but stage 1 still fails. The remaining problem is in the start decisions, and I could not find the rule that explains it.

**Files read since your message:** `report.md`, `description.md`, `sim/simulator.py`, `log.md`, `check_logic.py`, `sim/params.json`, `check/report.md`, `check/mismatches.csv`, plus `data/events.csv` and `data/history.jsonl` (through Python scripts in `tmp/`). `CLAUDE.md` was already in context.

**What I changed**
- `sim/simulator.py`: when a repair finished, the simulator appended the finished job back onto the queue, so it could be started again. I removed that line. This is a bug in how the code follows the description, so `description.md` needed no change.
- `log.md`: appended the round-1 record, the counts and the open problem.

**Last check (`check_logic.py`)**

| Component | Checked | Mismatches | Agreement |
|---|---|---|---|
| C1 start or wait | 1523 | 281 | 81.5% (needs 95%) |
| C2 which job | 1245 | 0 | 100% |
| C3 which server | 1245 | 49 | 96.1% |
| Timing | 2518 | 0 | 100% |
| State bookkeeping | 2518 | 0 | 100% (was 51.5%) |

No steps ended in an error. The 49 C3 mismatches all occur in steps that also have a C1 mismatch, so they should clear once C1 is explained.

**What is still wrong: C1.** In the recorded data, a free technician that has a job it can serve waiting often does not start it. It starts the job exactly 15.0 minutes later instead (about 47 such delayed starts in days 1–15). Immediate starts are still the majority. I checked the job's own waiting time, the type of the candidate job, whether a type-C job is waiting, the queue length, and the busy state of the other technicians. None of them separates the two cases. The description has no such rule, and `surrogates/` does not exist, so I have not invented one.

**What would unblock this:** the validation team supplies a surrogate for `c1`, or states the rule that produces the 15-minute waits. Once you have that, I can implement it and re-run the check.