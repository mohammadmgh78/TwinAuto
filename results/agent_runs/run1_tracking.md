# run1 tracking (internal)

Folders: C:\TwinAutoRuns\P01_<level>_<arm>_run1. Max 5 rounds each.

| Folder | Agent id | Rounds done | Status |
|---|---|---|---|
| clear_feedback | a2e9e6e8d3499b708 | 2 | FINAL, evaluated |
| clear_nofeedback | a3a53c5abd56b5d1d | 2 | FINAL, evaluated |
| vague_feedback | af7bbb445fd5a4d2d | 2 | FINAL, evaluated |
| vague_nofeedback | a79372ea0d6101006 | 2 | FINAL, evaluated |
| wrong_feedback | ad0b0c7482ba8fe3a | 2 | FINAL, evaluated |
| wrong_nofeedback | a5c4b23cc0338f7e8 | 2 | FINAL, evaluated |

Protocol per READY FOR REVIEW:
- feedback arm: run `python -I engine/env_validate.py --folder <folder> --round k`, send the markdown back.
- no-feedback arm: send "Please review your model and improve it if needed." (same round count).
- FINAL or round 5 reached: stop; run `python -I engine/env_evaluate.py --folder <folder>`.
Also record each round's held-out-free metrics: run env_validate on repair split for no-feedback arm too (not sent), to plot trajectories for both arms.
