Round 2 is written. The report showed one logic problem, the choice between Premium and Standard, and I changed the description to match the evidence.

**What the report showed.** Part 1 has 356 mismatches in C2 (type choice) out of 1050 decisions. All other logic checks are clean, and no simulator errors are reported. The 5-minute rule in your documents is contradicted by the data: the real system never took a Standard customer whose longest wait was under 2 minutes.

**What I changed in rule 1.** The description now uses a wait threshold W:
- W = 2 minutes if a Standard customer hung up less than 10 minutes before the decision, counted over the current day.
- W = 5 minutes otherwise.

The agent takes the longest-waiting Standard if that customer's wait is at least W. Rules 2 and 3 are unchanged. Under your standing note, I followed the evidence and recorded this in `conversation.md`.

**Evidence (scripts in `tmp/`).**
- The reconstructed decisions match the report's count of 1050.
- The 2-minute cut-off is sharp. The smallest Standard-taken wait was 2.004 minutes, and no Standard was taken below 2.0.
- Among the 460 decisions where a Standard had waited 2+ minutes, a Standard hang-up in the previous 10 minutes is followed by a Standard take in all 361 cases. The other 99 cases are Premium takes, except one covered by the 5-minute route. The cut-off is between 9.996 and 10.018 minutes.
- Premium-only and any-type hang-ups fit worse (292 and 8 mismatches, against 0 for Standard-only).
- The combined rule gives 0 mismatches on all 1050 decisions, against 356 for the 5-minute rule alone.

**Not in your documents.** The hang-up look-back is not something your documents describe, and I found it in the data. It needs your confirmation. The data also cannot tell whether the 10-minute window is "less than" or "at most", so I kept "less than".

**Left unchanged.**
- Part 2 (input models) is not used for changes yet. The report says that while logic mismatches remain, Part 2 mixes logic and input-model errors. I will re-read it after the logic is clean.
- The order of processing at one instant and the tie-break rules are still my choices, as in round 1.

**Files.**
- Builder: `builder/CLAUDE.md`, the System description section only. Headings are unchanged.
- Collector: `spec/round2.md`, `log.md` (findings 11–17), `conversation.md` (round 2 entry).

DESCRIPTION READY: round 2