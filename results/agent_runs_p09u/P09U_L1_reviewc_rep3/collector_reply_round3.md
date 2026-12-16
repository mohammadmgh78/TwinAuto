Round 3 is ready. Three of the four report items are handled. The fourth, the thin queue tails, is still open because it needs your decision.

**What changed in the builder's description** (only the System description section changed; I checked with a diff):

1. **Wait is measured from the caller's arrival time, stated more exactly.** The builder still resets the wait in its code, so the round 3 text says the wait is measured from arrival and never from the builder's queue-join field (`q`). The queue is ordered by arrival time.
2. **Agent 3 takes queued callers only when 4 or more are waiting.** That is what your prompt says. The round 2 change, which also applied the 10-minute window to queued callers, is reversed. The data give no test of that case.
3. **New rule 4: a call that arrives to an empty queue goes to Agent 3 if Agent 3 is free and on the phones.** This is checked only at the arrival. In the data, 110 of 110 such calls with Agent 3 idle under 10 minutes went to Agent 3 at once.
4. **The 10-minute window is kept.** The data place the cutoff between 9.45 and 10.03 minutes, and 10 is inside that. It is not in your documents, so please confirm it.

**Still open: the thin queue tails (report Problem 3).** The report's explanation is bursty arrivals, and the data do not support it. Time-changed gaps are exponential (KS p = 0.85), and the 5-minute dispersion is 1.02. The 7-call burst the report cites is one window among about 10,000 of that size. What the data do show is that the call rate changes through the day: the mean number of calls per half-hour period runs from 10 to 24, and one constant rate fits that poorly (chi-square 326 on 15 df). I have not changed this, because your prompt states one rate for the whole day and the report does not clearly contradict that rule. **Your decision:**
- (a) keep one constant rate, as the prompt says; the tails will probably stay thin, or
- (b) one Poisson rate per half-hour period, with 16 rates fitted by maximum likelihood. The data support this form. It would change only `Input models` item 1.

If you choose (b), I will make the change next round.

Other open items, all in `conversation.md`: the 11 late cases where Agent 3 took a call after more than 10 minutes idle have no pattern I can find, and the same-instant event order is still open.

Files: `spec/round3.md` holds the description, changes and open questions. `log.md` and `conversation.md` are updated. This round I added two scripts in `tmp/`: `arrivals_check.py` and `grace_check.py`. I did not open any builder code or checker files.

DESCRIPTION READY: round 3