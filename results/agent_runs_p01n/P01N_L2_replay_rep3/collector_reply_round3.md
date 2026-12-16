Round 3 is written. The round 2 logic is clean, so the change is to the service input model.

**What changed**
- **Service family: exponential → lognormal.** In the round 2 report, the configuration with historical arrivals and simulated service fails for both outputs (y1 W 0.072, y2 W 0.070, against about 0.04; Holm p = 0.003), and service carries 0.82–0.86 of the importance. The recorded service times fit a lognormal much better than an exponential (AIC 10115 against 13015; KS p = 0.27 against 0.0).
- **Customers already in service** now draw their remaining time from the lognormal conditioned on having lasted longer than their elapsed time. The memoryless shortcut no longer applies.
- **One parameter pair** for both servers and all periods. Per-period CV (0.53–0.63) and the server means and CVs show no variation to model.
- **Arrivals and logic are unchanged.** Part 1 has zero mismatches, and the arrival configuration in Part 2 passes.

The builder's file changed in exactly the two service paragraphs; the rest is identical to the round 2 version.

**Decision under the standing note.** The documents name exponential service, but this report clearly contradicts it. I recorded the change in `conversation.md` so the decision maker can confirm or overrule it. If they overrule it, the round 2 Part 2 failure needs another explanation.

**Still open**
- The "all simulated" y1 result in round 2 was marginal (W 0.059 against 0.045, p 0.020). It will be judged on the round 3 report.
- The order of simultaneous departures from Server 1 and Server 2 is still untested.

Files are in the collector folder: `spec/round3.md`, `log.md`, `conversation.md`, and `tmp/service_families.py`.

DESCRIPTION READY: round 3