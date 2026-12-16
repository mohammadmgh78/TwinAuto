The System description changed in the Server 2 rules. I've updated the model to match, and the debug checks pass.

**Files read in this message:** `CLAUDE.md` (from disk, in full). I did not read any other file. I edited `sim/simulator.py` and `tmp/check_sim.py`.

**Differences found, and what changed**

| CLAUDE.md line | Previous model | Current description | Change made |
|---|---|---|---|
| 49: "at least 3 customers are waiting" | threshold 5 | 3 | `OVERFLOW_THRESHOLD = 3` |
| 53: "starts the customer at the head of the queue, that is the customer who has waited longest" | took the tail | head | Server 2 now uses `queue.popleft()` |
| 53: "counting the customer who has just joined" | count taken after the join | same | No change needed. The check already runs after the join. |

Everything else matches the model I built earlier. I compared lines 37 (capacity), 39–43 (arrivals and balking), 45 (queue), 47 (Server 1), 55 (starting service), 57 (departures), 59–61 (same-instant order), 63 (window), 65–68 (outputs), 73–82 (input models), and 84–145 (data and interface). The fit (`sim/fit.py`, `sim/params.json`) is unchanged, since the input models did not change.

**Debug checks (`tmp/check_sim.py`), updated for the new rules, all pass**
- Hand trace: six arrivals at t = 0, all services 10 min. Server 2 starts customer 1 at t = 0, when the third customer joins. At t = 10 the queue has three waiting, so customer 3 starts on Server 2. Results: y1 = 15, y2 = 2/3, no balks. Both match the hand calculation.
- Nine arrivals at t = 0: exactly one balk, as before.
- Window starting at t = 10 with a made-up state: events and end state are correct.
- 200 random runs: capacity and the Server 2 rule hold, with the check now testing the head customer and threshold 3.

One item from before stays as I built it. A step 2a arrival while Server 1 is idle with a non-empty queue cannot occur in a consistent state. The description doesn't cover it, so I join the tail and run the Server 1 check.

READY FOR REVIEW. The only change is the Server 2 rule: threshold 3, and it starts the head of the queue.