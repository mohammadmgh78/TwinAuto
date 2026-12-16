You were right: I left the description unchanged while the round-3 report still listed problems. I've now revised it, and the builder's "Changes" subsection lists this round's edits.

**Problem 1 (congested tail too rare): changed.** The round-3 report's own check ruled out the service fit. Consultation and triage durations from the event log match the `history.jsonl` service values, and the pooled consultation fit is not biased. The cause is arrivals. Even after the day factor, the counts within each day are still overdispersed: the dispersion ratio is 1.54 over 210 degrees of freedom, and 1.56 without any day factor. So arrivals cluster within the day too. I added a period factor to the arrival rate, a gamma multiplier with mean 1 and shape j ≈ 7.6 estimated from those counts. It is drawn in each call from its conditional distribution given the arrivals already in that period.

**Problem 2 (fit cannot be checked against `data/`): partly changed.** The report suggests fitting durations from `events.csv`. I checked that and rejected it. All 21 service starts without a matching depart fall in the last minutes of a day, because the event log is cut at day end. Pairing events would drop the longest services. So the description keeps the service times from `history.jsonl`, and now says why. The reviewer's copy of `data/` still lacks `history.jsonl`. That needs checking by whoever set up the review.

**Choices and limits**
- The day factor's posterior ignores the period factors of earlier periods. This is an approximation, because the exact joint posterior is not tractable with the interface. It is recorded in `spec/round5.md`.
- The tail gap is not yet tested. I can't run the simulator from the collector, so the effect of the period factor will only show in the next report.
- The demand and period factors are my choices under the decision maker's note. The decision maker should confirm or drop them when available.

Files: the builder's System description was edited and diffed against the saved copy, and only that section changed. Spec copy is in `spec/round5.md`, and `log.md` and `conversation.md` are updated.

DESCRIPTION READY: round 5