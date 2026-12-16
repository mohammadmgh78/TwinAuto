The model now reproduces the recorded events: `python check_logic.py` reports 0 mismatches in all five components, down from 110 (C1) and 1800 (bookkeeping).

**Files read in this turn:** `CLAUDE.md`, `report.md`, `description.md`, `sim/simulator.py`, `check_logic.py`, `sim/fit.py`, `sim/params.json`, `log.md`, `check/report.md`, `data/history.jsonl` and `data/events.csv` (through scratch scripts, plus `check/mismatches.csv` for the header). No surrogate is provided or named, so none was applied. Stage 2 was not mentioned in the report.

**What was wrong and what I changed (`sim/simulator.py`):**

1. **Bookkeeping (1800 mismatches).** `start()` reset the queue-join time of every waiting caller whenever someone started service. The description says a caller joins the queue at arrival and keeps that time, so I removed the reset.
2. **Agent 3 starts (110 mismatches).** The description says Agent 3 goes to the back office at once when the queue is empty. The recorded events disagree. Among decisions with 1–3 callers waiting, Agent 3 started a caller in every case where it had completed a call less than 9.45 minutes earlier (290 starts), and declined in every case at 10.03 minutes or more (579 declines). It also never started with fewer than 4 waiting when it had no completion today (0 of 463). So Agent 3 stays on the phones for 10 minutes after each call ends. Following the CLAUDE.md rule that the recorded events win, I implemented that: a 10-minute grace (`AGENT3_GRACE`), with the last completion taken from `today` at `t_start` and tracked through the window.

**`description.md`:** I rewrote the Agent roles paragraph, the "Agent 3 after a call ends" paragraph and dispatch rule 3, and added a short "Agent 3 at `t_start`" paragraph. The input models, headings and "Changes from the previous version" are unchanged.

**Extra check:** I ran all 240 recorded periods from their recorded state and inputs. The outputs y1–y4 match the recorded values (max difference 3.6e-15). This is a scratch check in `tmp/`, not part of `check_logic.py`.

**Counts of the last check (2 of the 10 allowed runs):** C1 0/4986, C2 0/3944, C3 0/3944, timing 0/7872, bookkeeping 0/7872. The log is appended in `log.md`.

I did not change `fit.py`, `params.json` or the input distributions. The scratch scripts are in `tmp/`. I have not run the validation team's stage 2 or re-run the round-1 report, since that is outside this folder.