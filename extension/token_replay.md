# Token replay: localizing logic errors

Draft for discussion.

## Where it fits

1. **Logic: token replay (this method).** The model is driven by the real inputs at every step, so the input models play no part: the logic is checked on its own, without simulation noise. A mismatch names the component and the states where it is wrong. The agent repairs it, and the replay is repeated until no component mismatches.
2. **Input models: subtrace-conditional tests.** The agent first refits its input models, because they are usually estimated through the logic and may have absorbed the logic error. With the logic verified, a rejection points to the input models, and the configuration pattern says which one. The attribution then needs no Logic factor.
3. **Re-certify.** Run the subtrace-conditional tests on held-out days, logic and inputs together. Zero mismatches on the training days is not a certificate: the replay covers only states the history visited, and the agent could have fitted the log.

Token replay also takes the place of the full-trace logic check (§3.1 of the WSC2026 paper), at a finer grain: per event rather than per period, and naming a component rather than giving a pass or fail.

This order assumes full observability. Without event logs, token replay cannot run first: the subtrace-conditional tests detect the problem, and relaxations localize it.

## Assumptions

- The real state is **fully observable**: before every event we know the queue, what each server is doing, and when its current service ends.
- The real **event log** is available: every event (arrival, completion, ...) with its time and the decisions taken at it (admit or balk, which server starts whom, or stays idle).
- The **input traces** are known (arrival times, service times), so the model can be driven by them.
- The model can be **hot-started**: started from a given state at a given time with its inputs fixed to the traces.

## Idea

The real log is a chain of steps: state before event k → event k and the decisions taken at it → state before event k+1. A correct model, started in the real state before event k and fed the real inputs, must reproduce that step exactly.

So for every k we hot-start the model in the real state before event k, run it **until the next real event**, and compare the step. Then we throw the model's run away and start again from the real state before event k+1. Because every comparison starts from the real state, a difference can only come from what the model did inside that one step, and that tells us which part of the logic to blame.

## Algorithm

```
Input:  real log: events e_1..e_n at times t_1..t_n,
                  real state s_k just before each event e_k,
                  real decisions d_k taken at e_k
        input traces z (arrival times, service times)
        model M (hot-startable)

1  for k = 1..n:
2      start M in state s_k at time t_k, inputs fixed to z
3      run M through event e_k and up to (not including) time t_{k+1}
4      record:  the model's decisions at e_k                      → compare with d_k
5               any events the model has before t_{k+1}          → should be none
6               the model's next event (time, type)              → compare with e_{k+1}
7               the model's state just before t_{k+1}            → compare with s_{k+1}
8      classify the step (table below) and record it, with s_k
9
10 for each component c:
11     n_c = number of steps where c made a decision
12     m_c = number of those steps that were mismatches blamed on c
13     describe where:  the states where c matched and where it mismatched
14                      (e.g. a table by number waiting, or a small tree on state features)
15     keep 2–3 example steps (time, customers involved)
16 rank components (by m_c, or better by how much each one moves the outputs)
17 report to the agent (format below)
```

### How a step is classified

Checked in this order; the first difference found decides.

| What differs | Blame | Typical cause |
|---|---|---|
| decisions at e_k (line 4) | the component that made the differing decision | wrong rule (threshold, capacity, priority) |
| the model has an extra event before t_{k+1}, or its next event differs (lines 5–6) | timing / scheduling logic | wrong service handling, or a decision taken at a moment the real system never decides |
| only the state before t_{k+1} (line 7) | state update (bookkeeping) | counter or queue updated wrongly |
| a real event type the model cannot produce at all | missing mechanism | the agent must **add** a component, not fix one |
| nothing | match | |

### What the agent receives

For each component with mismatches, most important first:
- **which component** is wrong;
- **where**: the states in which it mismatches, and the states in which it matches (the contrast suggests the correct rule);
- **examples**: two or three steps with times and customers;
- **missing mechanisms**, if any.

### If a component is itself random

If the model's decision is random (for example random routing), one mismatch is not proof. Hot-start that step R times with fresh randomness for that component only, compute the probability the model gives the real decision, turn it into a randomized PIT, and test each component's PIT values for uniformity (W with Holm across components). This is subtrace-conditional validation applied to decisions instead of outputs.

## Limitations

- Needs the event log and full observability. Without them, use relaxations or coverage-based localization instead.
- Checks only the states the history visited; rules in states never seen remain untested.
- Mismatch counts measure frequency, not impact. Rank by effect on outputs where possible.
- If the agent is shown individual mismatches, it can fit them case by case. Keep held-out days for re-certification.

---

## Worked example: P01 with the Server 2 threshold set to 5 instead of 3

Computed by [token_replay_example.py](token_replay_example.py) (seed 15, a 10-minute stretch of the peak period). Every table below is its output. Rerun with:

```
python -I extension/token_replay_example.py --seed 15 --horizon 10
```

### The rules

| | Real system | Agent's model |
|---|---|---|
| L1 admission | balk if 8 are in the system | same |
| L2 discipline | FIFO | same |
| L3 Server 1 | when free, start the head of the queue | same |
| L4 Server 2 | when free, start the head of the queue **only if at least 3 are waiting**; checked when Server 2 becomes free and when a customer joins | same, but **at least 5** (the fault) |

Customers are numbered C₁, C₂, … in order of arrival; a queue is listed front (served next) to back. W = number waiting.

### The traces (generated)

Arrivals: Poisson at 1.15 per minute (P01's peak rate). Service: lognormal, mean 1.6 min, CV 0.6, one service time per customer. At time 0, C₁ is in Server 1 (1.10 min left), C₂ in Server 2 (0.80 min left), and C₃ C₄ are waiting.

| Customer | Arrival time | Service time |
|---|---|---|
| C₁ | in system at 0 | 1.10 (remaining) |
| C₂ | in system at 0 | 0.80 (remaining) |
| C₃ | in system at 0 | 1.65 |
| C₄ | in system at 0 | 2.97 |
| C₅ | 2.17 | 1.84 |
| C₆ | 3.50 | 3.45 |
| C₇ | 3.75 | 1.95 |
| C₈ | 3.79 | 1.24 |
| C₉ | 5.14 | 0.59 |
| C₁₀ | 5.35 | 0.58 |
| C₁₁ | 5.96 | 1.54 |
| C₁₂ | 6.03 | 2.01 |
| C₁₃ | 6.38 | 3.06 |
| C₁₄ | 6.80 | 0.98 |
| C₁₅ | 7.00 | 1.43 |

### The real log (input to the algorithm)

Each row is one event e_k with the state s_k just before it and the decisions d_k taken at it. "(till 5.72)" is when that service ends.

| # | Time | Event | Queue before | S1 before | S2 before | Real decisions |
|---|---|---|---|---|---|---|
| 1 | 0.80 | S2 finishes C₂ | C₃ C₄ | C₁ (till 1.10) | C₂ (till 0.80) | S2 stays idle |
| 2 | 1.10 | S1 finishes C₁ | C₃ C₄ | C₁ (till 1.10) | idle | S1 starts C₃ |
| 3 | 2.17 | C₅ arrives | C₄ | C₃ (till 2.75) | idle | admit; S2 stays idle |
| 4 | 2.75 | S1 finishes C₃ | C₄ C₅ | C₃ (till 2.75) | idle | S1 starts C₄ |
| 5 | 3.50 | C₆ arrives | C₅ | C₄ (till 5.72) | idle | admit; S2 stays idle |
| 6 | 3.75 | C₇ arrives | C₅ C₆ | C₄ (till 5.72) | idle | admit; S2 starts C₅ |
| 7 | 3.79 | C₈ arrives | C₆ C₇ | C₄ (till 5.72) | C₅ (till 5.59) | admit |
| 8 | 5.14 | C₉ arrives | C₆ C₇ C₈ | C₄ (till 5.72) | C₅ (till 5.59) | admit |
| 9 | 5.35 | C₁₀ arrives | C₆ C₇ C₈ C₉ | C₄ (till 5.72) | C₅ (till 5.59) | admit |
| 10 | 5.59 | S2 finishes C₅ | C₆ C₇ C₈ C₉ C₁₀ | C₄ (till 5.72) | C₅ (till 5.59) | S2 starts C₆ |
| 11 | 5.72 | S1 finishes C₄ | C₇ C₈ C₉ C₁₀ | C₄ (till 5.72) | C₆ (till 9.04) | S1 starts C₇ |
| 12 | 5.96 | C₁₁ arrives | C₈ C₉ C₁₀ | C₇ (till 7.67) | C₆ (till 9.04) | admit |
| 13 | 6.03 | C₁₂ arrives | C₈ C₉ C₁₀ C₁₁ | C₇ (till 7.67) | C₆ (till 9.04) | admit |
| 14 | 6.38 | C₁₃ arrives | C₈ C₉ C₁₀ C₁₁ C₁₂ | C₇ (till 7.67) | C₆ (till 9.04) | admit |
| 15 | 6.80 | C₁₄ arrives | C₈ C₉ C₁₀ C₁₁ C₁₂ C₁₃ | C₇ (till 7.67) | C₆ (till 9.04) | balk |
| 16 | 7.00 | C₁₅ arrives | C₈ C₉ C₁₀ C₁₁ C₁₂ C₁₃ | C₇ (till 7.67) | C₆ (till 9.04) | balk |
| 17 | 7.67 | S1 finishes C₇ | C₈ C₉ C₁₀ C₁₁ C₁₂ C₁₃ | C₇ (till 7.67) | C₆ (till 9.04) | S1 starts C₈ |
| 18 | 8.91 | S1 finishes C₈ | C₉ C₁₀ C₁₁ C₁₂ C₁₃ | C₈ (till 8.91) | C₆ (till 9.04) | S1 starts C₉ |
| 19 | 9.04 | S2 finishes C₆ | C₁₀ C₁₁ C₁₂ C₁₃ | C₉ (till 9.50) | C₆ (till 9.04) | S2 starts C₁₀ |
| 20 | 9.50 | S1 finishes C₉ | C₁₁ C₁₂ C₁₃ | C₉ (till 9.50) | C₁₀ (till 9.62) | S1 starts C₁₁ |
| 21 | 9.62 | S2 finishes C₁₀ | C₁₂ C₁₃ | C₁₁ (till 11.04) | C₁₀ (till 9.62) | S2 stays idle |

### The replay (lines 1–8, one row per step)

The model is hot-started in the state of that row and run to the next real event.

| # | Time | Event | Real decisions | Model decisions | Extra model events | Next event same? | State at next event same? | Result |
|---|---|---|---|---|---|---|---|---|
| 1 | 0.80 | S2 finishes C₂ | S2 stays idle | S2 stays idle | none | yes | yes | match |
| 2 | 1.10 | S1 finishes C₁ | S1 starts C₃ | S1 starts C₃ | none | yes | yes | match |
| 3 | 2.17 | C₅ arrives | admit; S2 stays idle | admit; S2 stays idle | none | yes | yes | match |
| 4 | 2.75 | S1 finishes C₃ | S1 starts C₄ | S1 starts C₄ | none | yes | yes | match |
| 5 | 3.50 | C₆ arrives | admit; S2 stays idle | admit; S2 stays idle | none | yes | yes | match |
| 6 | 3.75 | C₇ arrives | **admit; S2 starts C₅** | **admit; S2 stays idle** | none | yes | no | **mismatch: decision, blame L4** |
| 7 | 3.79 | C₈ arrives | admit | admit | none | yes | yes | match |
| 8 | 5.14 | C₉ arrives | admit | admit | none | yes | yes | match |
| 9 | 5.35 | C₁₀ arrives | admit | admit | none | yes | yes | match |
| 10 | 5.59 | S2 finishes C₅ | S2 starts C₆ | S2 starts C₆ | none | yes | yes | match |
| 11 | 5.72 | S1 finishes C₄ | S1 starts C₇ | S1 starts C₇ | none | yes | yes | match |
| 12 | 5.96 | C₁₁ arrives | admit | admit | none | yes | yes | match |
| 13 | 6.03 | C₁₂ arrives | admit | admit | none | yes | yes | match |
| 14 | 6.38 | C₁₃ arrives | admit | admit | none | yes | yes | match |
| 15 | 6.80 | C₁₄ arrives | balk | balk | none | yes | yes | match |
| 16 | 7.00 | C₁₅ arrives | balk | balk | none | yes | yes | match |
| 17 | 7.67 | S1 finishes C₇ | S1 starts C₈ | S1 starts C₈ | none | yes | yes | match |
| 18 | 8.91 | S1 finishes C₈ | S1 starts C₉ | S1 starts C₉ | none | yes | yes | match |
| 19 | 9.04 | S2 finishes C₆ | **S2 starts C₁₀** | **S2 stays idle** | none | yes | no | **mismatch: decision, blame L4** |
| 20 | 9.50 | S1 finishes C₉ | S1 starts C₁₁ | S1 starts C₁₁ | none | yes | yes | match |
| 21 | 9.62 | S2 finishes C₁₀ | S2 stays idle | S2 stays idle | none | yes | yes | match |

Two rows checked by hand:
- **#6.** Before the event, C₅ C₆ wait and Server 2 is idle. C₇ joins, so 3 are waiting. Real: 3 ≥ 3, Server 2 starts C₅. Model: 3 < 5, it stays idle. The state at the next event (3.79) then differs (Server 2 busy vs idle), but the decision already differed, so the blame is L4.
- **#19.** Server 2 finishes C₆ with C₁₀ C₁₁ C₁₂ C₁₃ waiting (4). Real: starts C₁₀. Model: 4 < 5, idle. Blame L4.

Step #7 starts again from the **real** state (C₅ in Server 2), so the model's mistake at #6 does not carry over.

### Summary (lines 10–17)

| Component | Decisions | Mismatches |
|---|---|---|
| L1 admission | 11 | 0 |
| L3 Server 1 | 6 | 0 |
| L4 Server 2 | 7 | **2** |

L2 (FIFO) is checked inside every start: whenever both started someone, they started the same customer.

Server 2's decisions by number waiting:

| W | Decisions | Real starts | Model starts | Mismatches |
|---|---|---|---|---|
| 2 | 4 | 0 | 0 | 0 |
| 3 | 1 | 1 | 0 | 1 |
| 4 | 1 | 1 | 0 | 1 |
| 5 | 1 | 1 | 1 | 0 |

**Report to the agent:** "Server 2's dispatch rule (L4) is wrong. With 3 or 4 customers waiting your Server 2 stays idle, but the real one starts (for example at 3.75 with C₅ C₆ C₇ waiting, and at 9.04 with C₁₀ … C₁₃ waiting). With 2 waiting both stay idle; with 5 both start. Admission and Server 1 match everywhere."

### Contrast: the same traces without hot starts

The model runs on its own from time 0, and the two logs are compared line by line.

| # | Real event | Model event |
|---|---|---|
| 1–5 | identical | identical |
| 6 | 3.75 C₇ arrives (admit; S2 starts C₅) | 3.75 C₇ arrives (admit; S2 stays idle) |
| 7 | 3.79 C₈ arrives (admit) | 3.79 C₈ arrives (admit; S2 stays idle) |
| 8 | 5.14 C₉ arrives (admit) | 5.14 C₉ arrives (admit; S2 starts C₅) |
| 9 | 5.35 C₁₀ arrives (admit) | 5.35 C₁₀ arrives (admit) |
| 10 | 5.59 S2 finishes C₅ (S2 starts C₆) | 5.72 S1 finishes C₄ (S1 starts C₆) |
| 11 | 5.72 S1 finishes C₄ (S1 starts C₇) | 5.96 C₁₁ arrives (admit) |
| 12 | 5.96 C₁₁ arrives (admit) | 6.03 C₁₂ arrives (admit) |
| 13 | 6.03 C₁₂ arrives (admit) | 6.38 C₁₃ arrives (**balk**) |
| 14 | 6.38 C₁₃ arrives (admit) | 6.80 C₁₄ arrives (balk) |
| 15 | 6.80 C₁₄ arrives (balk) | 6.98 S2 finishes C₅ (S2 starts C₇) |
| 16 | 7.00 C₁₅ arrives (balk) | 7.00 C₁₅ arrives (**admit**) |
| 17 | 7.67 S1 finishes C₇ (S1 starts C₈) | 8.93 S2 finishes C₇ (S2 starts C₈) |
| 18 | 8.91 S1 finishes C₈ (S1 starts C₉) | 9.17 S1 finishes C₆ (S1 starts C₉) |
| 19 | 9.04 S2 finishes C₆ (S2 starts C₁₀) | 9.76 S1 finishes C₉ (S1 starts C₁₀) |
| 20 | 9.50 S1 finishes C₉ (S1 starts C₁₁) | — |
| 21 | 9.62 S2 finishes C₁₀ (S2 stays idle) | — |

Without hot starts, one wrong decision at 3.75 changes everything after it. From #10 on, the logs differ in timing, in which server serves whom, and in who balks: the model turns C₁₃ away and admits C₁₅, the reverse of reality. Reading those differences would wrongly blame admission (L1), although L1 is correct. Hot-starting every step avoids this: the fault shows up at 3.75 and nowhere else.

### To check together

1. Are the real decisions right under the P01 rules, especially #6 (Server 2 checked after C₇ joins) and #19?
2. When Server 1 finishes, Server 2 is not re-checked (this follows the reference simulator). Is that the rule you intend?
3. Each customer keeps one service time whichever server serves them. The reference simulator instead hands out service times in the order services start. Which trace definition do we want?
