# Deterministic and Stochastic Evaluation of Agent-Generated Discrete World Models

Working draft of the methodology, for an ICML / NeurIPS submission. Section 9 lists the figures.

---

## 1. Summary

A coding agent writes a **discrete-event simulator** of a real system: a discrete world model that a decision maker will use as a digital twin. The simulator has two parts:
- **logic**: the deterministic rules that map a state and the random inputs to events and a new state;
- **input models**: the probability distributions of the random inputs (arrival times, service times, ...).

Errors in the two parts can cancel at the level of the outputs, so a simulator can pass an output-level test while both parts are wrong. We therefore evaluate them separately, in order:

1. **Deterministic evaluation of the logic (step replay).** With the real inputs fixed and the real state known, a correct simulator is a deterministic function. We hot-start it before every real event, run it to the next one, and compare. No statistics are needed, and every mismatch is attributed to a named component of the logic, in a named state.
2. **Stochastic evaluation of the input models (subtrace-conditional validation).** Once the logic is verified, we fix subsets of the input processes to their historical traces, simulate the rest, and test the resulting conditional output distributions with probability integral transforms (PIT) pooled across periods. A rejection now points to an input model, not to the logic.
3. **Certification on held-out data**, of logic and input models together.

The results of stages 1 and 2 are the feedback the agent repairs from.

---

## 2. Setting and notation

**The real system.** It evolves over periods t = 1, …, T. In period t:
- ξ_t: the state at the start of the period (queue contents, server status, elapsed service);
- ζ_t = (ζ_t1, …, ζ_tS): the random primitives of the period, one stream per input process s (for example arrivals, service times);
- y_t: the outputs (for example mean time in system, utilization).

**The history** gives, for every period:
- the state ξ_t and the realized primitives z_t (the **trace**);
- the outputs y_t;
- the **event log** E_t = (e_1, e_2, …): every event with its time, type, entity and resource (arrive, balk, start on server j, depart).

**The simulator** written by the agent is M = (L, F̂):
- L, the logic, maps a state and inputs to a sequence of events and a new state;
- F̂ = (F̂_1, …, F̂_S), the fitted input models, one per input process.

**Interface.** The agent's simulator must support three operations (the builder's contract):
1. **Hot start:** start from any given state at any time within a period, not only at the period start.
2. **Fixed inputs:** take any input process from a given trace instead of sampling it.
3. **Recording:** return every event it processes and the state it ends in, with entity ids that match the real log.

These are cheap to implement and are the only requirements both stages need.

**Components of the logic.** The logic is split into named components L = {L_1, …, L_m}, each responsible for one kind of decision: admission (admit or balk), queue discipline (which customer is served next), each server's start rule, and so on. The split comes from the system description, not from the agent's code.

---

## 3. Why separate the logic from the input models

**Cancellation.** In an M/M/1 queue with arrival rate λ = 1 and service rate μ = 2, a model with λ̂ = 1.5 and μ̂ = 2.5 has the same μ − λ and passes the marginal test (W = 0.038, p = 0.76), although both input models are wrong. The same happens between logic and inputs: a Server 2 that starts too late can be compensated by service times fitted too short.

**Agents compensate.** In our pilots (P03–P05), agents refitted every parameter after each piece of feedback. A wrong mechanism with refitted parameters often passed the output tests, and the output-level attribution assigned most of the misalignment to "Logic" for every simulator, including correct ones. Output tests alone can detect that something is wrong, but cannot say what.

**Different kinds of evidence.** The logic is deterministic given its inputs, so it can be checked exactly, event by event. The input models are distributions, so they can only be checked statistically, against many periods. Using one statistical test for both wastes the exactness available for the logic.

---

## 4. Stage 1: deterministic evaluation of the logic (step replay)

### 4.1 Idea

The event log is a chain of steps: state s_k just before event e_k → the decisions d_k taken at e_k → state s_{k+1} just before the next event. A correct simulator, started in s_k with the real inputs, must reproduce this step exactly. So for every k we hot-start the simulator in s_k, run it to the next real event, compare, and discard its run. Every comparison starts from the real state, so a difference can only come from what the simulator did inside that one step.

### 4.2 Procedure

```
Input:  for each period: real log e_1..e_n at times t_1..t_n,
        real state s_k before each e_k (rebuilt from the period-start state and the log),
        real decisions d_k at e_k, input trace z
        simulator M (hot-startable, recording)

for each period, for k = 1..n:
    start M in state s_k at time t_k, inputs fixed to z
    run M through e_k and up to (not including) t_{k+1}
    compare:  (a) M's decisions at t_k with d_k
              (b) M's events in (t_k, t_{k+1})            → should be none
              (c) M's state just before t_{k+1} with s_{k+1}
    classify the step by the first difference (table below)

for each component c:
    n_c = decisions of c checked;  m_c = mismatches blamed on c
    "where": decisions of c by state feature (e.g. number waiting), real vs model
    keep a few example steps
report per component, most important first
```

Instants with several events (an arrival and the start it triggers) form one step.

### 4.3 Classification and blame

| First difference | Blamed on | Typical cause |
|---|---|---|
| admit / balk differs | admission component | wrong capacity or balking rule |
| a server started a different entity | queue discipline | wrong priority or order |
| a server started someone when the real one did not, or the reverse | that server's start rule | wrong threshold or eligibility |
| an extra event before the next real event, or a different remaining service time | timing | wrong service handling, a decision at a moment the real system never decides |
| only the state differs (queue or server contents) | state bookkeeping | wrong counter or queue update |
| a real event type the simulator never produces | missing mechanism | a component is absent and must be added |

### 4.4 Properties

Under full observability (the real state before every event is known) and correctly reconstructed states:
- **No false alarms.** If the simulator's logic agrees with the real logic in every visited state, step replay reports zero mismatches. There is no sampling error and no significance level.
- **Exact attribution.** A mismatch at step k means the simulator's logic differs from the real logic in state s_k, in the component named by the classification.
- **Coverage is the limit.** Rules in states the history never visited are not checked. The report states which states were covered (the "where" tables).

### 4.5 Random decisions

Some components are themselves random (random routing, abandonment by patience). For those, a single mismatch is not evidence. We hot-start the step R times with fresh randomness for that component only and compute the probability that the simulator makes the real decision. This gives a randomized PIT per decision, and each component's PITs are tested for uniformity (W with Holm across components). This is the stochastic test of stage 2 applied per decision rather than per output. It joins the two stages.

### 4.6 Feedback to the agent

Per component with mismatches:
- which component is wrong;
- in which states it is wrong, and in which states it is right; the contrast usually reveals the correct rule (for example "stays idle at 3–4 waiting, starts at 5 or more: the threshold is 3, not 5");
- two or three concrete example steps (day, period, time, entities).

---

## 5. Stage 2: stochastic evaluation of the input models (subtrace-conditional validation)

Once the logic passes stage 1, the agent refits its input models (they are usually estimated through the logic and may have absorbed the logic error). Then:

**Configurations.** For each subset A of input processes, fix the processes in A to their historical traces and simulate the others from F̂. This gives the subtrace-conditional output distribution

  F_{t,A}(y) = P(Y_t ≤ y | ξ_t, ζ_{t,A} = z_{t,A}),

estimated from R replications hot-started at ξ_t. The configuration with every process fixed is full replay, already covered by stage 1.

**Test.** The observed output is transformed, U_{t,A} = F̂_{t,A}(y_t) (randomized rank; Rosenblatt transform for several outputs). Under a correct model the U_{t,A} are i.i.d. uniform, so the T periods can be pooled despite different states. The statistic is the Wasserstein distance W_A between the pooled PITs and the uniform distribution.

**Null and multiplicity.** The agent's own fitting procedure is rerun on day-bootstrap resamples, and the null distribution of W_A is calibrated from these refits, so parameter uncertainty does not create false alarms. Holm's procedure controls the family-wise error across configurations.

**Attribution.** Each configuration is coded by z_A ∈ {0,1}^S. Bootstrapped W_A values are regressed on z_A (regression-tree importance or ANOVA). With the logic verified, the factor "Logic" is no longer needed, and the importance falls on the input processes whose models are wrong.

**Practical significance (optional).** A Wasserstein ball of radius ε around F_{t,A} gives a PIT interval per period. The model passes if some choice of PITs within the intervals is uniform, which tests H_0: W(F_true, F_sim) ≤ ε instead of exact equality.

---

## 6. Stage 3: certification on held-out data

After repair, both stages are run again on held-out periods that neither the agent nor the feedback has seen:
- step replay on the held-out log (the logic generalizes beyond the days it was repaired on);
- subtrace-conditional tests on the held-out outputs.

Held-out evaluation matters because an agent shown individual mismatches could fit them case by case, and because a refitted wrong model can pass on the data it was fitted to.

---

## 7. The agentic loop

Two agents, isolated from each other and from any description of the true system:

| Agent | Does | Never does |
|---|---|---|
| **Builder** | writes the simulator from the system description and the training data; implements hot start, fixed inputs and recording; repairs from the feedback | tests its own simulator against the history (no PITs, no replay of the log) |
| **Test** | runs stage 1, then stage 2, on the training days; writes the report; delivers it to the builder | edits the simulator |

One round: build → test (stage 1, stage 2) → feedback → repair. The loop stops when stage 1 reports no mismatches and stage 2 rejects no configuration, or after a fixed number of rounds. Certification (stage 3) is run once, at the end.

---

## 8. Assumptions and scope

- **Full observability** of the state at every event, and an event log with entity ids. This holds in many logged systems (call centres, help desks, LLM serving, manufacturing lines). Without it, stage 1 cannot run, and localization falls back to relaxing one component at a time.
- **Exogenous inputs.** Inputs fixed to history must not depend on the simulator's own decisions (arrival times can be fixed; the release time of a job that depends on when its predecessor finished cannot).
- **Conditionally independent periods** for the stage-2 PIT pooling. Day-level effects need a block bootstrap.
- **Coverage.** Both stages certify only the regimes the history visited.

---

## 9. Figures

Status: **available** (can be made from what exists), **needs runs** (needs agent experiments or new problems).

| # | Figure | What it shows | Data | Status |
|---|---|---|---|---|
| F1 | **Pipeline overview**: system and history → builder agent → simulator → stage 1 (step replay) → stage 2 (subtrace) → feedback loop → stage 3 certification | the method at a glance | diagram | available |
| F2 | **Why separate**: two panels for the same simulator with a logic fault and a compensating input fault. Left: the output-level PIT histogram looks uniform (test passes). Right: step replay shows the mismatches, concentrated in one component | output tests miss what step replay catches | harness simulators with planted faults | needs a small run |
| F3 | **Step replay on one period**: timelines of the real and simulated events; hot starts marked at every event; the mismatch highlighted. Inset: the same period without hot starts, where one wrong decision makes everything after it differ and the first visible difference comes late and in the wrong component | how step replay localizes, and why re-syncing matters | the computed example (`token_replay_example.py`) | available |
| F4 | **Where the rule is wrong**: for each component, real vs simulated decision rates by state (for Server 2: start probability against number waiting, real step at 3, simulated step at 5) | the "where" tables reveal the correct rule | harness run on P01 (892 mismatches, all at 3–4 waiting) | available |
| F5 | **Localization accuracy**: confusion matrix of the planted faulty component against the component blamed, over all problems and planted faults; next to it, the same for output-level attribution (importance shares) | step replay names the right component; output-level attribution does not | planted-fault suite on every problem | needs runs |
| F6 | **Stage 2 after stage 1**: importance shares (Arrivals, Service, Logic) before and after the logic is verified, for simulators with an input-model fault | once the logic is verified, attribution falls on the right input model | planted input faults with and without a logic fault | needs runs |
| F7 | **Agent repair curves**: fraction of builder agents whose simulator passes, against round, for output-level feedback only versus output-level plus step replay; bands over ≥ 5 agents per arm | step replay makes agents repair faster and more reliably | agent runs, all problems | needs runs |
| F8 | **Held-out certification**: per final simulator, held-out W against its 95% null value, and CRPS relative to the true model | repaired simulators generalize; no overfitting to the training log | stage 3 on agent runs | needs runs |
| F9 | **Random decisions**: per-decision PIT histograms for a correct and a wrong random routing rule | the stochastic extension of stage 1 | problem with a random decision | needs a new problem |
| F10 | **Observability ablation**: localization accuracy as state variables are hidden from the log | where the method stops working | planted-fault suite with masked logs | needs runs |
| F11 | **Cost**: tokens and wall-clock time per round, by arm | the price of the method | agent logs | needs runs |

**Tables.**
- T1: the problems (system, components, input processes, planted faults, observability).
- T2: main results per problem and arm: repair success, rounds to repair, held-out pass rate, CRPS, cost.

**Problems needed for these figures** (P01 alone covers F3, F4 and part of F5):
- a problem with a logic fault and an input-model fault that partly cancel (F2, F6);
- a problem with a random decision component (F9);
- a larger system with more components and timing logic, such as the tandem queue with blocking from the WSC2026 paper or the call centre of P02–P05 (F5, F7, generality).
