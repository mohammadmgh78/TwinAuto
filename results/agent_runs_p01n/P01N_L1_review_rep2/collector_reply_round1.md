Round 1 is written. The System description in the builder's `CLAUDE.md` is replaced, and nothing else in that file changed.

**Decisions**

- **Logic:** Taken from `user_prompt.md`: capacity 8 (waiting plus in service), balking, Server 1 takes work whenever free, and Server 2 starts only when at least 5 are waiting, checked when it frees up and when a customer joins.
- **Arrivals:** Poisson, with one constant rate per half-hour period (16 rates). The data support this. Within each period the arrivals are evenly spread across thirds of the period, and the rescaled gaps are close to exponential (shape 0.997).
- **Service:** Lognormal, the same for both servers and in every period. The documents name no family. I chose it because it fits the 4471 recorded service times (KS p=0.27), while exponential, gamma and Weibull are rejected.
- **Remaining service:** For a customer already in service at `t_start`, the remaining time is drawn from the lognormal conditioned on exceeding its elapsed service.
- **Same-instant ordering (my choice, not in the documents):** departures are processed before arrivals, and the Server 1 rule is applied before the Server 2 rule. These ties have probability zero in continuous time, so they should matter only at `t_start`.

**Decision-maker note:** The decision maker is unavailable, so I asked no questions. I recorded the decisions as taken under their standing note in `conversation.md`. The two open questions are the tie ordering and the service family. No validation report exists yet, so there is no change to make from one.

**Files**

- `collector/spec/round1.md`: the description, the changes from the documents, and the open questions.
- `collector/log.md`: each decision with its source and my confidence.
- `collector/conversation.md`: the decisions taken under the note.
- `collector/tmp/`: the analysis scripts.

I checked the builder file by script: everything outside the System description section is unchanged, and the line endings are preserved.

DESCRIPTION READY: round 1