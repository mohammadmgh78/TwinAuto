Round 1 is ready. The decision maker was unavailable, so I followed their standing note: I took the logic from `documents/user_prompt.md` as written, chose the input families from the recorded inputs, and did not wait for answers.

**What I wrote** into the `## System description` section of `builder/CLAUDE.md`. I checked the diff against a saved copy, and only that section changed. The text covers:

- **Logic:** two servers, one queue, capacity 8 (queue plus busy servers, counted before an arrival), non-preemptive service. Server 1 takes the head of the queue whenever it is free. Server 2 starts only when it is free and at least 5 are waiting, and only when it becomes free or a customer joins. It then takes the tail of the queue.
- **Definitions** of `y1` (NaN if nobody departs; uses the stored arrival time, which can be negative for carried-over customers), `y2` and `n_balk`, all over `[t_start, t_stop)`.
- **Input models:**
  - Arrivals: Poisson with one rate per period (16 rates). Within-period gaps are exponential in every period, and in-period arrival times are uniform.
  - Service: lognormal with location 0, the same for all periods and servers. Lognormal fits best of the four candidates tried (KS p = 0.27, against p ≈ 0 for exponential and Weibull and p = 0.002 for gamma). Service means do not differ by period (ANOVA p = 0.72).
  - Remaining service of a customer already in service with no fixed total: a draw from the lognormal conditioned on exceeding the elapsed time.

**Main decisions and the reading I took:**

- **Same-instant order** (documents silent, my choice): departures before arrivals; Server 1 before Server 2; after each event, the Server 1 rule runs first, then the Server 2 rule if a Server 2 departure or a join triggered it. This only matters for exact ties and the `t_start` state. It is the first open question for the decision maker.
- **Service family** is a collector choice from the recorded service times, not something the documents name. A validation report should confirm it.

**Not covered by the data:** every busy server in the history carries a `total`, so the "conditioned remaining service" rule is not exercised by the history. It is written for states the builder is given without a total.

**Files:**
- `spec/round1.md`: copy of the section, with changes and open questions.
- `log.md`: decisions, sources and confidence.
- `conversation.md`: the decisions taken under the note.
- `tmp/`: analysis scripts. They read `data/` only for inputs.

No validation reports exist yet (`from_test/` is empty).

DESCRIPTION READY: round 1