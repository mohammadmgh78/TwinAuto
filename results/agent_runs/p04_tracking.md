# P04 tracking (internal): hidden callbacks + reserved Agent 3 + long-wait calls + daily cutoff; load 0.78; joint test, 7 configs

| Folder | Agent id | Arm | Round | Status |
|---|---|---|---|---|
| P04_incorrect_feedback_rep1 | a67053b4a164e279d | feedback | 1 | building |
| P04_incorrect_feedback_rep2 | a6d0fd5eab8752083 | feedback | 1 | building |
| P04_incorrect_feedback_rep3 | a2be6f80e84df2877 | feedback | 1 | building |
| P04_incorrect_nofeedback_rep1 | adece3f087e765ed9 | nofeedback | 1 | building |
| P04_incorrect_nofeedback_rep2 | a2ea3528c6df417c0 | nofeedback | 1 | building |
| P04_incorrect_nofeedback_rep3 | a094ba714476e7aad | nofeedback | 1 | building |

Per READY FOR REVIEW (round k):
  feedback:   round_snapshot --problem P04 --round k; env_validate --problem P04 --round k --seeds 3 --joint; send round<k>.md
  nofeedback: round_snapshot only; send the neutral review prompt (until FINAL or 8 rounds)
Final: env_evaluate --problem P04 --tag final_eval --seeds 5 --joint
