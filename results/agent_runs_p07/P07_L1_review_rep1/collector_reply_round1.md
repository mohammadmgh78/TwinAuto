Round 1 is written. I wrote the System description in the builder's `CLAUDE.md` from `documents/user_prompt.md`, and did not open `data/`.

**What the description says**
- **Logic:** three agents and one unlimited queue, no abandonment. Arrivals go to the lowest-numbered free agent, otherwise they queue. Service is non-preemptive. When an agent frees up, it takes a Standard customer if the longest-waiting one has waited at least 5 minutes, otherwise the longest-waiting Premium, otherwise the longest-waiting Standard.
- **Outputs:** `y1` and `y2` are the mean wait of Premium and Standard customers who start service in the window, or NaN if none.
- **Input models:** one Poisson arrival process per type and per half-hour period, fitted by maximum likelihood. One lognormal service distribution for all customers, fitted by maximum likelihood.

**Verification**
- The builder's `CLAUDE.md` changed only inside the `## System description` section. The text before the heading and everything from `## Data` on are byte-identical to the original.

**Choices I made that the documents do not state**
- **Order at the same instant:** completions before arrivals, completions by agent number, and Premium arrivals before Standard. The builder needs this to be implementable, but the decision maker did not specify it. This is the main open point.
- **In-service customers without a total:** the remaining service is drawn from the lognormal conditioned on exceeding the elapsed time. This follows from lognormal service but was not stated.
- **Fitting method:** maximum likelihood for the rates and the lognormal parameters.

I did not ask the decision maker anything, because the session note says they are unavailable. The open ordering question is recorded in `conversation.md` for when they are.

Files written:
- `spec/round1.md`: copy of the description, with changes and open questions.
- `log.md` and `conversation.md`: dated entries for round 1.

I also left a scratch script and the description draft in `tmp/`.

DESCRIPTION READY: round 1