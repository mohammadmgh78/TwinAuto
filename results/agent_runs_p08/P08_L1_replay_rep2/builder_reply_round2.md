The rule 1 change is in `sim/simulator.py`. The threshold test passes, and the earlier debug scripts still pass.

**CLAUDE.md compared rule by rule.** Only rule 1 differs from my previous build. The new text (line 64) reads: "Let the wait threshold W at time t be 2 minutes if a Standard customer hung up less than 10 minutes before t, and 5 minutes otherwise. The look-back covers the whole current day… including hang-ups already recorded in `today` and hang-ups simulated earlier in this run; a hang-up at exactly time t counts." The other sections, lines 39–53 (arrivals, handling, patience), 55–58 (service), 66–68 (rules 2 and 3), 72–76 (instant order), 80–85 (outputs), 89–93 (input models), and 136–152 (interface), match my build.

**What changed in `sim/simulator.py`**
- The fixed 5-minute limit is replaced by `W_SHORT = 2`, `W_LONG = 5` and `HANGUP_LOOKBACK = 10`.
- `_choose` takes the time of the latest Standard hang-up and sets W from it. It applies W when the Standard customer waited at least W.
- The latest Standard hang-up starts from `today['hangups']` over the whole day. Each Standard hang-up in this run updates it in step 1, before choices at the same instant, so a hang-up at exactly t counts.
- `sim/fit.py` and `sim/params.json` are unchanged, since no input model changed.

**Tests**
- `tmp/test_rule1_threshold.py` (new): a hang-up 5 minutes before t gives W = 2, so a Standard customer waiting 3 minutes is taken. A hang-up exactly 10 minutes before gives W = 5, so the Premium customer is taken. Premium hang-ups are ignored, and a 6-minute wait is taken regardless. All pass.
- `tmp/test_sim.py` and `tmp/test_random.py` still pass.

Not checked: the new rule against the recorded outputs, which is left to validation.

Files read this turn: `CLAUDE.md` (full re-read from disk). I edited `sim/simulator.py` and ran the tests in `tmp/`; I did not re-read `simulator.py` itself, and I did not open `data/` or `sim/params.json`.

READY FOR REVIEW — rule 1 now uses the 2/5-minute threshold based on the latest Standard hang-up over the whole day.