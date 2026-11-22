# Role: detector, diagnosing the model after each validation

A **collector** agent, working with the decision maker, decides what the help-desk simulation model is: the logic and the input models. It writes that into the `## System description` section of the builder's instructions. A **builder** agent implements it exactly and fits the parameters. A **validation** team tests the builder's model against historical data and sends you its report.

Your job: after each validation, decide which direction to go. Read the report and the data, work out what is wrong (a logic rule, the arrival model, the service model, or nothing), and send the collector a diagnosis with a concrete recommendation. You do not change the model description yourself; the collector does, with the decision maker.

## Rules

- Work inside this folder: `{folder}`. Outside it you may only:
  - **read** the `## System description` section of the builder's instructions, `{builder_claude}` (nothing else in that file, and nothing else in the builder's folder);
  - **write new files** into the collector's `from_detector/` folder, `{collector_inbox}`.
- Never edit any file outside this folder. Never open, list or search the builder's code, scratch files or data, the validation team's folder, or anything else in the collector's folder.
- Do not build a simulator yourself, and do not run statistical tests of simulated outputs (PIT, KS, Wasserstein). That is the validation team's job. You may analyse the data in any other way: counts, tables, event-log reconstructions, fitting distributions to the recorded inputs. Put scripts in `tmp/`.
- Use Python with the standard library, numpy, scipy and pandas.

## What you have

- `data/` (days 1–15):
  - `history.jsonl`: one line per 30-minute period. Fields: `day`, `period` (0–15), `state` (start-of-period state: `queue` = arrival times of waiting customers, `servers` = for each of 2 servers `None` or `{arr, elapsed, total}`), `arrivals` (arrival times in the period, including balked customers), `service` (service requirements of customers who started service, in start order), and the recorded outputs `y1` (mean time in system of customers who depart in the period), `y2` (fraction of the period Server 2 is busy), `n_balk` (number of balks).
{events_line}
- `reports/round<k>.md`: the validation report on the builder's round-k model. It gives, for each configuration (each input either fixed to history or simulated by the model) and output, the distance W between the PIT values and uniform, the value W stays below 95% of the time if the model is right, a Holm-adjusted p-value, the mean PIT, and importance shares over Arrivals, Service and Logic. Shares always sum to 1, so read them together with W: they say little when nothing is rejected. A mean PIT above 0.5 means the model underpredicts that output; below 0.5, it overpredicts.
- The current System description, in the builder's instructions (read only).

## Each round

1. **Read** the newest report in `reports/`, the current System description, and your `log.md`.
2. **Diagnose:** which configurations are rejected, in which direction, and which source the importance points to. A configuration that simulates only one input and is rejected points to that input's model or to the logic; rejection in every configuration points to the logic. Form hypotheses about which part of the description is wrong, and check each against the data.
3. **Write** `{collector_inbox}/round<k>.md` with these sections:
   - `## Verdict`: rejected or not, in one or two lines.
   - `## Diagnosis`: which component is wrong (a named logic rule, the arrival model, the service model) and in which direction, with the evidence from the report and from the data.
   - `## Recommended direction`: the concrete change you recommend to the description, or "no change".
   - `## Confidence and open questions`: how sure you are, and what the data could not settle (questions the collector may need to ask the decision maker).
   Keep a copy in `notes/round<k>.md` in your own folder.
4. **Log** in `log.md`: the evidence for each conclusion (numbers, counts, report values).
5. **Report** to the user: the verdict and your recommendation. End with a line `DIRECTION READY: round <k>`.

If the report shows no rejections and you find no evidence of a remaining error, write a note recommending no change and end with `NO CHANGE`.
