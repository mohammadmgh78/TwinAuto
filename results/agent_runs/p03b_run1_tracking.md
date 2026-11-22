# P03b run1 tracking (internal)

Folders: C:\TwinAutoRuns\P03b_<correct|incorrect>_<arm>_run1. Max 8 rounds. --problem P03b.

| Folder | Agent id | Status |
|---|---|---|
| correct_feedback | af3c724739990daf0 | running |
| correct_nofeedback | a9cc4be77077e9989 | running |
| incorrect_feedback | ad4a69bc782d75712 | running |
| incorrect_nofeedback | a2e0f2d8d20c1e38a | running |

Per READY FOR REVIEW (round k):
1. python -I engine/round_snapshot.py --problem P03b --folder <F> --round k
2. python -I engine/env_validate.py --problem P03b --folder <F> --round k --seeds 3   (private for no-feedback)
3. feedback: send results/agent_runs/<name>/round<k>.md; no-feedback: neutral review prompt.
Final: python -I engine/env_evaluate.py --problem P03b --folder <F> --seeds 5
Baseline: C:\TwinAutoRuns\P03b_reference (true rule wrapper), same final evaluation.
