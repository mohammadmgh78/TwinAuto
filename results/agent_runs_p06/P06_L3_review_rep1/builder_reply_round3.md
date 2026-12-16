I re-read CLAUDE.md from disk and compared it with the model. Only rule 3 changed, and I've updated the model to match. Everything else matches what I built last round.

**Files read since my last message:** `CLAUDE.md` (from disk, read in full). I also ran the debug scripts `tmp/smoke_rule3.py` and `tmp/smoke_rules.py`. I did not read `data/` this round, and I did not open `data/events.csv`.

**Comparison, rule by rule and input model by input model**
- Lines 47–49 (agent-free rules 1 and 2: no Standard → P*; no Premium → S*): unchanged.
- Line 50 (rule 3): **changed.** The old version used w ≥ 5 → S*, else S* with probability q(w) drawn from `rng`. The new version is deterministic: if w + 0.5 × nS ≥ 5, take S*; otherwise take P*. Here nS counts all waiting Standard customers, including S*.
- Line 52 (rule 3 is tested only when an agent becomes free): unchanged.
- Lines 54, 56–58 (ties; order at the same instant): unchanged.
- Line 62 (outputs): unchanged.
- Line 66 (Poisson arrival rates per type and period): unchanged.
- Line 68 (lognormal service, MLE of mean and SD of logs): unchanged.
- Line 70 (remaining service: lognormal conditioned on T > e, by inverse CDF): unchanged.
- Lines 87–125 (interface): unchanged.

**What I changed in `sim/simulator.py`**
- `select_from_queue` now implements rule 3 as written. It counts `n_s` in the queue, computes `w + 0.5 * n_s`, and compares with 5.
- I removed the q(w) step function, `_Q_STEPS`, and the `rng` draw from the agent-free rule. `rng` is still used for arrivals, service requirements, and remaining service.
- The module docstring now describes rule 3 as deterministic.

**What I did not change:** `sim/fit.py` and `sim/params.json`. The input-model fit is the same as last round, so the parameters did not change.

**Debug checks on made-up states** (not validation):
- nS=1 at w=4.0 (sum 4.5 < 5) → P*. nS=2 at w=4.0 (sum 5.0) → S*. nS=3 → S*. The exact boundary, nS=4 at w=3.0 (sum 5.0), → S*.
- No Premium waiting → S*. No Standard waiting → P*.
- The earlier scenario still gives y = (6.0, 2.25). At t=10 the Standard that waited 9 minutes is taken by agent 1, and the earliest Premium calls go to agents 2 and 3.
- Remaining-service draws stay above the elapsed time, and the mean at e=0 is 2.98.

Nothing in the checks above compares the simulator with the history.

READY FOR REVIEW. Summary: rule 3 is now the deterministic threshold w + 0.5 × nS ≥ 5 with no random draw. The q(w) step function is removed. The rest of the model is unchanged.