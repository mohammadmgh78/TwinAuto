Round 1 is written: the System description is in the builder's `CLAUDE.md`, and the copy with changes and open questions is in `spec/round1.md`. There was no validation report, and the decision maker was away, so I followed their standing note and did not ask.

**Logic (from `documents/user_prompt.md`)**
- An arriving customer takes the lowest-numbered idle agent, or joins the queue.
- When an agent finishes and the queue is not empty, the agent takes:
  1. the longest-waiting Standard customer, if he has waited at least 5 minutes;
  2. otherwise the most recently arrived Premium customer;
  3. otherwise the longest-waiting Standard customer.
- The rule is checked only at arrivals and departures, not continuously as customers wait.
- Output `y1` / `y2` is the mean wait from arrival to service start, for customers starting service in the window; NaN if there are none.

**Choices I made where the documents are silent**
- Ties at the same instant: departures before arrivals, lower-numbered agent first. The documents don't say; the impact should be small.
- Ties at the same instant are rare, so this should have little effect; validation will show it if it matters.

**Input models**
- **Premium and Standard arrivals:** Poisson with one constant rate per half-hour period, fitted separately for each type. The data support this: per-period count dispersion is close to 1 (median 1.01 for Premium, 1.02 for Standard), and arrival times within periods look uniform. The smallest uniformity p-value is 0.012, which is not significant after Holm adjustment.
- **Service times:** exponential with one common rate across all periods, types and agents. Mean service is about 3.0 minutes in every period (Kruskal–Wallis p = 0.77), so one rate fits the periods.

**Open question for the decision maker: service-time family.** The documents say exponential, but the data disagree. The coefficient of variation is 0.50 (exponential is 1.00), and the KS test rejects exponential (p < 0.0001). Gamma (fitted shape ≈ 4.7) and Erlang-4 are also rejected. I kept exponential because the documents name it and no report contradicts it yet. The decision is open; the validation round will test it.

**Files**
- `collector/spec/round1.md`: the description, changes and open question.
- `collector/log.md` and `collector/conversation.md`: decisions with sources and confidence, and the note-based decisions.
- `collector/tmp/`: the analysis scripts.

One process problem: my first write to the builder's `CLAUDE.md` converted its CRLF line endings to LF, which changed every line. I restored the original from my copy, then replaced only the placeholder line while keeping CRLF. A diff against the original shows only that placeholder line removed and the new section added.

DESCRIPTION READY: round 1