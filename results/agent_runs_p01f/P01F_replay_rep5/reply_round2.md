I changed one rule this round: Server 2 now starts at **3 or more waiting** instead of 5. Rerunning a debug scenario shows the new threshold working as intended.

**Files read since my last message:** `feedback/round1.md`, `CLAUDE.md` (System description and Input models, lines 33–67), `sim/simulator.py` (I checked the edited lines with grep).

**CLAUDE.md compared with the model:** the System description has not changed since round 1. I compared it rule by rule with `sim/`:
- **Capacity 8 and balking:** "The system holds at most **8 customers**" and "An arriving customer who finds 8 customers in the system **balks**". Matches `CAPACITY = 8`.
- **Server 1:** "starts the customer at the head of the queue whenever Server 1 is idle and the queue is not empty". Matches.
- **Server 2:** "at least 5 customers are waiting in the queue at that moment", checked "(a) when Server 2 finishes a service, and (b) whenever a customer joins the queue". Matched at 5; changed to 3 this round (below).
- **Order at the same instant:** "Departures … first. Then arrivals … Then starts: first Server 1 …, then Server 2". Matches.
- **Input models:** Poisson arrivals with one rate per period, i.i.d. lognormal service fitted by maximum likelihood, and remaining service from the lognormal truncated to (e, ∞). Matches. The data has not changed, so `sim/params.json` is unchanged.

**Rule changed: the Server 2 threshold, from "at least 5 waiting" to "at least 3 waiting"**
- `feedback/round1.md` line 14: all 892 mismatches are in L4 Server 2. L1 admission, L2 queue discipline, L3 Server 1, timing and state bookkeeping have 0 each.
- Lines 46–56 break the Server 2 decisions down by number waiting:
  - With 0, 1 or 2 waiting, the real Server 2 never starts (2574 + 1665 + 1115 decisions).
  - With 3 waiting it always starts (739 of 739), and with 4 always (153 of 153). The model started in none of these.
  - With 5 and 6 waiting, the real server and the model always agree.
- Lines 62–64 give examples. At day 1, period 3, t=3.419 there were 2 waiting before an arrival joined, so 3 waiting. The real Server 2 started customer 2.
- The cutoff is sharp, so the real rule is "at least 3 waiting". The count is taken when Server 2 decides, after Server 1 has taken its customer. That timing and the triggers (Server 2 finishing a service, or a customer joining) show no mismatches, so I kept them.

In `sim/simulator.py`, `S2_THRESHOLD` went from 5 to 3; the docstring and a comment now record the change. Nothing else changed.

**Input models:** the Part 2 tests failed for every output and configuration (all Holm p = 0.003). The importance scores attribute this mostly to the logic: 0.93 for y1 and 0.88 for y2. The signs fit a Server 2 that started too rarely: the model overpredicted y1 (mean PIT 0.23–0.30) and underpredicted y2 (0.66–0.74). The feedback gives no specific reason to change the arrival or service models, so I kept them.

**Debug check:** in scenario A, at t=21 Server 1 takes one customer and 3 remain waiting, so Server 2 now starts. y2 goes from 0.667 to 0.967.

READY FOR REVIEW
Round 2: the Server 2 overflow threshold changed from at least 5 waiting to at least 3 waiting, based on `feedback/round1.md` lines 14, 46–56 and 62–64. All other rules, the input models and the parameters are unchanged.