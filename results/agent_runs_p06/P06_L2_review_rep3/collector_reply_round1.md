Round 1 is written. The main issue is that the data contradict the exponential service time the documents state, and I kept the exponential.

**What I wrote**
- The System description in `C:\TwinAutoRuns\P06_L2_review_rep3\builder\CLAUDE.md` is replaced. A check confirmed that everything outside that section is unchanged, byte for byte.
- `spec/round1.md` has the description, the changes from the documents, and the open questions.
- `log.md` and `conversation.md` record each decision with its source and confidence.

**Logic (from the documents, verbatim)**
- Three agents, one queue, and two independent Poisson-type arrival streams.
- An arriving customer takes the lowest-numbered idle agent, or joins the queue.
- When an agent frees, it takes the longest-waiting Standard customer if that customer has waited at least 5 minutes. Otherwise it takes the longest-waiting Premium customer, or the longest-waiting Standard customer if no Premium is waiting.
- Outputs y1 and y2 are the mean wait of the customers who start service in the window.

**Input models**
- **Arrivals:** Poisson, with one rate per 30-minute period and per type, the same on every day. Fitted by maximum likelihood as counts divided by (30 × days). The documents only say "at random", so this family is my choice, backed by the data: the per-period dispersion averages about 1.0, and arrival times look uniform within each period.
- **Service:** exponential with one rate for both types and all agents, constant over the day. The rate is fitted from the `service` lists only, so the in-service totals in the states are not counted twice.
- **Remaining service of a customer in service:** a fresh draw from the same exponential, since it has no memory.

**Decisions I made where the documents are silent**
- At the same instant, departures are processed before arrivals. Premium arrivals go before Standard ones.

**Problem: the service times are not exponential**
- The 4574 recorded service requirements have a coefficient of variation of 0.50. An exponential has 1.00.
- No requirement is below 0.42 minutes. An exponential with this mean would put about 15% below 0.5 minutes.
- A gamma fit has shape about 4.7.
- The mean is steady across periods (Kruskal-Wallis p = 0.77), so only the shape is off.
- The decision maker is unavailable, and the note says to follow a validation report if it contradicts the documents. No report exists yet, so I kept the exponential as the documents state.
- The choice is open: keep the exponential, or switch to a gamma or Erlang family fitted to the data. I put this first in the open questions. If round 1's report contradicts the exponential, the change follows from that report.

I read the builder's `CLAUDE.md`, which the rules allow, and nothing else in the builder's folder. The analysis scripts are in `tmp/`.

DESCRIPTION READY: round 1