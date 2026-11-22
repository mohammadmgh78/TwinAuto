# P03b strict1 tracking (internal)

Incorrect prompt ("always 3 minutes") + rule: implement the description exactly, do not infer/test the rule or cutoff from data.
Folders: C:\TwinAutoRuns\P03b_incorrect_<arm>_strict1. --problem P03b. Same per-round procedure as run1.

| Folder | Agent id | Status |
|---|---|---|
| incorrect_feedback_strict1 | a5dbcb9e6d4fbf0fb | running |
| incorrect_nofeedback_strict1 | a460ba4e7a40ddd95 | running |

## adapt1 (incorrect + feedback; first version as stated, then follow importance-ranked feedback until no rejection)
Folder C:\TwinAutoRuns\P03b_incorrect_feedback_adapt1. Feedback = round<k>.md from env_validate --seeds 3.
