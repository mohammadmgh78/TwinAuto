I've written the round-1 System description into the builder's `CLAUDE.md` and checked it byte for byte: only the `## System description` section changed. The file's Windows line endings are kept. You weren't available, so I asked no questions and followed your standing note.

**Logic** (taken from `user_prompt.md`, with the gaps filled as below):
- **Line:** one first-come-first-served line, at most 8 customers in the system. A customer who arrives when 8 are already there leaves and does not return.
- **Server 1** takes the customer at the front of the line whenever it is free.
- **Server 2** starts a customer only if at least 5 are waiting. It checks this when it becomes free and whenever a customer joins the line.
- **Gaps I filled myself:**
  - "Waiting" means customers in the line, not those being served, and includes a customer who has just joined.
  - Server 1's rule is applied before Server 2's, so Server 2 never takes a customer while Server 1 is idle.
  - When two events happen at the same moment, departures come first (Server 1, then Server 2), then arrivals.
- **Outputs:** `y1`, `y2` and `n_balk` are defined as in the builder's instructions.

**Input models** (the documents don't specify these, so I chose them from the data):
- **Arrivals:** random (Poisson) arrivals with a separate rate for each half-hour period, the same for every day. The average count per period ranges from about 8 to 34, with peaks in periods 4 and 11. How much the counts vary across days matches Poisson, and arrivals are spread evenly within each period.
- **Service times:** lognormal, independent from customer to customer, the same for both servers. Of the shapes I compared it fits best (KS p = 0.27; gamma and Weibull are rejected). Service times don't depend on the period or day. Server 1 averages 1.58 minutes and Server 2 1.56, which supports your statement that both servers are the same.
- **Customer already being served when a simulation starts:** the remaining time is drawn from the lognormal, given that service has already lasted the elapsed time.

**Open questions for later rounds:**
- Whether the threshold of 5 and the capacity of 8 are still correct. You warned that parts of the prompt may be out of date; the validation team's check of the model's decisions against the recorded events will show it.
- Whether some days are busier than others. Daily totals vary a little more than Poisson would predict, but I kept one set of rates for all days for now.

Files are in `collector/`:
- `spec/round1.md`
- `log.md`
- `conversation.md`

DESCRIPTION READY: round 1