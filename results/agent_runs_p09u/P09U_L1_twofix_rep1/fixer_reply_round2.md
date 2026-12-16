The step replay is now clean: 0 mismatches across all 7872 steps, after 2 runs of `check_logic.py`.

**Files read since my last message:** `check/report.md` (rest of it), `check_logic.py`, `data/history.jsonl` (queried for days 1, periods 3-6, and the `today` server records), `check/mismatches.csv` (after the re-run).

## What was wrong and what I changed

1. **State bookkeeping (1800 mismatches).** `start()` in `sim/simulator.py` reset the join time (`q`) of every caller still waiting to the start time. Each caller's wait must run from its own joining time, so I removed that loop. This is a bug in following the rule, so `description.md` did not change for it.

2. **C1, Agent 3 (110 mismatches).** The code let Agent 3 take a waiting caller only when 4 or more were waiting. The recorded events show Agent 3 also takes a caller when it finished its last call less than 10 minutes earlier, even with one caller waiting. Beyond 10 minutes, it starts only with 4 or more waiting, as the code already did. The description's rule disagreed with what happened, so I followed the recorded events. No surrogate was provided for c1 or c2.
   - `sim/simulator.py`: added `RECENT_WINDOW = 10.0` and `agent3_on_phones(t)`. Dispatch rule 3 now starts Agent 3 when the queue is not empty and either 4 or more are waiting or `agent3_on_phones(t)` holds. Agent 3's last completion comes from `today` at the start and from the window after that.
   - `description.md`: rewrote the Agent roles sentence and dispatch rule 3 to match. Nothing else changed.

## Final counts (last `check_logic.py` run)

| Component | Checked | Mismatches |
|---|---|---|
| C1 start or wait | 4986 | 0 |
| C2 which caller | 3944 | 0 |
| C3 which server | 3944 | 0 |
| timing | 7872 | 0 |
| state bookkeeping | 7872 | 0 |

No simulator errors. `fit.py` and `params.json` are unchanged. `log.md` has the round-1 entry.

**Caveats:**
- The `10 minutes` threshold is taken from the recorded decisions, and the check confirms it with zero mismatches. I did not test nearby values. The stage 1 threshold of 95% is met, and the report's note about a stage 2 is not in `check/report.md`, so I did not act on one.
- I did not open `P09U_test`, which holds the full per-step replay output. The reasoning above relies on the summary tables and the recorded data in `data/`.