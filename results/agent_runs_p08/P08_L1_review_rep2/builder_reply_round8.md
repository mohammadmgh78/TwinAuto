I re-read CLAUDE.md from disk. It is the same as the version I last rebuilt against, so the model needs no changes this round.

READY FOR REVIEW

**Files read since my previous message:** `CLAUDE.md` (from disk). I also ran `sim/fit.py` (which read `data/history.jsonl`) and `tmp/smoke.py`. I did not re-read the `sim/` source files this round.

**Comparison.** Nothing differs from the last rebuild. I compared these lines against the code I last edited:

- Rule 1 (line 58, 5-minute threshold) → `sim/simulator.py:18`.
- Rule 2 (line 59, `p_E` for periods 0–2, else `p_S`/`p_P` by previous queue customer) → `sim/simulator.py:258-261`.
- Rules 3 and 4 (lines 60–61) → `sim/simulator.py:262-266`.
- Arrivals (lines 41–43), patience (lines 47–48), service (line 52), processing order (lines 71–73) → event loop, `sim/simulator.py:281-321`.
- Outputs (lines 79–82) → `sim/simulator.py:323-333`.
- Input models (lines 86–96) → `sim/fit.py` and `sim/simulator.py`, as in the last round.
- Interface (lines 117–157) → unchanged.

**Tests.** The refit gives the same parameters as before: `p_E` = 0.308, `p_S` = 1.0, `p_P` = 0.0. `tmp/smoke.py` passes.