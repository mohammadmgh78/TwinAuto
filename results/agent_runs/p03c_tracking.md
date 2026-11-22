# P03c tracking (internal) — busier P03b (load 1.25), JOINT bivariate test (engine/joint.py)

| Folder | Agent id | Prompt |
|---|---|---|
| P03c_incorrect_feedback_adapt1 | ad28bf841fab9e95b | wrong "3 min"; v1 as stated, then repair until no rejection |
| P03c_incorrect_nofeedback_strict1 | ab03ac918376c9aa4 | wrong "3 min"; implement as stated |
| P03c_reference | - | true rule, fitted inputs |

Per round: round_snapshot --problem P03c; env_validate --problem P03c --round k --seeds 3 --joint; send round<k>.md.
Final: env_evaluate --problem P03c --tag final_eval --seeds 5 --joint
