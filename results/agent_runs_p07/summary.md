# P07 case 1: results and how each approach worked (runs of 2026-11-24)

One logic error. Documents: a Standard customer goes first once it has waited 5 minutes. Truth: after max(1, 5 − 0.8k)
minutes, where k = Premium service starts since the last Standard start. Correct families named (Poisson per half hour,
lognormal). One run per approach, Haiku 5.5. Design and caveats: `README.md`. Every step: `results.md`, `steps.json`.

## Results

| | A: our framework | B: LLM review |
|---|---|---|
| Final rule | max(1, 5 − 0.8k): **exact** | Standard taken at random below 5 min: **wrong** |
| Its own verdict | clean | "no problem found" |
| Rounds | 2 | 2 |
| Logic mismatches by round (days 1–15) | 143, **0** | 143, **159** |
| Output tests rejected by round (of 14) | 2, 0 | 1, 0 |
| Held-out logic mismatches (days 16–30) | 0 | 149 |
| Held-out output tests rejected (of 14) | 0 | 1 (p = 0.028) |
| Held-out CRPS / true-logic model (y1, y2) | 0.993, 1.001 | 0.980, 0.992 |
| Cost | $0.104 | $0.149 |
| Total time | 25.8 min (14.3 in our test) | 20.4 min |
| Input tokens (not cached) | 102 | 160 |
| Output tokens | 91,473 | 144,547 |
| of which thinking | 50,494 | 75,477 |
| Cache-read tokens | 2,520,652 | 3,333,793 |
| Cache-write tokens | 162,645 | 215,083 |
| Tool calls | 53 | 86 |

Both arms were scored the same way afterwards; B never saw these scores. Total cost of both runs: $0.25.

## How each worked

Both collectors opened no data in round 1 (they copied the documents).

**A: collector → builder → test → collector → builder → test**
1. Test 1: 143 mismatches, all in the choice of type. The report's search over all 780 pairs of 40 generic quantities
   picked longest Standard wait × Premium starts since the last Standard start.
2. Collector: extracted the 1,335 decisions from the data and found, for each k, the boundary between Standard and Premium
   picks (k = 0: 5.0; 1: 4.2; 2: 3.4; 3: 2.6). Fitted 5 − 0.8k, then the 1-minute minimum from one case (k = 6, wait 0.92).
3. Test 2: clean.

**B: collector → builder → reviewer → collector → builder → reviewer**
1. Reviewer 1 (32 tool calls): found that 143 of 913 decisions below 5 minutes break the rule. Tested waits, queue
   lengths, agents, period, time of day, previous service time, time since the last arrival, per-day thresholds; never the
   history of starts. Reported a probability rising with the wait, mechanism unknown.
2. Collector: also searched for a cause (agent, the agent's last type, day, period, queue lengths, Premium wait), found only
   the Standard wait, and wrote a logistic probability p(w) fitted to the data.
3. Reviewer 2: the model's choice rates by wait and its wait distributions matched the real ones, so it passed.

## How the LLM reviewer found that there was a problem (but not what it was)

It found the error by reading the data and reasoning about it, with no help from our method. Its steps in round 1:

1. **Read the documents** and took the rule as a claim to check: "Standard first after 5 minutes, otherwise Premium".
2. **Rebuilt the queue from the real event log.** For each start from the queue, it worked out who was waiting at that
   moment and which customer the documented rule would choose (step 7). It also fixed a bug in its own rebuild (step 8).
3. **Compared the rule with what happened:** 143 starts broke it (step 7), all of the same kind: a Standard customer taken
   below 5 minutes while a Premium waited, spread over most days (steps 9–10).
4. **Checked the model the same way** on its free-run logs: the model never does this, so the model and reality disagree.

So the first half is simple consistency checking: the documents make an exact claim, the event log contains every
decision, and an LLM that can write a script can test the claim against each one. That is why it always saw the problem.

The second half, finding the cause, failed. It can only test variables it thinks of, and it thought of the visible state at
the decision: waits, queue lengths, agents, time of day, the previous service, the last arrival. The cause is in the history
(how many Premium customers were served since the last Standard one), which it never tried. When none of its variables
separated the choices, it concluded the choice was random (steps 13–15). A random rule then matched every average it
compared, so in round 2 it passed the model.

In the first P07 runs it did find the rule, because the state then contained a field `recent` (the last 10 service starts),
which pointed it to the history. Our framework's report searches a fixed, generic set of 40 quantities that includes
history counts, so the collector was shown the right variable without having to think of it.

## What this does and does not show

- B's error does not show in the outputs: the random rule passes all 14 output tests on days 1–15, one borderline rejection
  held out, and its CRPS is no worse than the true model's. Only step replay shows the rule is wrong.
- One run each; a second run could differ.
- A's report does much of the work: k is one of the 40 generic quantities and the pair search picks it. B's reviewer got
  only the real and simulated logs and outputs.
- B's mismatch count depends on the random seed, because its rule is random.
- A's time is mostly our test, and how long it takes depends on how fast each builder's code is.
- Isolation: no terms from our method in arm B's transcripts; no agent read outside its allowed folders.
