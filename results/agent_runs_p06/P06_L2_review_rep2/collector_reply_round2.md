Round 2 is written. The validation report found two problems, and both are wrong against what the decision maker wrote. The note says to follow the evidence, so I changed the description on both points and recorded the decisions as taken under the note.

**What changed**
- **Rule 1 (Standard priority):** the longest-waiting Standard customer is taken when `w + 0.5 × n_S ≥ 5`, where `w` is its wait and `n_S` the number of waiting Standard customers including it. Under the old `w ≥ 5` rule, 257 of 2,236 departures with a queue picked the wrong customer. The report's replay with the new rule matches all 13,706 event rows and all 240 period outputs. I checked the report's cited event (day 1, period 4, t = 6.885) against `events.csv`, and it agrees. The reason for the 0.5 term is not known; the form is the one that fits the log exactly.
- **Service times:** now lognormal, not exponential. The recorded service times have CV 0.50 against 1.0 for an exponential, and the exponential is rejected (KS p ≈ 0). My own fit agrees with the report: log-mean 0.989, log-sd 0.47, KS p = 0.97. The fit is by maximum likelihood on the log-requirements.
- **Customers already in service at a period start:** the remaining service is drawn from the lognormal conditioned on exceeding the elapsed time. The report found their mean remaining time is 1.83 min, against 3.00 min implied by the exponential and about 1.87 min implied by the lognormal.
- **Unchanged:** the rest of the logic, Poisson arrivals with one rate per type per period, the day structure, the output definitions, and the order of processing at equal instants. The report confirmed these.

**Files**
- `builder/CLAUDE.md`: only the `## System description` section changed, and the file's CRLF line endings are preserved.
- `collector/spec/round2.md`: the description, changes and open questions.
- `collector/log.md` and `collector/conversation.md`: the decisions, their sources and how sure I am.

**Open for the decision maker**
1. Confirm rule 1 as `w + 0.5 × n_S ≥ 5`, or give the real rule.
2. Confirm lognormal service times.
3. The effect of the service shape on free-run outputs is not yet measured. The next report should show it.
4. The end-of-day handling and the NaN case for periods with no starts are still assumptions carried over from round 1.

DESCRIPTION READY: round 2