Round 2 is ready. I rewrote the builder's System description to address both problems in the round-1 report, and I did not touch anything else in the builder's file.

**What the report found**

1. **Patients never reached the doctors.** The reviewer read the builder's code and found that the triage-end step never adds the patient to the doctor queue. The description already said this, and the documents support it. So the fault is in the builder's implementation, not the rule. I restated the triage-end event as explicit steps: the patient keeps its `id`, `arr` and `cls`, joins the doctor queue with `q` = now, and only then do the offers happen. I listed this under "Changes from the previous version" so the builder checks that the step exists.

2. **The fit could not be reproduced.** The reviewer says `data/history.jsonl` is missing. In this folder it is present (2 MB, 15 days, 240 records). I checked the fields I point to: 979 arrivals (701 R, 278 U), 973 / 531 / 430 service starts for servers 1 / 2 / 3, and every start has its `service` value. I added a "Fitting data" paragraph saying which fields to use and how to estimate: maximum likelihood, arrival rate = count / (days × 30 min) per period, and `p` = share urgent. The families are unchanged.

**Things for you to check**

- **The reviewer may have seen a different copy of `data/`.** The reviewer lists an `outputs.csv` that is not in this folder, and no `history.jsonl`. I did not change the description for this, but it is worth checking how the review was set up.
- **The fitting method is my choice.** The documents do not state it. You can change it when the decision maker is available.
- **Round-1 open questions are still open:** same-instant event order, triage variation by period or class, and the remaining-service rule. The report did not raise them, so I left them as they were.

**Files**
- Builder's System description: edited. A diff against a saved copy shows only that section changed.
- `spec/round2.md`, `log.md`, `conversation.md`: updated.
- `tmp/`: one check script and two copies of the builder file (before-edit copy and the extraction script).

I did not run the builder or the simulator; that is for the next round.

DESCRIPTION READY: round 2