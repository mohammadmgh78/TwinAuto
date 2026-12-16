I re-read `CLAUDE.md` from disk and compared it rule by rule with the model. Three things differed, and I updated the simulator for them.

**What changed**

1. **Server 2 threshold:** "at least 3 customers are waiting" (was 5). `S2_THRESHOLD = 3` in `sim/simulator.py`.
2. **Server 2 takes the head of the queue**, the customer who has waited longest (was the tail). The code now uses `queue.popleft()`.
3. **Remaining service ≤ 0:** a customer in service at `t_start` with `total − elapsed ≤ 0` now departs at `t_start`. The code used to raise an error when `total < elapsed`. It now uses `t_start + max(X − e, 0)`.

The queue definition lost its "tail" sentence, but the head rule and the tail-joining rule for arrivals are unchanged. Everything else I compared matches: the capacity and balking rules, the Server 1 rule, the processing order, the outputs, the interface, and input models 1–3. Those input models are unchanged, so `sim/fit.py` and `sim/params.json` did not need regenerating.

**Checks I ran** (debug only, with made-up inputs; no comparison with the event log or the history)

- Fixed arrivals `0.1–0.5` with a 5-minute service: at `t = 0.4`, the third waiting customer triggers Server 2, which takes the head of the queue (customer 1). Customer 2 then starts on Server 1 at `2.5`, after customer 0 departs.
- A customer in service with `elapsed = 2`, `total = 1` and `t_start = 3` departs at `3.0`, as the rule requires.
- The earlier scenario trace still runs without errors.

**Files read in this message:** `builder/CLAUDE.md` (from disk). I also re-ran `tmp/check_inputs_and_debug.py`, which reads `data/history.jsonl` for the service input check and `sim/params.json`. I did not read `data/events.csv`.

READY FOR REVIEW