The round 1 System description is written into the builder's instruction file. The decision maker was not available, so I followed `documents/decision_maker_note.md` and finished the round without waiting for answers.

**Main decisions**

- **Logic (from `user_prompt.md`):** 8 customers maximum in the system, counting those in service. Arrivals that find 8 balk. The queue is first come, first served. Server 1 takes the head customer whenever it is free. Server 2 starts only when at least 5 customers are waiting. It is checked when Server 2 becomes free and when a customer joins the queue, and at no other time. The description also defines `y1`, `y2` and `n_balk`, and how the state at `t_start` is handled.
- **Arrivals:** a Poisson process with one rate per half-hour period, the same on every day. The data support this: interarrival CV is about 1 in every period, and day-to-day count dispersion is 1.02.
- **Service:** one exponential rate shared by both servers and all periods. The mean service time does not differ by period (Kruskal-Wallis p = 0.54).
- **Simultaneous events:** departures before arrivals, and Server 1 before Server 2. The documents are silent on this, so it is my choice. Ties have probability zero except at `t_start`.

**Open question: the service family.** The documents say exponential, and I kept it. The recorded service times do not fit it: the CV is 0.58 (exponential is 1.0), and a KS test rejects it (p ≈ 0). A gamma with shape ≈ 3.5 fits better but is still rejected (p ≈ 0.002). Changing the family is a decision for the decision maker, so I recorded it in `conversation.md` and `spec/round1.md` for them to decide. The validation team's Part 2 will test it.

**Files**

- `builder/CLAUDE.md`: only the `## System description` placeholder was replaced. I checked this against a byte-exact backup: the headings are intact, CRLF line endings are kept, and no other line changed.
- `spec/round1.md`: the description, changes from the previous round (none; the additions are listed), and open questions.
- `log.md`: 11 decisions, each with its source and a confidence level.
- `conversation.md`: the decisions taken under the decision maker's note, and the items to raise with them when they are available.
- `tmp/`: the analysis scripts used for the data checks.

The description has not been tested, since no validation report exists yet.

DESCRIPTION READY: round 1