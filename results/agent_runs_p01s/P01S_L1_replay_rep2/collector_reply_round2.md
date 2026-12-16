Round 2 is ready. The validation report showed that the Server 2 threshold in the documents is wrong. I changed it from 5 to 3 waiting customers, following the decision maker's note.

**What the report showed**
- All 892 logic mismatches are in the Server 2 rule. They occur when 3 or 4 customers are waiting, where the real system started Server 2 and the model did not.
- The real system never started Server 2 with 0 to 2 waiting, and it had no mismatches at 5 or 6 waiting.
- The cited events in `events.csv` (day 1, period 3) agree with a threshold of 3 that counts the customer who has just joined.
- Admission, the Server 1 rule, queue order, timing and bookkeeping all had zero mismatches.

**What changed**
- In the builder's System description, the Server 2 threshold is now 3 in the rule, the check (b) note and the start condition. I read the builder file back and confirmed that only that section changed and that it matches my copy exactly.
- The input models (Poisson arrivals with one rate per period, lognormal service) are unchanged. The round-1 Part 2 results are dominated by the logic error (logic importance 0.93 for y1 and 0.88 for y2), so they say nothing reliable yet about the input models. I will re-read them after the logic is corrected.

**Records**
- The round-2 copy is in `spec/round2.md`, with changes and open questions.
- `log.md` and `conversation.md` record the decision, its evidence and its confidence.

**Open for the decision maker**
- Whether a departure at the same instant as an arrival is processed first (assumed yes).
- Whether service requirements differ by period or server (assumed no).
- Whether the arrival rate is constant within each period (assumed yes).

DESCRIPTION READY: round 2