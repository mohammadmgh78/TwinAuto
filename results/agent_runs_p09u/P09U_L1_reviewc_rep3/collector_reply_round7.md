Round 7 is ready. The description changed in one place, a wording change with no effect on the model's logic, and the report's main problem is still open.

**What the round 6 report raises, and what I checked:**
- **Congestion gap (y4 >= 2: 11.8% model vs 18.8% data).** The report's candidates are burstiness and rule 4's scope. Burstiness is refuted again: variance/mean is 1.02 at both the 5-minute and 30-minute level. Rule 4's scope has no case in the 15 days of data. I also tested whether the arrival rate is constant within each half-hour period, which the report did not ask for. It is (chi-square 62.7 on 80 df, p = 0.92). So every arrival test I can run passes. The remaining gap is not in the arrival model.
- **10-minute window source.** The window is still not in your documents. The data bound it to (9.45, 10.03] minutes. I cannot give it a documentary source, and the builder's text must not carry evidence.
- **Driver clock across periods.** The description states the clock. The driver is the builder's code, which I cannot read.
- **Provenance.** The per-period rates equal the real counts over 450, which is the maximum-likelihood estimate from `data/events.csv`.

**What I changed:** the service estimator is now stated exactly as maximum likelihood, with sigma dividing by n. The report listed the sigma estimator as unchecked, and this removes the ambiguity. The fitted values are unchanged. I checked by diff that nothing outside the section moved.

**Still open, and where it needs a decision or the builder:**
- The remaining tail gap has no candidate in the arrival model. The likely places are the service distribution as the builder fitted it in `params.json`, which I cannot see, or the simulation code. Either the decision maker or the builder should check those.
- Please confirm the 10-minute value.
- Please confirm the per-period arrival rates, which I changed in round 6 under your standing note. Restoring one constant rate would reverse that.

Files: `spec/round7.md`, `log.md` and `conversation.md` are updated.

DESCRIPTION READY: round 7