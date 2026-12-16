Round 3 is ready. The round 2 report pointed at the service distribution, so I changed it from exponential to lognormal.

**What the round 2 report showed**
- Part 1 (logic): zero mismatches in every component. The logic needs no change.
- Part 2 (input models): the configuration with service simulated and arrivals historical fails for both outputs (y1 p = 0.021, y2 p = 0.021). Mean PIT is 0.46 and 0.48, so the model overpredicts waits. Service carries 62–67% of the importance. The configurations with service historical all pass.
- The recorded service times have CV 0.50, while exponential has CV 1. The simulated service is too variable, which inflates the simulated waits.

**What I changed**
- Service requirements are now lognormal, with μ and σ fitted by maximum likelihood on the natural logs of all recorded service times. I compared candidate families on those times. Lognormal has the best AIC (15114 vs 15136 for inverse Gaussian, the next best) and a KS p-value of 0.97. Exponential, gamma and Weibull are all rejected.
- The remaining service of a customer already in service (total unknown) is now drawn from the lognormal conditioned on exceeding its elapsed service. A lognormal is not memoryless, so the exponential "fresh draw" rule no longer applies.
- The documents say exponential. The report is clear evidence against it, so under the decision maker's note I followed the evidence. The change is recorded in `conversation.md` for the decision maker to confirm.

**What I did not change**
- The logic, including the 5 − 0.5 × n_S threshold.
- The Poisson arrival models. Their Part 2 configurations pass.

**Files**
- Builder file: only the System description section was replaced. The text before and after it is byte-identical to the previous version.
- `spec/round3.md`, `log.md` and `conversation.md` are updated.

Uncertainty: lognormal over inverse Gaussian rests on the AIC gap of about 22 and the KS results; the round 3 report's Part 2 service configuration will test it.

DESCRIPTION READY: round 3