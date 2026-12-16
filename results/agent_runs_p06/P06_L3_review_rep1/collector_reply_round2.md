Round 2 is written. The report found three problems, and I changed the description for each. The decision maker was unavailable, so I acted under their standing note and recorded the decisions in `conversation.md` and `log.md`.

**Changes to the System description**
1. **Premium choice:** an agent now takes the earliest-arrived waiting Premium, not the most recent. The report found this in 385 of 385 decisions where two or more Premium customers were waiting.
2. **Standard versus Premium:** a Standard customer who has waited 5 minutes or more is still always taken, as the report confirmed (178 of 178). Below 5 minutes, the report shows the share of Standard choices rising steadily with the wait, and no fixed threshold fits. I replaced the cut-off with a step function that reproduces the report's observed shares: 0.05 at 2.5–3 min, 0.175 at 3–3.5, 0.55 at 3.5–4, 0.85 at 4–4.5, and 1.0 at 4.5–5. This is an interim rule. The report does not identify the real mechanism, and I assumed 0 below 2.5 minutes because the report gives no figure there.
3. **Service times:** I replaced the exponential with a lognormal, one distribution for all customers and agents. The report rejects the exponential and offers a gamma or the empirical distribution. I chose the lognormal because my round-1 check on the same 4,574 values gave KS p = 0.97, while the gamma was rejected (p ≈ 4 × 10⁻⁶). The rule for the remaining service of a customer already in service changes accordingly, to a draw from the lognormal conditioned on exceeding the time already served.

The arrival model is unchanged, and the report found no problem with it.

**Files:** the System description in `builder/CLAUDE.md` changed only inside its section, and the headings are intact. The copy is in `spec/round2.md`, with the changes and open questions. Round-2 decisions are in `log.md` (D7–D10).

**Not verified:** I did not check the step function or the lognormal against the event log, because CLAUDE.md forbids reconstructing logic from events. The validation team should check both. The report's own replay for the 3.5-minute threshold was 190 of 240 periods, so the interim rule may still fail some periods.

DESCRIPTION READY: round 2