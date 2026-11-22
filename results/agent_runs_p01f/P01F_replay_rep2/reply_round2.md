I made one change for round 2: Server 2 now starts when at least **3** customers are waiting, not 5. On a made-up test, Server 2 now starts at the moment the third customer is waiting. The validation team still needs to confirm the change against the history.

**Files read since my previous message:** `feedback/round1.md`, `CLAUDE.md` (re-read from disk).

**CLAUDE.md compared with the model:** the System description is unchanged since round 1. I checked each rule and input model in it against `sim/` and they match, except the line I'm now overriding: *"Server 2 starts the customer at the head of the queue only if Server 2 is idle and **at least 5 customers are waiting in the queue at that moment**."*

**Why the threshold changed.** The Server 2 table in `feedback/round1.md` (lines 46–56) shows the real Server 2 always starting when 3 or more are waiting and never when 2 or fewer are:

| Waiting | Real starts |
|---|---|
| 0–2 | 0 out of 5,354 |
| 3 | 739 out of 739 |
| 4 | 153 out of 153 |
| 5–6 | all of them |

Those rows at 3 and 4 waiting account for all 892 logic mismatches in round 1. The example on line 62 fits too: Server 2 started a customer when there were 3 in the system, with Server 1 busy. Part 2 also puts most of the problem on the logic (88–93%). The mean PIT values say the model overpredicted the time in system and underpredicted how busy Server 2 is, which is what a threshold set too high would cause.

**Kept as stated, because the feedback gives no reason to change them:**
- The waiting count is taken after Server 1 has taken its customer.
- Server 2 still checks only when it finishes a service or when someone joins the queue.
- The capacity of 8, how arrivals are admitted, the queue discipline and Server 1's rule all had zero mismatches.
- The arrival and service models are unchanged, and their fitted values are the same as in round 1.

**Changes:**
- `sim/simulator.py`: the default threshold is now 3.
- `sim/fit.py`: the threshold it saves is now 3.
- `sim/params.json`: regenerated.

READY FOR REVIEW
Server 2's start threshold changed from "at least 5 waiting" to "at least 3 waiting", based on the Server 2 table in `feedback/round1.md`. Nothing else changed.