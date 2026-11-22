# P03 run1 tracking (internal)

Folders: C:\TwinAutoRuns\P03_<level>_<arm>_run1. Max 8 rounds. Problem flag: --problem P03.

| Folder | Agent id | Rounds done | Status |
|---|---|---|---|
| correct_feedback | a8375f56210af86f4 | done | evaluated |
| correct_nofeedback | a2bdd1332b089381e | done | evaluated |
| vague_feedback | aa593775181e90b9b | done | evaluated |
| vague_nofeedback | a02fcb38eb27af86a | done | evaluated |
| incorrect_feedback | a69351e7b04738086 | done | evaluated |
| incorrect_nofeedback | af259a253066849d2 | done | evaluated |

Protocol per READY FOR REVIEW (round k), for every agent:
1. `python -I engine/round_snapshot.py --problem P03 --folder <F> --round k` (code snapshot + probes)
2. `python -I engine/env_validate.py --problem P03 --folder <F> --round k` (private for no-feedback arm)
3. feedback arm: send results/agent_runs/<name>/round<k>.md; no-feedback arm: send the neutral review prompt.
FINAL or round 8: `python -I engine/env_evaluate.py --problem P03 --folder <F>`.
Note from the pre-check: the exponential-service error is weakly detected and misattributed to Logic.
