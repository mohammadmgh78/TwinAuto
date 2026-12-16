Round 2 is written and the builder's System description is updated. The decision maker was unavailable, so I followed the validation report under their standing note.

**What changed in the logic**
- **Server 2 threshold:** it now starts when at least **3** customers are waiting, counting a customer who has just joined. It was 5. In round 1, with 3 or 4 waiting, the real Server 2 started a customer every time (739 and 153 decisions) and the model never did. With 0–2 waiting it never started, and with 5 or more the two agreed.
- **Server 2 queue choice:** it takes the **head** of the queue (the longest-waiting customer), not the tail (most recent joiner). The round-1 report had 179 queue mismatches, all on Server 2 starts. I looked up the cited events in `events.csv` to confirm: on day 1, periods 3, 4 and 11, the real Server 2 started the longest-waiting customer each time.

The user prompt said both of these differently. Under the note, I followed the evidence and recorded the decision in `conversation.md`.

**What did not change**
- Admission, Server 1, timing, bookkeeping and the same-instant order: the report shows no mismatches for the first four, and the order was not tested.
- Input families (Poisson arrivals per period, lognormal service). The report's Part 2 fails for every configuration, but Logic accounts for 0.88–0.92 of the importance, and the report says Part 2 mostly reflects logic errors until those are fixed. I will reassess the inputs after a clean logic replay.

**Files**
- `spec/round2.md`: the description, changes, and open questions.
- `log.md` and `conversation.md`: round-2 decisions with sources and confidence.
- Builder `CLAUDE.md`: only the `## System description` section changed. The rest of the file matches my round-1 copy.

DESCRIPTION READY: round 2