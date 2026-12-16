The model is rebuilt to the current System description. Three things changed, and the rest matched.

**What changed in `sim/simulator.py`:**
1. **Capacity:** `CAPACITY` 7 → 8. This covers the balk rule, which is line 43 and step 3 (line 59).
2. **Server 2 threshold:** `S2_THRESHOLD` 5 → 3. This covers the Server 2 rule (line 50) and the check rule (line 51).
3. **Server 2 queue discipline:** it now takes the head of the queue, the one who has waited longest, the same customer Server 1 would take. Before, it took the tail. The change is in `server2_check`, which now calls `queue.pop(0)`.

**Compared and unchanged:**
- Entities and capacity, service non-preemptive (lines 37–39).
- Arrivals and balking, the joining tail rule and balks not causing a check (lines 43–45).
- Server 1 rule (line 49).
- Server 2 check moments (a) and (b) (line 51).
- Order of processing (lines 57–61).
- Recording and outputs (lines 65–69).
- Input models, Poisson per-period rates and lognormal service with the conditional remaining-service draw (lines 74–82).
- Interface and state format (lines 122–136).

**Parameters:** the arrival rates and lognormal μ and σ come from data inputs, which the three changes do not touch. So `sim/params.json` is unchanged, and I did not refit.

**Debug checks, on made-up inputs only:**
- The replay checker in `tmp/debug_sim.py` now enforces the head rule for Server 2 and the new capacity and threshold through the imported constants. Five random runs had 0 violations.
- Splitting a run at four cut points reproduced the unsplit run's events exactly.
- The conditional remaining-service draw always gave S > e.
- The initial-state run now shows Server 2 taking the head of the queue (customer −2 at t = 3.94).

I did not run any validation or goodness-of-fit tests.

**Files read since my previous message:** `CLAUDE.md` (re-read from disk). `sim/simulator.py`, lines 1–20 and 128–155 only. I also edited `tmp/debug_sim.py` but did not re-read it. No `data/` files were read this round.

READY FOR REVIEW — Summary: CAPACITY 7→8, S2_THRESHOLD 5→3, and Server 2 takes the head of the queue instead of the tail. All other logic and the input models are unchanged, and params.json is unchanged.