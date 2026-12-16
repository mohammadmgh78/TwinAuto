# P07 case 1: one run per approach (Haiku 5.5, 2026-11-24)

One logic error. Documents: Standard goes first after 5 minutes. Truth: after max(1, 5 - 0.8 k) minutes, k = Premium
service starts since the last Standard start. The documents name the correct families (Poisson per half hour, lognormal).
One run per approach: this shows how they work, not which is better. These runs replace the earlier P07 runs.

## Design

- Order in every round: collector -> builder -> checker -> report to the collector.
- Round 1: the collector copies the documents and opens no data. After a report it may analyse the data to diagnose.
- Every recorded state carries `today`, all arrivals, starts and completions of the day so far (experiments/method_p07/today.py).
- A, our framework: step replay, then subtrace-conditional output tests. The report tabulates generic quantities: 4 of the
  queue, 6 times since the last event of each kind, 30 counts of one kind since the last of another, and the best of all
  780 pairs of these 40 quantities, chosen by prediction of the real choices.
- B, LLM review: documents, the real event log and outputs, and the event logs and outputs of 10 free runs of 15 days of
  the model. No code, description, recorded states, restart or fixed inputs, and no words from our method.

## Files

- `results.md`, `results.csv`: tokens (input, output, cache read, cache write), cost, time and accuracy for every step of
  the sequence. Both arms are scored the same way after the fact; arm B never sees the scores.
- `P07_L1_replay_rep1/steps.json`, `P07_L1_review_rep1/steps.json`: `sequence` in true order, the test as its own step.
- `files_summary.json`: files opened by each agent, in order. `usage_*.csv`: raw usage. `rounds.json`, `post.json`.

`thinking_summary` is written by the provider's model from the hidden thinking and can be slightly wrong. File lists marked
`inferred` come from the text of shell commands and scripts.

## What is not equal between the arms

- A's checker uses recorded states and inputs and a generic table that includes the true variable (one of 40 quantities;
  the search over pairs picks it). B's reviewer gets neither the states nor `today`, only logs and outputs.
- The B builder and collector still have the recorded states, and the builder's interface allows restarts.
- The mismatch count of a model with a random rule depends on the random seed.
