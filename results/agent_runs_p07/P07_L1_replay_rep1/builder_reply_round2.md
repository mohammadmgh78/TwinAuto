The System description changed in one place, and I've updated the model to match. Everything else already matched.

**Changed: rule 1 threshold.** The description now reads "T = max(1, 5 - 0.8 m), where m is the number of Premium customers that have started service since the most recent Standard customer started service today." The model used a fixed 5-minute threshold.

- `sim/simulator.py` now computes `T = max(1, 5 - 0.8 m)` at each instant an agent becomes free. Rule 1 fires when the longest-waiting Standard has waited at least T.
- `m` is a counter. It resets to 0 when a Standard starts, and increases by 1 when a Premium starts. It is initialised by scanning `state['today']['starts']` in order, so starts from earlier periods of the same day count. Starts in the current window update it. When no Standard has started today, it counts from the day start, which the same counter gives.
- `today` is read but never modified, as the interface requires.

**Compared and unchanged:** these lines match what the code already does.
- Rules 2 and 3 ("Otherwise, if at least one Premium customer is waiting, take the Premium customer who has waited longest" and "Otherwise (no Premium customer is waiting), take the Standard customer who has waited longest").
- Same-instant order: completions before calls, agents in increasing number, Premium before Standard on ties.
- Arrival and service rules, and the remaining-service draw.
- Input models: Poisson rates per period, lognormal service. `sim/fit.py` and `sim/params.json` are unchanged, since no input model changed.

**Tests:** `tmp/smoke_test.py` passes, including four new threshold cases:
- m = 2 gives T = 3.4, so a Standard waiting 4 minutes is taken first.
- m = 0 gives T = 5, so the Premium is taken first.
- m = 10 gives T = 1.
- A Standard start resets m, so one Premium after it gives m = 1.

These are checks on hand-made states only. I did not compare outputs or events with the recorded history.

READY FOR REVIEW

**Files read in this message:** `CLAUDE.md` (from disk), `sim/simulator.py` (from disk). `tmp/smoke_test.py` was edited but not re-read; I wrote it earlier in this session.