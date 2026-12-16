For round 2 I changed one rule: Server 2 now starts a customer when **at least 3** customers are waiting, not 5 as `user_prompt.md` says.

**Why:** the round-1 validation found mismatches only in Server 2's start rule (892 cases). Admission, queue order, Server 1's rule, service end times and state tracking had none. The split in the real system is exact:
- With 0, 1 or 2 waiting, Server 2 never started a customer (0 of 5354 times).
- With 3 or more waiting, it always did (1071 of 1071 times: 739 at 3, 153 at 4, 98 at 5, 81 at 6).

I looked up the report's examples in the event log, and they show the count includes a customer who has just joined. On day 1, period 3, at minute 3.42, two customers were waiting and Server 1 was busy. A third customer joined, and Server 2 at once started the customer at the front. The other two examples show the same threshold applied when Server 2 becomes free.

This contradicts your written description. Your note says to follow clear evidence in that case, so I did, and recorded the decision and the evidence in `conversation.md`. I've kept one question for you: was the rule changed to 3, or does it depend on something such as the time of day?

**Not changed:**
- **All other logic:** it had no mismatches.
- **Input models:** the statistical tests rejected every configuration, but the report attributes about 90% of the error to the logic. The direction fits a Server 2 that joins in too late: the model underpredicted Server 2's busy time and overpredicted time in the system. The arrival and service models can only be judged once the logic is clean, which should be in round 2.

In the builder's instructions only the two threshold lines changed; I compared the file against a copy saved before the edit. The round-2 copy is in `spec/round2.md`, and the sources are in `log.md`.

DESCRIPTION READY: round 2