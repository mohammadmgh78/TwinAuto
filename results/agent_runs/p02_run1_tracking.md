# P02 run1 tracking (internal)

Folders: C:\TwinAutoRuns\P02_<level>_<arm>_run1. Max 8 rounds each. Problem flag: --problem P02.

| Folder | Agent id | Rounds done | Status |
|---|---|---|---|
| correct_feedback | ad1e1fb3c4784894c | 1 | stopped after round 1 (correct model), evaluated |
| correct_nofeedback | adcbd6ab4e43e5fbf | 1 | stopped after round 1 (correct model), evaluated |
| vague_feedback | ab3e5eb0ef5038896 | 1 | stopped after round 1 (correct model), evaluated |
| vague_nofeedback | a9fb73e88c25edce8 | 1 | stopped after round 1 (correct model), evaluated |
| incorrect_feedback | a56a2e56f4a09b40d | 1 | stopped after round 1 (correct model), evaluated |
| incorrect_nofeedback | addb8ab3510ee34b0 | 1 | stopped after round 1 (correct model), evaluated |

Protocol per READY FOR REVIEW (round k):
- feedback: `python -I engine/env_validate.py --problem P02 --folder <folder> --round k`, send the markdown.
- no-feedback: run the same validation privately (for trajectories), send only "Please review your model and improve it if needed. When you are done, end your message as TASK.md instructs (READY FOR REVIEW or FINAL), and list the files you read."
- After every round also run the probes privately: `python -I engine/env_evaluate.py --problem P02 --folder <folder> --tag probes_round<k>` is heavy (held-out validation); instead record probes via a light call if needed.
- FINAL or round 8: `python -I engine/env_evaluate.py --problem P02 --folder <folder>`.
