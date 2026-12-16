Round 1 is written. The builder's System description is replaced, and the rest of its file is unchanged. The decision maker was unavailable, so I followed `documents/decision_maker_note.md`: I chose what the data support where the documents were silent, kept the documented rules where the data disagreed, and logged both.

**What the description says**
- **Logic:** capacity of 6 in the system (queue plus both servers), with balking at 6. Server 1 takes a customer whenever it is free. Server 2 starts only when it is free and at least 5 are waiting, checked when it frees and when a customer joins.
- **Order at one instant:** completions before arrivals, and Server 1 before Server 2. The documents don't specify this, so it is my choice.
- **Outputs:** `y1`, `y2` and `n_balk` defined over the simulated window, since the documents list them without definitions.
- **Input models:**
  - Arrivals: Poisson, with one rate per half-hour period. The documents say only "random; the rate changes over the day". Within-period gaps pass an exponential test in every period.
  - Service: exponential, one rate shared by both servers and all periods, as the documents state.

**Two conflicts between the documents and the data, kept as written**
- **Service is not exponential in the data.** The coefficient of variation is about 0.57 for both servers and in every period; an exponential has 1.0. Kept exponential because the documents name it explicitly. This is the most likely source of a Part 2 failure in the first validation report.
- **Capacity is exceeded in the recorded states.** At 10 period starts the system already holds 7 or 8 customers (4 of them have 8), against a cap of 6. Kept at 6. The validation replay's admission table should show which rule the real system follows.

**Files**
- `spec/round1.md`: the description copy, the changes from the documents, and the open questions.
- `log.md`: each decision with its source, evidence and confidence.
- `conversation.md`: what was decided under the note, dated 2026-11-23.
- `tmp/arr_check.py` and `tmp/svc_check.py`: the analyses behind the arrival and service choices.

Nothing has been validated yet, because `from_test/` is empty.

DESCRIPTION READY: round 1