Round 1 is written and the builder's System description is in place. The decision maker was unavailable, so I followed their standing note: I chose what the data support where the documents are silent, and I did not wait for answers.

**What the description says**

- **Logic (from `user_prompt.md`):** 7-customer capacity with balking, Server 1 takes the longest-waiting customer, Server 2 starts only when at least 5 are waiting and takes the most recent arrival, and Server 2 is checked only when it frees up or a customer joins the queue. It also defines the window, the `y1`/`y2`/`n_balk` outputs and the recorded events and end state.
- **Arrivals:** Poisson process with one rate per half-hour period. Rates are fitted from arrival counts (balks included) divided by days × 30. The per-period interarrival checks are consistent with exponential gaps (KS not rejected in any period).
- **Service:** lognormal, pooled across both servers and all periods. Lognormal beats exponential, gamma and Weibull (KS p=0.27). A likelihood-ratio test finds no period variation (p=0.93).
- **Customers already in service with unknown total:** the remaining service is drawn from the lognormal conditional on exceeding the elapsed time.

**Decisions the documents left open (all logged)**

- Departures are processed before arrivals at the same instant. This only matters for exact ties, such as zero remaining service at `t_start`.
- When a customer joins the queue, the Server 1 check runs before the Server 2 check.

**Files**

- The builder's `CLAUDE.md`: only the System description placeholder line was replaced. I diffed it against a backup in `tmp/`, and all headings and other sections are unchanged. I did briefly add a stray `## ` heading inside the section, caught it and removed it before finishing, so the final diff touches only that section.
- `spec/round1.md`: copy of the description, with the changes from the documents and the open questions.
- `conversation.md` and `log.md`: decisions recorded with sources and confidence. The conversation entries are marked as taken under the decision maker's note.
- `tmp/`: analysis scripts and the backup copy.

The open questions for the decision maker, for when they are available, are the tie-ordering rule, whether service varies by period (the data say no), and whether arrival rates are constant within a half-hour. These are listed in `spec/round1.md`.

DESCRIPTION READY: round 1