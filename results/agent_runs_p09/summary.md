# P09 case 1: results (two runs per approach)

| | A run 1 | A run 2 | B run 1 | B run 2 |
|---|---|---|---|---|
| Final Agent 3 rule | exact (10 min) | exact | exact | exact |
| Final service | per agent | per agent | per agent | per agent |
| Rounds | 3 | 3 | 2 | 2 |
| **Held-out tests rejected (of 12)** | **0** | **0** | **0** | **0** |
| **LLM judge score (of 10, 3 blind judges)** | **10** | **10** | **10** | **10** |
| Held-out logic mismatches | 0 | 0 | 0 | 0 |
| Cost | $0.23 | $0.28 | $0.13 | $0.16 |
| Time | 14.6 min | 17.5 min | 23.5 min | 17.4 min |
| Total tokens (input + output + cache) | 4.49 M | 4.98 M | 3.08 M | 4.24 M |
| Output tokens | 112 k | 121 k | 126 k | 154 k |

Total cost of the four runs: $0.80; judging $0.16 (plus $0.02 for the calibration).

## How the runs went

- Our framework, both runs: round 1 showed 133 start-or-wait mismatches; the report's best pair of quantities was
  "free agents" x "time since the last completion by Agent 3", and the collector wrote the 10-minute rule. Round 2:
  0 mismatches, 2 tests rejected (y2, Agent 3's share); the collector found Agent 3's longer service in the data.
  Round 3 clean.
- LLM review, both runs: in round 1 the reviewer rebuilt the queue from the event log, found that 133 of 133 calls
  arriving within 9.7 minutes after Agent 3's last call went to Agent 3 and none after 10 minutes, and that Agent 3's
  calls average 6.1 minutes. Both errors were fixed in round 2 and the reviewer passed the model.

## What this shows

- Both approaches recovered the true model in every run; every measure ties. LLM review was cheaper (one round fewer).
- Unlike P08, the history-dependent rule here depends on the same agent's own last event, which a reviewer can measure
  directly from the event log. In P08 the rule depended on another customer type's hang-up, which the reviewers did not
  find. P09 does not show the separation P08 shows.


## Our framework with directed correction (A2, two more runs, 2026-11-26)

Changes to our framework only; the LLM review runs (B) are unchanged:
1. **Report, Part 3: input streams checked directly.** Each recorded input stream (arrivals per period, the service of
   each agent's calls) is compared with what the model itself generates for it (Poisson test, two-sample KS, Holm).
   The logic does not enter, so a wrong input model shows in round 1 even when the logic is also wrong. On the harness
   models: true model 0 streams rejected, logic error alone 0, the documents' model 3 (all service streams).
2. **Collector: directed correction.** It fixes everything the report flags in one round (logic from Part 1's tables,
   input models from Part 3), uses the data only to pin a constant the report points to (at most three short
   scripts), and lists the changes for the builder (`### Changes from the previous version`).
3. **Builder: changes only what that list names**, in a fresh session every round; after a change it runs fit.py and
   one call of the simulator, nothing else.
Accuracy is still Part 2 (12 tests), the same for every arm.

| | A2 run 1 | A2 run 2 | A run 1 | A run 2 | B run 1 | B run 2 |
|---|---|---|---|---|---|---|
| Rounds | **2** | **2** | 3 | 3 | 2 | 2 |
| Held-out tests rejected (of 12) | 0 | 0 | 0 | 0 | 0 | 0 |
| LLM judge score (of 10) | 10 | 10 | 10 | 10 | 10 | 10 |
| Held-out logic mismatches | 0 | 0 | 0 | 0 | 0 | 0 |
| **Cost** | **$0.079** | **$0.098** | $0.232 | $0.277 | $0.129 | $0.162 |
| **Time** | **9.5 min** | **10.7 min** | 14.6 min | 17.5 min | 23.5 min | 17.4 min |
| Total tokens | **1.48 M** | **1.91 M** | 4.49 M | 4.98 M | 3.08 M | 4.24 M |
| Output tokens | **76 k** | **80 k** | 112 k | 121 k | 126 k | 154 k |
| Tool calls | 39 | 39 | 58 | 72 | 65 | 86 |

- Round 1 report: 133 logic mismatches and all three service streams rejected; both collectors wrote the 10-minute
  rule and per-agent service in round 2; round 2 was clean (0 mismatches, 0 tests, 0 streams).
- Directed correction is 65–66% cheaper than our first version and 39% cheaper than LLM review (median $0.089 against
  $0.145), and faster than both (median 10.1 min against 16.1 and 20.5). The final models are equally exact.
- Where the saving came from: one round fewer (Part 3), and the builder ($0.030–0.036 against $0.164–0.176), which no
  longer carries a growing session.
- Caveat: part of the saving is the builder's fresh session and shorter instructions, which LLM review's builder did
  not have. Two runs per arm.
