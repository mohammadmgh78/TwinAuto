# Results on P01: real figures

Companion to [methodology.md](methodology.md). Every figure here is computed from P01 data; none contains made-up numbers. F1–F6, F9 and F10 use simulators with planted faults written by us; F7, F8 and F11 come from real builder agents (see the end).

## How the numbers were produced

- **Data.** P01 help desk, days 1–15 (240 half-hour periods, 9,052 instants with a real event). The real system: two servers, one FIFO queue, capacity 8 in system, Server 2 starts only when at least 3 are waiting.
- **Simulators.** Written by us, not by an agent: one simulator with the true logic, and one simulator per planted fault, each changing exactly one thing ([faulty_simulator.py](../experiments/method_p01_full/harness/faulty_simulator.py)). Input models are fitted to days 1–15 by [faulty_fit.py](../experiments/method_p01_full/harness/faulty_fit.py), optionally biased.
- **Stage 1.** Step replay ([token_replay.py](../experiments/method_p01_full/token_replay.py)) over all 9,052 instants.
- **Stage 2.** The subtrace-conditional engine of `runs/P01_full/test` (three configurations, two outputs, R = 50 replications per period, null calibrated from 20 refits of the fit, Holm, regression-tree importance with B = 50 bootstraps).
- **Code.** [p01_experiments.py](p01_experiments.py) runs everything and writes `p01_results/<simulator>.json`; [make_figures_p01.py](make_figures_p01.py) draws the figures.

The planted faults:

| Component | Simulator | Fault |
|---|---|---|
| L1 admission | L1_cap7 | balks at 7 in system instead of 8 |
| L1 admission | L1_waiting | capacity counts waiting customers only |
| L2 discipline | L2_lifo | both servers take the last customer in the queue |
| L2 discipline | L2_s2lifo | Server 2 takes the last customer in the queue |
| L3 Server 1 | L3_minwait2 | Server 1 starts only with 2 or more waiting |
| L3 Server 1 | L3_nojoin | Server 1 is not checked when a customer joins |
| L4 Server 2 | L4_thr5 | Server 2 threshold 5 instead of 3 |
| L4 Server 2 | L4_thr2 | Server 2 threshold 2 instead of 3 |
| timing | T_s2slow | service on Server 2 takes 30% longer |
| timing | T_elapsed | elapsed service ignored at a hot start |
| bookkeeping | B_drop | a waiting customer is lost when Server 2 starts |
| bookkeeping | B_balkq | a balking customer still joins the queue |

---

## F1. The pipeline

![F1](figures_p01/F1_pipeline.png)

---

## F2. Why the logic and the input models must be evaluated separately

![F2](figures_p01/F2_why_separate.png)

One simulator with the Server 2 threshold at 5, whose input models were biased to compensate (arrival rates ×1.15, service times ×0.8; found by a grid search).
- **(a)** The test on mean time in system with all inputs simulated passes: W = 0.010 against a 95% value of 0.043, Holm p = 0.98.
- **(b)** Server 2 utilization still rejects (W = 0.194).
- **(c)** The output-level attribution blames the **service model** (shares 0.70 and 0.81). The fault is in the logic.
- **(d)** Step replay finds 892 mismatches, all on Server 2, and nothing anywhere else.

---

## F3. Step replay on one stretch of history

![F3](figures_p01/F3_step_replay_example.png)

Ten minutes of generated P01 traffic (seed 15, [token_replay_example.py](token_replay_example.py)), real system against the threshold-5 simulator.
- **(a)** With a hot start before every real event, the simulator differs at exactly two instants, both Server 2 decisions (3 and 4 waiting).
- **(b)** Without hot starts, the wrong decision at 3.75 changes everything after it: service intervals, server assignments and balks all differ, and comparing the logs would wrongly implicate admission.

---

## F4. Where the rule is wrong

![F4](figures_p01/F4_where_rule_is_wrong.png)

Decision rates by state over days 1–15, threshold-5 simulator. Admission and Server 1 coincide with the real system everywhere. Server 2 starts at 3 waiting in reality and at 5 in the simulator; the 739 + 153 mismatches lie exactly at 3 and 4 waiting. The figure reads off the correct threshold.

---

## F5. Localization accuracy over twelve planted logic faults

![F5](figures_p01/F5_localization_accuracy.png)

- **(a) Step replay.** For every one of the 12 faults, 100% of the mismatches fall on the planted component. The correct simulator has 0 mismatches in 9,052 steps.
- **(b) Output-level tests.** For **4 of the 12 faults no test rejects** (smallest Holm p: 1.00, 0.22, 0.96, 0.051): capacity 7, capacity counting waiting customers, Server 2 taking the last customer, and a balking customer joining the queue. Where tests do reject, the attribution can only say "Logic", never which component, and it also gives Logic a large share for the correct simulator (0.52 for y1, 0.93 for y2), where nothing is wrong.

One engine change came out of this experiment: at first, the "elapsed service ignored" fault was partly blamed on Server 1 and Server 2, because the departure that should have freed a server did not happen, and the following start decision was compared anyway. Step replay now checks that the triggering departures match before comparing decisions; with that, all 12 faults are attributed entirely to their component.

---

## F6. Stage 2 attribution once the logic is verified

![F6](figures_p01/F6_attribution_after_stage1.png)

A service model 25% too long, with and without the threshold-5 logic fault.
- **Logic correct** (the situation after stage 1): the attribution points at the service model, 0.98 for y1 and 0.90 for y2.
- **Logic fault present:** for y1, 0.92 goes to Logic and only 0.08 to Service; for y2, the shares split between Service (0.61) and Arrivals (0.37), although the arrival model is correct.

---

## F9. Random decisions: the per-decision test

![F9](figures_p01/F9_random_decisions.png)

At each of the 6,425 real instants where Server 2 was free, the simulator is hot-started 30 times and the probability that it starts a customer gives a randomized PIT for the real decision.
- Correct rule: W = 0.0033, below the 95% value of 0.0072.
- A random Server 2 that starts with probability 0.7 whenever 2 or more wait: W = 0.0326, 4.5 times the 95% value. Too many decisions fall at low PIT values: the simulator starts customers that the real Server 2 left waiting.

---

## F10. How much history step replay needs

![F10](figures_p01/F10_history_needed.png)

Replaying the history period by period (each day starts empty and light), every planted fault produced its first mismatch within 2.5 hours of history, and from that moment the planted component led the mismatch counts and stayed in the lead. Faults that act only under congestion (capacity, balking) appear last, when the first busy period arrives.

---

## Agent experiment (F7, F8, F11)

**Set-up** ([agent_experiment.py](../experiments/method_p01_full/agent_experiment.py)).
- 10 builder agents (Claude Opus 5.5), each an isolated headless `claude -p` process in its own folder `C:/TwinAutoRuns/P01F_<arm>_rep<k>` (no MCP, no web, no subagents, clean environment).
- Same instructions and data for all: the P01_full builder `CLAUDE.md` with the Server 2 threshold written as 5 (true 3), changed in one way: the builder may correct a stated rule when the validation feedback contradicts it, but may not reconstruct the logic from the event log.
- Two arms, 5 agents each, differing only in the report delivered after each round:
  - **output-level only**: Part 2 (subtrace-conditional W, p-values, importance);
  - **output-level + step replay**: Part 1 and Part 2.
- Every round is scored with both parts on days 1–15, whatever the arm. An agent **passes** when step replay finds no mismatch and no subtrace test is rejected (Holm). The loop stops at a pass, or after 5 rounds.

### F7. Repair

![F7](figures_p01/F7_repair_curves.png)

- **Step replay arm:** 5/5 agents passed at round 2. Each read the threshold off the Server 2 table ("never starts with 0–2 waiting, starts every time with 3 (739 of 739) and with 4 (153 of 153)") and set it to 3.
- **Output-only arm:** 2/5 passed at round 2 and 3/5 at round 3. From the mean PITs they could tell only the direction (Server 2 works too little). Two guessed 3 outright and called it a guess; three stepped 5 → 4 (739 mismatches left, all at 3 waiting) → 3.
- No agent used the event log, and no agent changed any other rule or input model.

### F8. Held-out certification

![F8](figures_p01/F8_heldout_certification.png)

- All 10 final simulators have **0 step-replay mismatches on days 16–30**, and CRPS within 0.7% of the true model.
- 6 of the 10 have one held-out subtrace rejection (all inputs simulated, y1, Holm p 0.018–0.030). **The true model has the same rejection** (W ratio 1.33, Holm p = 0.03), so this is a false alarm of the stage-2 test on these held-out days, not a fault in the simulators. The likely cause is the day-level dependence that the i.i.d. null ignores (gap G4 in `reports/EXTENSIONS.md`).

### F11. Cost

![F11](figures_p01/F11_cost.png)

Median per agent: **$0.99 and 1.9 minutes of agent time** with step replay against **$1.48 and 2.5 minutes** with output-level feedback only. Totals: $5.05 and $7.05 per arm. Test time (about 2 minutes per round) is not included.

### What this experiment does and does not show

- P01 has a single one-parameter logic fault, so even output-level feedback leads every agent to the fix within 3 rounds. The gain from step replay here is one round for 3 of 5 agents, a third less cost, and the agents' certainty: step-replay agents stated the correct threshold from evidence, output-only agents guessed or searched.
- With 5 agents per arm the difference in passing at round 2 (5/5 against 2/5) is suggestive, not significant (Fisher's exact test, one-sided p ≈ 0.08).
- The planted-fault results (F5) suggest where the gap should widen: the four faults that no output-level test detects at all could never be repaired from output-level feedback. Agent runs on those faults, and on larger systems, are the next experiments.

---

## Agent experiment with a collector (three agents)

**Set-up** ([collector_experiment.py](../experiments/method_p01_full/collector_experiment.py)). Six pipelines in `C:/TwinAutoRuns/P01C_<arm>_rep<k>/`, each with a **collector** (reads the decision maker's documents and the test reports, writes the builder's System description) and a **builder** (implements the description only, never sees a report), both Claude Opus 5.5 run as isolated headless processes. The test scores every round with both stages and delivers the report to the collector. The decision maker's documents state the Server 2 threshold as 5 (true 3); a standing note says the decision maker is unavailable and that clear evidence should be followed. The collector may not reconstruct the logic from the event log on its own. Three pipelines per arm (output-level only; output-level + step replay), at most 5 rounds.

![F7c](figures_p01/F7_repair_curves_collector.png)

- **Step replay arm:** 3/3 passed at round 2. Each collector read the threshold from the Server 2 table and checked the cited examples in `events.csv`.
- **Output-only arm:** 0/3 at round 2; 2 passed at round 3 (5 → 4 → 3) and 1 at round 4. That collector made no change in round 2 ("the report shows the logic is wrong but not which rule … any new threshold would be a guess"), then stepped 5 → 4 → 3.

![F8c](figures_p01/F8_heldout_certification_collector.png)

All six final simulators: 0 held-out step-replay mismatches, CRPS within 0.8% of the true model. Two have the same held-out stage-2 rejection as the true model (a false alarm, see F8 above).

![F11c](figures_p01/F11_cost_collector.png)

Median per pipeline (collector + builder): $1.94 and 4.0 minutes with step replay, against $3.43 and 5.5 minutes without. Totals $5.68 and $11.80.

Pooled with the two-agent experiment: 8/8 pipelines with step replay passed at round 2 against 2/8 without (one-sided Fisher exact p = 0.0035); three-agent design alone 3/3 against 0/3 (p = 0.05).
