Round 3 is written. The round 2 report was clean on logic, and its Part 2 showed a real input-model error, so I changed the service-time family.

**What the round 2 report showed**
- **Part 1 (logic):** zero mismatches in every component, with no errors. The round 1 fixes hold in every state the history visited.
- **Part 2 (input models):** one configuration is rejected: arrivals fixed to history, Standard fixed to history, service simulated. Both outputs fail (y1: Holm p = 0.021; y2: p = 0.021), and the mean PIT is below 0.5, so the model's waits are too long. Every configuration with service fixed to history passes, and so does all-simulated. That points at the service model.

**The change: service times, exponential → lognormal**
- The recorded service times have a coefficient of variation of 0.50, while an exponential has 1.00. Exponential is rejected (KS D = 0.29). Gamma, Erlang and Weibull are also rejected.
- A lognormal fits the recorded service times well (KS p = 0.97), with the highest likelihood among the two-parameter families. The inverse Gaussian also fits (p = 0.46) but with a lower likelihood.
- For a customer already in service at the start of a window, the remaining time is now drawn from the lognormal conditioned on exceeding the elapsed service. The exponential's memorylessness no longer applies.

**Choices and open points**
- The documents said exponential, so this overrides the decision maker's text. I took it under the standing note, on the report's evidence, and recorded it in `conversation.md` for their review.
- Logic and arrival models are unchanged.
- The Standard threshold (5.0 − 0.5n) is confirmed in the states the history visited, but it is still covered only sparsely for seven or more Standard customers waiting.

**Files**
- `collector/spec/round3.md`: the description, changes and open questions.
- `collector/log.md`: round 3 decisions 15–17, with their sources.
- `collector/conversation.md`: the round 3 decisions, taken under the note.
- `collector/tmp/service_families.py`: the family comparison.

The next step is the round 3 validation report. The builder's section now matches `spec/round3.md`.