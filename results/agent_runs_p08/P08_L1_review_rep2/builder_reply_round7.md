I re-read CLAUDE.md from disk. It is the same as the version I rebuilt against last round, so the model needs no changes.

READY FOR REVIEW

**Files read since my previous message:** `CLAUDE.md` (from disk). The fit run read `data/history.jsonl`, and I ran `tmp/smoke.py`. I did not re-read `sim/simulator.py` or `sim/fit.py` this round. I compared the rules against the code as I last edited it.

**Comparison.** Nothing differs. The lines I compared:

- Rule 1, line 58 ("at least 5 minutes"): `STD_PRIORITY_WAIT = 5.0`, `sim/simulator.py:18`.
- Rule 2, line 59 (`p_E` for periods 0–2; otherwise `p_S`/`p_P` by previous queue customer): `sim/simulator.py:258-261`.
- Rules 3 and 4, lines 60–61: `sim/simulator.py:262-266`.
- Arrivals, lines 41–43: `sim/simulator.py:301-321`.
- Patience, lines 47–48: `pat_end` handling, and service is not interrupted.
- Service, line 52, and order of processing, lines 71–73: event loop order at `sim/simulator.py:281-321`.
- Outputs, lines 79–82: `sim/simulator.py:333` and `sim/simulator.py:324-331`.
- Arrivals model, line 86: `_poisson_times` from `t_start`.
- Patience model, line 87: per-type Weibull, `_patience_draw` and `_patience_draw_given_exceeds`.
- Standard-first probabilities, lines 88–95: `sim/fit.py:202-211` and `sim/simulator.py:212-238`.
- Service model, line 96: `_service_draw` and `_service_draw_given_exceeds`.
- Interface, lines 117–157: unchanged, and implemented as before.

**Tests.** I refitted, and `sim/params.json` is unchanged: `p_E` = 0.308, `p_S` = 1.0, `p_P` = 0.0. `tmp/smoke.py` passes.