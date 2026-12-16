Round 8 is ready, but I did not change the description logic this round. The round 7 report asks for data checks, and I have run both. Neither finds anything the description can fix.

**Results of the two checks the report asked for:**
- **Burstiness of arrivals.** Variance/mean of 5-minute counts across the 15 days is 1.023, so arrivals are not clustered. The 30-minute check gives the same answer (1.022).
- **Rule 4's scope.** In 15 days of data, no call arrived while Agents 1 and 2 were busy, Agent 3 was idle inside its 10-minute window, and 1–3 callers were waiting. Such a case does not exist in the data, so the test cannot be run. Your documents say Agent 3 takes a queued caller only at 4 or more waiting, so I kept that rule.

**What I did with the builder's description:** I set its Changes subsection to `None`. That stops a rebuild from re-applying round 7's wording change. I checked by diff that nothing outside that subsection moved.

**What still needs someone other than me:**
- **The remaining congestion gap** (y4 ≥ 2: 11.8% in the model vs 18.8% in the data). Every arrival-side test I can run passes, so the cause is probably the service fit in the builder's `params.json`, or the simulation code. I can't read either.
- **The 10-minute window's source.** The data bound it to (9.45, 10.03] minutes. It is not in your documents, so please confirm the value or supply the source.
- **The driver's clock across periods.** This needs the builder's driver code.
- **Where `params.json` came from.** `fit.py` reads `history.jsonl`, which is not in `data/`. The per-period rates match the maximum-likelihood estimates from `data/events.csv`.
- **The per-period arrival rates.** I changed these in round 6 under your standing note. Restoring one constant rate would reverse it.

Files: `spec/round8.md`, `log.md` and `conversation.md` are updated.

DESCRIPTION READY: round 8