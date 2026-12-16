Round 2 is written. The validation report found three rules in the decision maker's document that the data contradict, so I changed them under the standing note.

**Changes to the System description**

- **Capacity:** 7 → 8 customers in the system. An arrival balks when 8 are present, counted after departures at the same instant.
- **Server 2 threshold:** 5 → 3 waiting customers.
- **Server 2 takes the front of the queue**, the same customer Server 1 would take. It no longer takes the most recent arrival.

Server 1, the check timing, and the input models (Poisson arrivals per period, lognormal service) are unchanged. The report confirms the input fits.

**Evidence I checked**

I looked up the cited events in `events.csv` (day 1, period 4), which the collector rules allow. They match the report:

- At 3.190693, customer 3 joins with customers 1 and 2 already waiting, and Server 2 starts customer 1 from the front.
- At 4.008732, customer 7 is admitted with 7 present. At 4.082836, customer 8 balks with 8 present.
- At 5.3849, Server 2 starts customer 3, the front of the queue.

I did not recount the report's full totals (1,071 Server 2 starts and the 114 balks). I relied on its statistics for those and recorded that in the log.

**Files**

- `builder/CLAUDE.md`: only the System description section changed. I checked that everything before and after it matches the round-1 backup.
- `spec/round2.md`: the description, the changes from round 1, and the open questions.
- `conversation.md` and `log.md`: decisions 5–8 with the evidence. Decisions 5–7 override the decision maker's written rules, so they need their confirmation when available.

DESCRIPTION READY: round 2