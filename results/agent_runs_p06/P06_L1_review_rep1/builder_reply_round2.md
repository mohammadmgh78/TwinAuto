I re-read `CLAUDE.md` from disk and compared it with the model. Files read in this round: `CLAUDE.md`.

**What changed:** Only rule 1 of the customer choice. The earlier build used a fixed 5-minute threshold. The description now sets it to `5 − 0.5 × n_S`, where `n_S` is the number of Standard customers in the queue at time t, counting the earliest one, before the chosen customer leaves.

Quoted lines I compared:
- Rule 1 (lines 45–46): "Let n_S be the number of Standard customers in the queue at time t … at least 5 − 0.5 × n_S minutes … 4.5 minutes with one, 3 minutes with four, 2 minutes with six, and 0 or less with ten or more."
- Rules 2 and 3 (lines 47–48), and the arrival, service, processing-order, start-state, and outputs sections (lines 37–62): unchanged from my build.
- Input models (lines 66–72): unchanged. Interface (lines 89–127): unchanged.

**Code changes** (`sim/simulator.py`, `_choose_index`): the function now counts Standard customers in the queue before any removal, then applies the threshold `5 − 0.5 × n_S`. The rule 2 and rule 3 branches are unchanged. The `STANDARD_PATIENCE = 5.0` constant is now the base value of that threshold.

**Checks (made-up queues, in `tmp/`):** rule 1 picks the expected customer at the threshold boundary for n_S = 1, 4, 6 (waits just below and above 4.5, 3, and 2 minutes), and takes the Standard customer for n_S = 10 and 12 at zero wait. With no Standard waiting, it takes the Premium. The earlier smoke run and the remaining-service check still behave as before.

**Not changed:** `sim/fit.py` and `sim/params.json` are unchanged, because no input model changed. I did not re-run the fit.

READY FOR REVIEW — rule 1 now uses the threshold `5 − 0.5 × n_S`. Logic and input models otherwise unchanged from the previous build.