Round 1 is written. The System description is in the builder's `CLAUDE.md`, and the spec copy is in `spec/round1.md`.

**The main issue is that the data contradict the documented service family.** The documents say service times are exponential. The recorded service times do not fit that: their coefficient of variation is 0.50 (exponential is 1), and no service is shorter than 0.42 minutes. A lognormal fits well (KS p ≈ 0.97). Because the documents name the family and no validation report contradicts it yet, I kept exponential. Your standing note only lets me follow evidence from a validation report, so this is left for you to decide. If the family changes, the rule for the remaining service of a customer already in service also changes, because it relies on memorylessness.

**What the description says**
- **Logic:** three agents and one queue. An arriving customer takes the lowest-numbered free agent, otherwise joins the queue. When an agent becomes free, it takes the Standard customer who has waited longest if that customer has waited at least 5 minutes; otherwise the most recently called Premium customer; otherwise the longest-waiting Standard customer. Definitions of y1 and y2 are included.
- **Arrivals:** independent Poisson processes per type, with one constant rate per type and half-hour period. Arrival times are uniform within each period and the per-period count variance is about equal to the mean, which supports this.
- **Service:** exponential with a single rate for both types, all agents and the whole day. Period means are flat within noise.

**Choices I made where the documents are silent** (all recorded in `log.md`)
- Simultaneous events: service completions are processed before arrivals, with Premium before Standard on a tie.
- "At least 5 minutes" is read as waited ≥ 5.

**Files**
- `collector/spec/round1.md`: the description, the changes from the documents, and the open questions.
- `collector/log.md` and `collector/conversation.md`: updated with sources and evidence. The conversation entry records the service-family question as open.
- `collector/tmp/`: the analysis scripts for the arrival and service checks.
- The builder's `CLAUDE.md`: only the System description section changed (one placeholder line removed, 51 lines added). The rest of the file is byte-identical.

DESCRIPTION READY: round 1