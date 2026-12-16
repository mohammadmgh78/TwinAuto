The rebuild is done. I changed only the three items listed under "Changes from the previous version", all in `sim/simulator.py`. `sim/fit.py` is unchanged because none of the three changes touch fitting.

**What changed in `sim/simulator.py`:**
- **Picker start rule:** a free picker now also needs the pick queue to be released. That means at least 3 orders in the queue, or the head has waited at least 6 minutes. The new `_released()` helper is called inside `offer()`, next to the existing pack-queue check.
- **Timed check:** the event loop has a new candidate, processed after arrivals at the same instant. It is due at the current head's arrival time plus 6, or at the current instant if that time has already passed. Each head gets one check, tracked by `check_head`, so the loop cannot repeat it. The check runs the offer loop and records nothing.
- **Picker `depart` events:** a `depart` event with server 1 or 2 is now recorded when each pick ends, before the offer loop runs.

**Checks I ran:**
- `python sim/fit.py data` ran and saved `sim/params.json`. The values are unchanged from the previous fit, since fitting did not change.
- `tmp/check_rebuild.py` ran one simulation with `record=True` on the first recorded period with a non-empty state. It returned `y`, `events`, `state` and `inputs` in the required format. I did not compare the outputs with the history.

**Files read this round:**
- `CLAUDE.md`
- `sim/simulator.py`
- `sim/fit.py`
- `data/history.jsonl`, read by `tmp/check_rebuild.py` to find one recorded state

**Issue I did not change:** in the picking-finish branch, the pack-queue entry still sets `q` to the order's arrival time (`"q": order["arr"]`). The Interface says `q` is the time the order joined that queue, which is the pick-end time. This is not in the Changes subsection, so I left it alone under the rebuild rule. The collector may want to correct it.

READY FOR REVIEW