I fixed the bookkeeping fault, but the model still fails stage 1 because the choice of caller (C2) doesn't match the recorded events, and I found no rule that explains it.

**Files read since my last message:** `check/report.md`, `check/mismatches.csv` (first lines), `data/events.csv` (first lines and day 1 period 4), `data/history.jsonl` (first line), and `log.md`. The scratch scripts I wrote are in `tmp/`.

**Fixed**
- **Bookkeeping (4843 mismatches → 0).** When a call ended, the simulator set the depart time to infinity but left the finished caller on the agent. The agent was then never offered another caller, and the state still showed the finished caller. The depart branch in `sim/simulator.py` now sets the agent to free. The description already says the agent becomes free, so `description.md` is unchanged.

**Not fixed: C2, which caller is taken (392 of 4858 decisions wrong)**
- The description's rule 1 says a Standard caller is taken only after 5 minutes of waiting. The recorded decisions follow that below 2 minutes (always Premium) and above 5 minutes (always Standard).
- Between 2 and 5 minutes the recorded choice is mixed, at about 55% Standard, and it does not follow the description's rule.
- I tested the state features the model can see: Premium wait, queue counts, other agents' status, time since the last Standard start, bypass counts, clock time, agent, and service requirement. No single feature or pair separates the choices. The best pair gets 74.5% against a 55.8% base rate.
- I did not invent a rule to fit this. A 2-minute threshold would lower the count to 310, but only by fitting noise. The fix needs a surrogate for `c2` from the validation team, or a rule the builder can identify. No `surrogates/` folder is present.

**Last check** (`python check_logic.py`, one run of 10 allowed)

| Component | Checked | Mismatches |
|---|---|---|
| C1 start or wait | 4858 | 0 |
| C2 which caller | 4858 | 392 |
| C3 which server | 4858 | 0 |
| timing | 9972 | 0 |
| state bookkeeping | 9972 | 0 |

Stage 1 does not pass: C2 matches in 91.9% of cases, below the 95% threshold. `log.md` has the full entry.