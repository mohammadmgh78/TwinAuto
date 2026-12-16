I re-read CLAUDE.md from disk and compared it with the simulator, rule by rule and input model by input model. One rule changed; everything else matches.

**Files read since my previous message:** `CLAUDE.md` (full file, from disk), `sim/simulator.py` (lines 255–280 before editing). Scripts run: `tmp/debug_rule_order.py` (new), `tmp/debug_split.py`.

**What changed: the agent's choice rule (CLAUDE.md lines 64–67).** The description now reads:
- "1. If the Standard customer who has waited longest in the queue has waited at least 5 minutes, the agent takes that Standard customer."
- "2. Otherwise, if the Standard customer who has waited longest in the queue has waited at least 2 minutes and at least one Standard customer hung up during the last 10 minutes (…a hang-up exactly 10 minutes ago does not count)… Hang-ups count from the start of the current day… [and] do not count [from earlier days]."
- "3. Otherwise, if at least one Premium customer is waiting, the agent takes the Premium customer who has waited longest."
- "4. Otherwise (no Premium customer is waiting), the agent takes the Standard customer who has waited longest."

My previous build had the 2-min/hang-up test as the only Standard-priority rule. I now implement it as four rules in that order: the 5-minute Standard rule comes first and is unconditional, then the 2-minute + recent-hang-up rule, then Premium, then Standard. The 5-minute constant is now a separate constant from the 2-minute one.

**Unchanged, quoted from CLAUDE.md:**
- Lines 35–37 (three agents, one queue, customer attributes).
- Lines 41–42 (independent Poisson arrivals, 16 rates per type).
- Lines 46–47 (hang-up at patience; no re-calls).
- Lines 51–52 (non-preemptive service; same distribution for both types).
- Lines 56–58 (free agent takes a call at once, lowest number; otherwise join queue in arrival order).
- Lines 69–71 ("waited longest" definition; customer taken starts service at once).
- Line 75 (event order: completions, hang-ups, calls with Premium first).
- Lines 79–82 (y1–y4).
- Lines 86–89 (Poisson rates, Weibull patience conditioned on waited time, lognormal service conditioned on elapsed time).
- Lines 133–150 (interface, including `today`, `ids`, `fixed`, `rng`, `t_start`/`t_stop` and the record format).

`fit.py` and `sim/params.json` are unchanged, since no parameter depends on the choice rule.

**Debugging (made-up states, not validation):** the six cases in `tmp/debug_rule_order.py` all give the expected choice: a Standard waiting 5 min is taken; 3 min with a hang-up 9 min ago is taken; 3 min with a hang-up exactly 10 min ago is not; 1 min with a recent hang-up is not. The split-consistency test still matches the whole run.

READY FOR REVIEW