Round 2 is prepared. The report's one problem is in the builder's code, and I've made the description state the rule more explicitly so the carry-over is covered.

**Diagnosis.** The round 1 report says the builder never frees an agent after its call ends, and it carries finished callers into the next period. The description already said "its agent becomes free", so the logic was right and the builder did not implement it. A check I ran on `data/events.csv` supports the rule: every departure with callers waiting was followed by a start on the same agent at the same instant (2,812 of 2,812). The script is in `tmp/check_free_after_depart.py`.

**What I changed in the builder's System description** (two insertions under *Service*, and the *Changes* line; the diff against my backup shows nothing else changed):
- An agent is free at the instant its call ends, and it is offered callers at that instant.
- A finished call is never in service again. It is not in any server in the returned state and is not carried into a later period.
- The state at `t_stop` lists only callers whose call has not ended before `t_stop`. A call ending exactly at `t_stop` is still listed, with remaining service 0.
- *Changes from the previous version* now has one line for this change, in place of "None (first version)".

**Records.** `spec/round2.md` holds the description and the open questions. `log.md` has the round 2 decisions and their sources. `conversation.md` has the entry, dated 2026-12-11. I took this under `documents/decision_maker_note.md`: it clarifies a rule you stated and does not contradict it, so I did not send a question. Please tell me if you want it changed back.

**Open items, not changed this round:**
- The builder's interface still says "y4 over the window's length", which conflicts with the Outputs definition. I used the Outputs definition.
- The reviewer says `fit.py` cannot find `history.jsonl` in `data/`. My `data/` does contain that file, so the builder's copy may be missing it. I cannot check the builder's folder.

DESCRIPTION READY: round 2