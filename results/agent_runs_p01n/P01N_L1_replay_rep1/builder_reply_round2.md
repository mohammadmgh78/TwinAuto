The collector changed one rule, and the model now matches the disk copy.

**Files read this round:** `builder\CLAUDE.md` (re-read from disk). I also searched `builder\sim\` for the threshold constant (Grep), which showed only `sim\simulator.py`. I ran `sim/fit.py` on `data/history.jsonl`, which regenerated `sim/params.json`. I did not open `data/events.csv`.

**What differed:** the Server 2 start rule now reads "at least 3 customers are waiting in the queue". My build used 5. I changed `SERVER2_MIN_WAITING` in `sim/simulator.py` from 5 to 3 and updated the module docstring to match.

**Rule-by-rule comparison of the current disk copy against the model:**
- Capacity and balking (lines 38, 44–46): N < 8 admits, N = 8 balks. Unchanged, matches.
- Service and FCFS (lines 39–40, 50–52): non-preemptive, departure = start + requirement, FCFS. Unchanged.
- Start rules (lines 56, 58–60): Server 1 first, then Server 2 with threshold 3 on the queue after any Server 1 start. **Changed (5 → 3).**
- Event order and window start (lines 59, 64): unchanged.
- Outputs (lines 70–72): unchanged.
- Arrivals (lines 78–81): one rate per period, balkers included, unchanged.
- Service (lines 85–87): lognormal, MLE fit, conditional remaining draw. Unchanged.
- Interface (lines 120–141): unchanged.

The fitted parameters are unchanged (mu = 0.30548, sigma = 0.55227), because the threshold does not affect the input fit.

**Checks (on made-up inputs only):**
- Hand-worked example with threshold 3: Server 1 starts customer 0 at t=1, Server 2 starts customer 1 at t=4, and customers 8 and 9 balk at t=9 and t=10. My first expected value was wrong (I miscounted the queue), so I corrected the expectation after checking the rule by hand. The model's output was right.
- Splitting a window at t=14.7 and handing off the state reproduces the unsplit event log exactly for 5 seeds, and the Server 2 busy time adds up.
- A smoke run over 16 periods with simulated inputs completes.

READY FOR REVIEW — the model now implements Server 2's threshold of 3 from the current System description; the rest of the rules and input models were already unchanged.