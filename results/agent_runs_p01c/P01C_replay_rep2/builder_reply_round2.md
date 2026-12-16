The collector made one change: Server 2 now starts a customer when **3 or more** customers are waiting, not 5. I've updated the model to match. Nothing else in the System description changed.

**Files read since my previous message:** `CLAUDE.md` (lines 33–82, the System description and input models, read again from disk) and `data/history.jsonl` (read by `sim/fit.py` and `tmp/debug.py`). I also edited `sim/simulator.py` but didn't open it with the Read tool.

## What changed
| Rule | Before | Now (`CLAUDE.md` lines 53, 55) |
|---|---|---|
| Server 2 start rule | starts if idle and at least **5** waiting | starts if idle and "at least 3 customers are waiting in the line at that moment"; "If fewer than 3 are waiting (0, 1 or 2), Server 2 stays idle" |

In `sim/simulator.py` I changed the threshold constant from 5 to 3 (`S2_THRESHOLD = 3`) and updated the docstring to match.

## What is unchanged
I compared everything else line by line with the model, and it already matches:
- **Capacity:** "Capacity is 8 customers in system" (line 39).
- **Balking:** "If this count is 8, the customer balks … `balk` event only" (lines 42–43).
- **Queue:** one first-come-first-served line, and both servers take the customer at the front (line 46).
- **Server 1 rule:** "starts the front customer whenever Server 1 is idle and the line is not empty. No other condition" (lines 49–50).
- **When Server 2 is checked:** "only (a) when Server 2 becomes free, and (b) whenever a customer joins the line — in both cases after Server 1's rule" (line 54).
- **Service:** non-preemptive, same service distribution for both servers (line 58).
- **Order of processing:** start rules are applied Server 1 first, then Server 2. At the same instant, departures go first (Server 1 before Server 2), then arrivals in time order (lines 61–64).
- **Outputs:** the definitions of `y1`, `y2` and `n_balk` (lines 67–69).
- **Input models:** arrivals are a Poisson process with one rate per period, fitted by maximum likelihood; service times are lognormal, fitted by maximum likelihood, with the conditional draw for a customer already in service (lines 74–82).

## Checks
- **Parameters:** I ran `fit.py` again on the same data. The fitted parameters are unchanged (service μ = 0.3055, σ = 0.5523, and the same 16 arrival rates).
- **Made-up test:** with Server 1 busy, Server 2 now starts as soon as the 3rd customer is waiting. With 8 in the system, further arrivals still balk.

READY FOR REVIEW
Changed the Server 2 start threshold from 5 to 3 waiting customers. All other rules and both input models are unchanged.