Round 2 is ready. The builder's System description now has two behaviour changes, both on the round 1 report's evidence and the data. The constant arrival rate is still in place, and it needs your decision.

**What changed in the builder's description** (only the `## System description` section changed; I checked this with a diff against a snapshot):

1. **Agent 3 stays on the phones for 10 minutes after a call ends with nobody waiting.** Your prompt says it goes to the back office at once. The data contradict that. Of 334 calls that arrived to an empty queue while Agents 1 and 2 were busy and Agent 3 had already worked a call that day, Agent 3 took every one idle under 10 minutes (110 of 110). Beyond 10 minutes, 213 waited and 11 went to Agent 3. Those 11 have no pattern I could find, so the description leaves them out. I set the 10-minute value from the data. I took this decision under your note and logged it in `conversation.md`.
2. **Dispatch rule 3 is wider.** Agent 3 takes the head of the queue when it is free and either 4 or more are waiting, or it is on the phones and at least one caller is waiting. The data support this: the only queued starts on Agent 3 are the four-caller trigger (42 cases) and those direct arrivals.
3. **The builder's wait reset (report Problem 1) is a code bug.** The description already said a caller's wait runs from arrival. I made that explicit, and the rule is unchanged.

**Report Problem 3 (thin `y4` tails) is not fixed this round.** I checked the candidates:
- **Service:** the lognormal maximum-likelihood fit on all 3,927 durations gives mu 1.0565 and sigma 0.527 (KS p = 0.08). That matches the builder's fitted mu of about 1.058, so service is not the cause. The report's 1.11 came from 42 durations.
- **Clustering within periods:** counts are Poisson across days within each period. No clustering.
- **Time of day:** the call rate is not constant. Mean calls per half-hour period go from 10 (period 0) to 24 (period 11), with peaks in periods 3–5 and 10–12. This is probably the main cause of the thin tails. The report says arrivals "look uniform through the day", which the data do not support.

I have not changed the constant-rate rule. Your prompt states it, and the report does not clearly contradict it. **Decision needed from you:** keep one constant rate, or use a rate per half-hour period? A per-period rate changes the builder's arrival model from one λ to 16. Please also confirm the 10-minute value.

Two things I did not resolve, both in `conversation.md`:
- The 11 late arrivals to Agent 3 are unexplained. If you know of a rota or shift rule, that would explain them.
- The same-instant event order is still open from round 1.

Files: `spec/round2.md` has the description, the changes and the open questions. `log.md` and `conversation.md` are updated. I reused three scripts in `tmp/`, rewriting them in place, which is why the round had more than three scripts. I did not open any builder code or any checker files.

DESCRIPTION READY: round 2