Round 6 is ready. I went back through the round 5 report and changed the description only where the report's request is supported. Its main problem, the remaining congestion gap, is still unexplained.

**What the round 5 report shows:**
- The per-period arrival rates from round 6 worked: the y4 tail went from 4.8% to 11.8% (data 18.8%), and y1 from 14.7% to 21.5% (data 26.7%). The report confirms the rates match the real period counts.
- The report's burstiness test gives variance/mean 1.023 on 5-minute blocks, and 1.022 on 30-minute periods. Arrivals are not bursty, so that candidate is refuted.
- Rule 4's scope has no test case in the 15 days, so the documents' rule stands.

**What I changed in the builder's description:**
- The 10-minute period is stated as a fixed model value, not a fitted parameter. The value and the rules that use it are unchanged. That is the only logic-related wording change. The source for 10 minutes is not in your documents, so it stays in my spec, not in the builder's text.
- Only the description's wording changed, and I checked by diff that nothing outside the section moved.

**What I did not change, and why:**
- **The remaining tail gap.** No candidate I can test points to a rule change. Arrival counts match. The untested candidate is the service sigma in the builder's `params.json`, which I cannot see. Late Agent 3 takes would add capacity, not remove it.
- **Driver clock across periods.** The description already states it. The driver is the builder's code, which I cannot read.
- **Provenance.** The rates equal the counts divided by 450, which is the maximum-likelihood estimate from `data/events.csv`. I have recorded that in the spec.

**Please decide:**
1. Confirm the per-period arrival rates (I made that change under the standing note; restoring one constant rate reverses it).
2. Confirm the 10-minute window value (the data put the cutoff between 9.45 and 10.03 minutes).
3. Advise on the remaining tail gap, or supply a source for it.

Files: `spec/round6.md` has the description, changes and open questions. The earlier round 6 copy is kept as `spec/round6_earlier_version.md`. `log.md` and `conversation.md` are updated.

DESCRIPTION READY: round 6