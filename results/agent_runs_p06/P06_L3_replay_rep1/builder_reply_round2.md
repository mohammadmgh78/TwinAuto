The model now matches the current `CLAUDE.md`. Two rules changed and I updated both. The tests pass.

**Files read since my last message:** `CLAUDE.md` (from disk, re-read before comparing).

**Changes in `sim/simulator.py`**
- **Rule 1 threshold:** it was a fixed 5 minutes. It is now `5 − 0.5 × k`, where k is the number of Standard customers in the queue. The code counts k and applies this only when k ≥ 1.
- **Rule 2 Premium choice:** it was the Premium that arrived most recently. It is now the Premium that arrived earliest (FCFS).
- The `sim/fit.py` estimation and `sim/params.json` are unchanged. The input-model section and the other logic I compared are identical to the previous version.

**Comparison against the current `CLAUDE.md`**
- Rule 1 (line 48) and rule 2 (line 49) differ from my previous build, and I changed both.
- Rule 3 (line 50), arrivals (lines 42–43), order of events (line 54), input models (lines 65–71), outputs (lines 58–61) and interface (lines 90–126) are unchanged.

**Test updates (`tmp/test_sim.py`, my debug tests only)**
- The old scenario 3 expected the Premium to be taken first. Under the new threshold, the Standard customer who waited 4.8 minutes is taken first, so I corrected the expectation.
- New checks: the k-dependent threshold (k = 2, threshold 4.0; a wait of 3.9 gives the Premium, 4.1 gives the Standard), and Premium FCFS between two waiting Premium customers.
- Two test states had idle agents while customers waited, which is not a valid state. I fixed them so all three agents are busy.
- All tests pass: the four hand scenarios, the new threshold and FCFS checks, 300 split-run consistency trials, the 16-period chain, and default-parameter loading.

READY FOR REVIEW