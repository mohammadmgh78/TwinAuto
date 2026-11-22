I changed one rule for round 2: Server 2 now starts a customer when at least **4** are waiting instead of 5. The report shows that Server 2's rule is too strict, but not what the right number is, so 4 is my judgment call.

**Files read since my last message:** `feedback/round1.md` and `CLAUDE.md` (the whole file, re-read from disk).

**CLAUDE.md compared with the model:** the System description is unchanged since round 1. I checked the capacity, balking, queue order, Server 1, the Server 2 threshold and check moments, the same-instant order, the outputs, and all three input models. Before this round's change, the model matched every one, including "Server 2 starts the customer at the head of the queue only if Server 2 is idle and **at least 5 customers are waiting in the queue at that moment**".

**What the feedback shows:** the report has only Part 2 (input models), no step-replay section.
- **Lines 26–27:** almost all the error comes from the logic, not from the input models (logic share 0.93 for `y1` and 0.89 for `y2`; arrivals and service 0.00–0.09).
- **Lines 13–18:** in all three setups, `y2` has mean PIT 0.65–0.71, so the model gives Server 2 too little work. `y1` has mean PIT 0.23–0.30, so the model gives customers too much time in the system. W is 0.15–0.27, against 0.044–0.057 expected if the model were right, and every p-value is 0.003.

Both point the same way: in reality Server 2 joins in more readily than the stated rule allows. Of the stated rules, the Server 2 threshold is the one that moves both outputs this way. Changing the capacity of 8 would push `y1` and `y2` in the same direction, not opposite ones. Changing when Server 2 checks would do nothing, because the queue only grows when someone joins, and the model already checks then.

**Rule changed:**
- **From:** Server 2 starts the head of the queue only if it is idle and at least 5 are waiting.
- **To:** at least 4 waiting.

That is the same as "at least 5 customers in the system, counting Server 1's customer", because Server 1 is always busy when people are waiting. This is the smallest change that fits the direction. The check moments, the order at the same instant and every other rule are unchanged. `S2_THRESHOLD` is now set at the top of `sim/simulator.py`, so the next round can adjust it again if the threshold should be lower still.

**Debug run on a made-up state:** with 3 waiting and Server 1 busy, one arrival made 4 waiting and Server 2 started the head of the queue. The event record and end state were correct. The input models and `sim/params.json` are unchanged.

READY FOR REVIEW
Round 2: the Server 2 threshold is lowered from at least 5 waiting to at least 4, based on `feedback/round1.md` lines 13–18 and 26–27. Everything else is as in round 1.