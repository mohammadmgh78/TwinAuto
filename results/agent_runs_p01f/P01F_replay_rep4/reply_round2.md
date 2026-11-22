I changed one rule: Server 2 now starts a customer when 3 or more are waiting, not 5. I made no other changes.

**What I changed:**
- The Server 2 rule in `sim/simulator.py`: the threshold is now **at least 3 waiting** (including the customer Server 2 takes, counted after Server 1 has taken its customer). The System description said at least 5.
- When Server 2 checks stays as written: only when Server 2 finishes a service or when a customer joins the queue.

**Why:** the Server 2 table in `feedback/round1.md` (lines 46–56) shows that whenever Server 2 was idle and checked:
- with 0, 1 or 2 waiting, the real Server 2 never started anyone (lines 50–52);
- with 3 waiting it always started (739 of 739), and with 4 waiting it always started (153 of 153) (lines 53–54). My model stayed idle in all of these, and they are all 892 mismatches;
- with 5 or 6 waiting, both started (lines 55–56).

The examples on lines 62–64 match this: Server 2 started when a new arrival brought the queue to 3.

**What I kept:**
- **Rest of the logic:** admission, queue discipline, Server 1, timing and state bookkeeping had 0 mismatches (lines 11–16), so I left them alone.
- **Input models:** the importance scores put about 0.9 of the misfit on logic (lines 85–88). The low mean PIT for `y1` and high one for `y2` fit a Server 2 that started too rarely. Nothing in the feedback points to the arrival or service models, so the Poisson-per-period arrivals and lognormal service are unchanged, and so is `sim/params.json`.

**Debug check:** I reran the made-up burst of arrivals from round 1. Server 2 now starts when the 3rd customer is waiting (time 1.3); balking at capacity 8 is unchanged.

**Files read since my previous message:** `feedback/round1.md` and `CLAUDE.md` (System description, lines 33–66).

READY FOR REVIEW
Server 2 now starts when at least 3 are waiting (changed from 5 because of the Server 2 table in `feedback/round1.md`). Everything else is unchanged.