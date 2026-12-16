I re-read `CLAUDE.md` from disk. The System description changed in Rule B, and I updated the model to match. Nothing else differed.

**Differences found and implemented**

- **Rule B 1 threshold.** It is now "`has waited at least 5.0 − 0.5 × n minutes`", where n is the number of Standard customers waiting, counted before the taken customer leaves. The old code used a fixed 5.0. The code now counts `n_s` over the whole queue before any removal and tests `t − arr ≥ 5.0 − 0.5·n_s`.
- **Rule B 2 selection.** It is now "`the Premium customer who has waited longest, that is the waiting Premium customer with the earliest arrival time`". The old code took the latest-arriving Premium. Ties go to the first Premium in queue order.

**Compared and unchanged:** Rule A; Rule B 3 (earliest Standard); Rule C; the "When rules are checked" paragraph (the wording changed, but only to refer to the new threshold); the same-instant processing order; the waits and outputs definitions; the starting-state rules; both arrival input models; the service-time input model. The fit (`sim/fit.py`) and `sim/params.json` do not depend on the changed logic, so they are unchanged.

**Debug checks (`tmp/smoke_test.py`):** I updated the Rule B checks to the new rules and added two threshold cases. All pass:
- One Standard waiting 4.4 min (below 4.5) → the Premium with the earliest arrival is taken, not the latest.
- Two Standard waiting, earliest at 4.5 min (threshold 4.0) → that Standard is taken by Rule B 1.
- Two Standard waiting, earliest at 3.8 min → a Premium is taken.
- A Standard waiting 5 min with one Standard in the queue → taken, as before.
- The earliest Standard waiting 3.5 min with two Standard waiting → Rule B 3 takes the earliest Standard.

Test 6 in the script uses a state that the system cannot reach (idle agents with a queued customer), so it does not test anything; I left it as it was.

READY FOR REVIEW. Summary: rebuilt Rule B to the new description (threshold 5.0 − 0.5·n, earliest-arriving Premium in Rule B 2). The other rules and both input models are unchanged.

Files read in this message: `CLAUDE.md` (from disk). Files edited: `sim/simulator.py`, `tmp/smoke_test.py`.