Round 2 is written and the builder's System description now carries it. The decision maker was unavailable, so I followed their standing note: where the validation report gives clear evidence, I follow it and record the decision for them to confirm.

**What changed, all from `from_test/round1.md`** (problems 1–3)
- **Server 2 threshold: 5 → 3.** Server 2 starts when the queue holds at least 3 customers, counting the front customer. The report's replay reproduces all 240 periods with 3 and only 76 with 5. I checked one cited event, day 1 period 3 at t = 3.419, in `events.csv`: it matches. This contradicts the written "at least 5", so it needs the decision maker's confirmation.
- **Service requirements: exponential → lognormal.** The fit is `mu_log` = 0.3055 and `sigma` = 0.5523 (divisor n). I confirmed the report's KS result myself: lognormal p = 0.27, exponential p ≈ 1e-242. This contradicts the written "use an exponential distribution", so it also needs confirmation.
- **Residual service of a customer already in service:** the lognormal conditioned on T > elapsed, drawn by inverse CDF. Its departure is `t_start + (T − elapsed)`. I did not re-test this one: it rests on the report's check, which I did not rerun.

Everything else in the report was checked and found correct, so I left it unchanged: capacity, balking, Server 1, event order, ids, outputs, record format and the arrival model. `fit()` now returns `lam`, `mu_log` and `sigma`.

**Files:** `spec/round2.md` holds the description, the changes and the open questions. `log.md` has the sources for each change, and `conversation.md` records both decisions as taken under the note. I checked the builder's System description against the round 2 text. Nothing outside that section changed. The splice left a stray carriage return at the end of the section, which I fixed and re-checked.

DESCRIPTION READY: round 2