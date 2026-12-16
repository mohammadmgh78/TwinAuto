Round 3 is ready. Part 1 of round 2 was clean. Part 2 rejected the service model, so I changed the service family.

**What the report showed**

- Part 1: zero mismatches in every logic component, and no simulator errors. The Server 2 threshold of 3 is confirmed.
- Part 2: the configurations that simulate service are rejected for y1 (p = 0.020 and 0.012) and y2 (p = 0.006). Service carries 0.91 of the importance for y1 and 0.78 for y2. The configurations with recorded service pass, and the arrival model passes when arrivals are simulated.

**What I changed**

- **Service family:** exponential → **lognormal**, with one set of parameters for both servers, all periods and all days. The requirement is exp(M + S·Z), with M and S fitted by maximum likelihood.
- **Choice of family:** I compared candidates on the recorded service times. The lognormal has the lowest AIC and is not rejected (KS p = 0.27). The gamma, Erlang, Weibull and inverse Gaussian were worse or rejected, and the exponential was far off.
- **Remaining service of a customer already in service:** a lognormal is not memoryless, so the draw is now conditioned on the time already elapsed (inverse CDF on the interval from F(e) to 1).
- **Unchanged:** the logic, including the Server 2 threshold of 3, and the arrival model.

The change is recorded in `spec/round3.md`, `log.md` and `conversation.md`. I have not verified the lognormal choice with a validation run; the next report is the check. The change was made under the decision maker's note, so they should confirm it when available. If they overrule it, the exponential returns and the same rejections should reappear.

**Files**

- `builder/CLAUDE.md`: only the System description section changed. The rest of the file is byte-identical to the round 1 backup.
- `spec/round3.md`: the description, changes from round 2, and open questions.

DESCRIPTION READY: round 3