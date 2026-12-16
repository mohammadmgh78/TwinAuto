The rebuild is done. Only the two changed rules were touched: the picker start rule and the offer-loop check times. `fit.py` was not changed, because nothing in the changes concerns it.

**Files read since my last message:** `CLAUDE.md` (from disk), `sim/simulator.py`, `sim/fit.py`. I also wrote `tmp/run_once.py` and read `data/history.jsonl` through that script.

**What changed in `sim/simulator.py`:**
- **Picker start rule:** `RELEASE_DELAY = 6.0` is a new constant. A new `_released(order, t, arriving_id)` lets the head order start only if `arr + 6.0 <= t`, or if the current event is the arrival of a different order (`arriving_id` is set only for arrival events, and the head is not the arriving order). `offer()` now checks this before a picker starts. The picker rule for the pack-queue limit is unchanged.
- **Offer-loop check times:** a new `next_release_time(t)` returns the earliest `arr + 6.0` after `t` among queued orders. The main loop adds it as a candidate event with priority 4, so it runs after pick-end, pack-end and arrival events at the same instant. Check instants are not recorded in `events`. Only the offer loop runs there.
- The arrival branch now calls `offer(t, a["id"])`. The other offer calls are unchanged.

**Interpretation choices:**
- "Arrival event of another order" is taken as: the head order is not the order arriving at that event. Since the queue is first-come-first-served and arrivals are processed in id order, every other queued order was already queued before the arrival.
- Check instants are only scheduled for queued orders whose `arr + 6.0` is still in the future, so the loop always advances.

**Run results:**
- `python sim/fit.py data` ran and saved `sim/params.json`. The parameters are the same as before, because the fitted models are unchanged.
- `simulate_period` ran once with `record=True` on the first recorded state. It returned `y`, `events`, `state` and `inputs` in the required format. The output was `y = (2.99, 9.65, 0.0, 0.63)`, with 21 events. I did not compare these with the recorded outputs, as the CLAUDE.md requires.

READY FOR REVIEW