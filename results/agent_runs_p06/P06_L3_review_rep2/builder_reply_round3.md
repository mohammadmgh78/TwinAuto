I re-read `CLAUDE.md` from disk and updated the completion rule. The rest of the model already matched the description.

**What changed vs. the previous build**
- **Lines 58–62 (completion rule):** the previous rule (3.5-minute threshold, then earliest Premium) is replaced by Cases A/B/C:
  - Case A (no Premium waiting): take S*, no draw.
  - Case B (no Standard waiting): take P*, no draw.
  - Case C (both waiting): draw one U from `rng`, take S* if U < p(w), else P*.
- **Lines 66–76 (p(w) table):** new. `_p_take_standard(w)` implements it with the stated lower-bound-inclusive, upper-bound-exclusive intervals.
- **Line 103 (input 5):** new. Case C is the only place a choice draw is made.
- **Removed:** `WAIT_LIMIT` and the 3.5-minute rule.

**Unchanged, verified against the current text:** lines 44–46 (event order), 50–52 (arrival rule), 79–80 (waiting time at the completion's current time), 85–87 (outputs), 91–93 (Poisson arrivals), 95–97 (lognormal service and its fit), 99 (in-service draw), 101 (fixed service), and 135–156 (interface). The fit code and `sim/params.json` are unchanged, so I did not refit.

**Debug checks** (`tmp/debug_sim3.py`, made-up inputs):
- The p(w) table matches at every boundary: 2.49/2.5, 2.99/3.0, 3.24/3.25, 3.49/3.5, 3.74/3.75, 3.99/4.0, 4.24/4.25, 4.49/4.5.
- Case A takes S and Case B takes P.
- In Case C with w = 4.6 (p = 1), S is always taken. With w = 2.0 (p = 0), P is always taken.
- A counting wrapper on `rng.random` shows exactly one uniform per Case C completion, and none in Case B.
- Full simulated periods from an empty state run and keep events in time order.

**Choices I made:**
- Case C draws U even when p(w) = 0 or 1, since the rule says "each completion in Case C makes exactly one draw".
- For w in [4.0, 4.5), the table lists 0.84 for both sub-intervals, so the code returns 0.84 for the whole range.

READY FOR REVIEW

Files read since my last message: `builder/CLAUDE.md` (read from disk this round); `builder/sim/simulator.py` (checked by Grep after editing). I also wrote the test scripts `builder/tmp/debug_sim3.py` and `builder/tmp/debug_sim2.py`, and reran the latter.