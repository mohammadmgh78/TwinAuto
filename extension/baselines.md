# Baselines: what we looked at and how each fits

Fourth version, 2026-11-23. Nothing has been implemented or run.

**Conclusion.** One method could be run on P01 nearly as published: **SOCIA-EVO**. It was not built or tested for discrete-event simulation, so it is an optional external baseline, to be tried once on the easiest level before deciding. No other method we read can be run on P01 as published. The main comparison is between versions of our own pipeline, labelled as ours (last section).

## What a baseline would need

Our setting: an agent writes a discrete-event simulator from a description that contains errors, and real event data must lead to the correction. A baseline must:

1. **Discrete-event:** work on simulators with a queue and exact event times.
2. **Agent-written logic:** the agent writes the rules, rather than filling in a hand-written engine.
3. **Corrected by real data:** data from the real system leads to a change in the simulator's code.
4. **No oracle:** it needs no correct description, reference code or true simulator.
5. **Runnable as published:** it runs on P01 without us designing parts of it.

## Summary

| Method | 1 Discrete-event | 2 Agent-written logic | 3 Corrected by real data | 4 No oracle | 5 Runnable as published |
|---|---|---|---|---|---|
| **SOCIA-EVO** | not shown | yes | **yes** | mostly (one-time expert review) | nearly |
| Simthesizer | yes | partly | **yes** | yes | no |
| G-Sim | no | yes | **yes** | paper yes, code no | no |
| WorldCoder | no | yes | **yes** | yes | no |
| DEVS-GEN | yes | yes | no | no | no |
| Krämer & Heger | yes | yes | no | no | no |
| SimLLM | yes | yes | no | no | no |
| Digital Twin Builder | no | yes | no | no | no |
| Sketch2DES, FactoryFlow, Chotaliya et al. | yes | no | no | no | no |
| SimBench | no | yes | no | mostly no | no |
| Fachada et al., Omote | no | yes | no | no | no |
| Gómez-Guillén et al., Xia et al. | no | no | parameters only / no | – | no |

"No" in column 4 means the method trusts a specification, reference implementation or reference simulator to be correct. In our problem the specification is what is wrong.

## SOCIA-EVO (Hua et al., ACL 2026; not in the reading list): usable with care

Paper: https://arxiv.org/abs/2604.17351. Code: https://github.com/cruiseresearchgroup/SOCIA-EVO.

**What it does.**
1. An agent reads the task description and data and writes a fixed specification, the Blueprint. Experts review it once.
2. An agent writes the simulator and a calibrator.
3. The calibrator tunes the parameters for that structure.
4. An agent reads the metrics and the code and proposes what is wrong. Each diagnosis must name a metric.
5. Each fix is a hypothesis. It counts as a success if its metrics improve by more than 3%, and as a failure if they worsen by more than that.
6. Fixes are selected for the next round under a limited prompt size.
7. It stops when improvement plateaus or reverses, with at most 9 rounds.

**What it was tested on.** User ratings (20,000 reviews), mask wearing among 100 connected residents (synthetic), and daily mobility of 69 residents (real data). None has a queue or limited servers.

**Why it can be applied.** It needs a task description and data files, and it writes ordinary code. The README lists Claude models among its options.

**Where it doesn't match.**
- The Blueprint asks for a time step, agent roles and an interaction topology.
- Metrics are the only comparison with data: no restart from a real state, no event-by-event comparison.
- It tunes parameters before judging the logic, and attributes what remains to the logic. A wrong rule can then be partly absorbed by other parameters. In our compensation case, threshold 5 with biased inputs passes the test on mean time in system, although utilization still rejects it.
- The Blueprint is fixed. A wrong rule written into it may be hard to remove later (our inference).

**Choices we would have to state.** No expert is available, so its "without review" version (weaker in its ablation, favours us). Same data as our builder. Scoring by outputs, or asking for our interface in the task description.

**Relation to our output-level arm.** They are close, but not the same:

| | Our output-level arm | SOCIA-EVO |
|---|---|---|
| Feedback | output-level results | same kind |
| Who finds the wrong rule | the agent, from the numbers | same |
| The numbers | subtrace-conditional tests with p-values and importance shares | plain error metrics |
| Parameters | input models fitted directly; rules change only if the agent edits them | a calibrator tunes all listed parameters, which could include the threshold |
| Memory | the collector's log | scored fixes |
| Data | may not reconstruct the logic from the event log | any data it is given |

We may say that the output-level arm uses the same kind of feedback as G-Sim and SOCIA-EVO. We may not say that it is SOCIA-EVO, or that we beat SOCIA-EVO, unless we run it.

Sources: the full paper and the README; the code itself was not run or read in detail.

## The other three closest methods

### Simthesizer (Kim et al., 2026)

**What it does.** A coding agent writes a specification, maps it to simulator components and extends the simulator. The simulator is then compared with the real system on the same workload, using internal signals such as queue length and utilization, to find the modelling decisions responsible. A report leads to the next revision.

**Why it doesn't fit.**
- **It extends an existing simulator.** The agent adds features to the authors' own LLM-serving simulator, which is half of the method (2.51% throughput error, against 6.03% when the same agent extends other simulators). P01 starts from nothing, so that half would be dropped. This reason is not decisive: the paper says the agent's harness is not specific to its simulator, and it runs the harness on Vidur and LLMServingSim2.0 too.
- **The comparison isn't specified in the paper.** It says signals are "aligned" to identify decisions, without saying how. The released repository has a procedure and a tool, but the tool reads LLM-serving traces and would have to be rewritten.
- **No stopping rule that I found in the paper.**
- **Built for a different task:** adding a new feature to a working simulator, rather than finding errors in a description.
- **No treatment of randomness that I found.** It reports error percentages against a real run; it has no test that separates a wrong model from sampling variation.

**What it would have shown:** whether free-run comparison of internal signals is enough to find a wrong rule. This is the closest method to ours in purpose.

Sources: full paper; released `sim-validation/SKILL.md`, `trace-guided.md`, `validation.md`.

### G-Sim (Holt et al., ICML 2025)

**What it does.** One LLM writes a simulator; its numbers are fitted to data (simulation-based inference or a genetic algorithm); the LLM sees the validation Wasserstein distance and the error of each state dimension, and rewrites the code, for up to 5 rounds.

**Why it doesn't fit.**
- **Fixed time steps.** Every experiment advances one step at a time, such as one day, with no event list or event times. The paper mentions event-driven versions in one sentence but shows none.
- **Its simulators have no individual decisions to check.** We could score only outputs. Asking for our event interface would be our addition.
- **Its feedback is aggregate:** errors per state dimension, without saying which rule is wrong.
- **The released code scores candidates against the true simulator**, which a real user doesn't have. The paper's text describes held-out data.
- **It searches for a structure and fits its numbers.** It does not check a given description, so a wrong rule can be hidden by moving another number. The authors call this structural identifiability and leave it open.

It is stochastic and changes the structure, not only the parameters.

Sources: paper (main text, appendices B.2, C.3, E, H, I.3–I.4, Tables 2 and 5); released main loop, prompts, hospital loss and fitting code.

### WorldCoder (Tang et al., NeurIPS 2024; not in the reading list)

**What it does.** An LLM writes a Python world model from recorded transitions. Each transition is checked from its recorded previous state. A failing one is shown to the LLM with the wrong prediction and a few correct ones, and the LLM is asked which part of the code is wrong. It repeats until all transitions are explained.

**Why it doesn't fit.**
- **Deterministic, discrete, symbolic states only** (its stated limits). P01 is stochastic and in continuous time.
- **It needs a step that can be replayed.** For P01 that requires fixing the input traces and hot-starting with remaining service times, which is our contribution.
- **No input models:** it has no counterpart to the stochastic stage.
- **It learns from transitions alone**, without a system description to correct.

**It must be cited.** Checking one step from the recorded state and feeding failures to an LLM is not new. What is ours: making a stochastic, continuous-time simulator replayable in this way; computing which named component is wrong, with its decision table; and the order logic, then input models, then certification.

Sources: section 2.5 and refinement prompt F.3 read directly; sections 2 and 5 read by a fetch agent.

## Methods that write a simulator but don't correct it with real data

| Method | What it does | Why it doesn't fit |
|---|---|---|
| **DEVS-GEN** (Chen et al., 2026) | Plans and writes a DEVS simulator in one pass; its benchmark checks event traces against rules | No correction loop. The rules come from the specification, so a simulator that follows a wrong specification passes. |
| **Krämer & Heger** (2026) | Five agents elicit requirements, plan, write SimPy code, review it and test it | Review and tests compare with the stated requirements, which contain the error. No real data. |
| **SimLLM** (Chen et al., 2026) | Fine-tunes code models on queueing templates | A training method. An LLM judge scores agreement with the instruction, which contains the error. |
| **Digital Twin Builder** (Dziuba et al., 2026) | Agents elicit requirements, design a database and write a PyChrono simulation | Physics simulation, not queueing. Judged against requirements. Real streams adapt its anomaly detector, not the simulator code. |
| **Sketch2DES** (Monks et al., 2026) | Turns a diagram into checked JSON, then into a Ciw model by fixed software | The LLM never writes logic. |
| **FactoryFlow** (Lekshmi P, 2026) | LLM connects pre-validated components; parameters are fitted from sensor data | The LLM writes structure, not rules. Data updates parameters only. |
| **Chotaliya et al.** (2025) | Fine-tuned LLM fills a representation for a predefined engine | The LLM never writes logic. No real data. |

Digital Twin Builder and Krämer & Heger both have an agent that gathers requirements from the user, so our collector is not a new role.

## Methods that evaluate or calibrate

| Method | What it does | Why it doesn't fit |
|---|---|---|
| **SimBench** (Wang et al., 2024) | Benchmark for PyChrono scripts with an LLM judge | A benchmark, not a repair method. Its two stronger judges need correct reference code. |
| **Fachada et al.** (2026) | Tests LLM-written agent-based models against a reference simulator | One-shot generation with no feedback, and it needs a correct reference simulator. Useful as an output test only. |
| **Omote** (2026) | Benchmark of LLM-written pharmacokinetic code against a reference solution | Deterministic, needs the reference, no feedback. |
| **Gómez-Guillén et al.** (2026) | An LLM proposes parameter values from residuals | The model structure is fixed, so a wrong rule can't be corrected. |
| **Xia et al.** (2024) | LLM agents choose settings for a given simulation to reach a goal | Operates an existing simulator; no correction against data. |

## The rest of the reading list

These 45 papers are not methods for building or repairing a simulator with an agent. Judged from the notes.

| Group | Papers | Why not |
|---|---|---|
| Learned or LLM world models | aghabozorgi2026wimle, chen2026worldsync, chuang2026proxystate, deshpande2026mdlmworld, hansen2026hallucination, liu2026envsimbench | The model itself is the simulator; there is no code to repair |
| LLMs as people or users | fan2026syndigits, park2023genagents, seshadri2026lostinsim, toubia2025twin2k, wang2026serviceops, wang2026substitutability, yao2025taubench, zhang2025missingdist | They simulate human behaviour, not a service system's rules |
| LLM-serving systems and workloads | agrawal2024vidur, bai2026tokencost, chang2026agentsysbench, cho2026llmservingsim2, dai2025throughput, elhaimeur2026latency, feng2026frontier, lamagna2026traffic, luo2026agentix, nie2026queueingkv, rajib2026agentservesim, wagenlander2026scepsy, wang2026maestro, yuan2026agenticworkload | Hand-built simulators, scheduling methods or measurement studies |
| Other digital twins and validation | chen2026continualdt, laudy2026dtcf, zou2026graphical | Learned surrogates or a validation framework without agent-written code |
| Multi-agent LLM systems | cemri2025mast, chen2026matu, jiang2026discouq, lin2026costpar | About how agents fail or cooperate |
| Statistics, optimization, testbeds | abaskohi2026unpredictabench, benavoli2017timeforachange, eckman2023simopt, huang2025orlm | Tools or benchmarks for other tasks |
| Surveys | da2025sim2real, feldkamp2026aims, gao2023abmsurvey, liu2025aisimdt, thelen2023dt2, wang2026gen2sim | No method to run |

## Not covered

- **Four papers not fetched:** straka2026extendsim (possibly relevant), choi2026llmasenv, icml2026validationgap, lin2026posteriorcal.
- **Work outside the reading list**, apart from WorldCoder and SOCIA-EVO. No wider search has been done.
- **Reading depth.** In full: SOCIA-EVO, Simthesizer, Krämer & Heger, Digital Twin Builder. Main text: G-Sim, DEVS-GEN. Parts: WorldCoder, SimBench, Gómez-Guillén et al., Fachada et al., SimLLM, Sketch2DES, FactoryFlow, Chotaliya et al. Notes only: Omote, Xia et al. (abstract checked) and the 45 papers above.

## What we compare against instead

Versions of our own pipeline, labelled as ours and not as anyone else's method. These are proposals.

| Arm | What the collector gets | What it shows |
|---|---|---|
| No feedback | nothing | What happens when nobody checks the simulator |
| Output-level only | stage 2 results | What output-level tests alone can do |
| Step replay without attribution | failing steps only | What naming the component adds |
| Full method | stage 1 and stage 2 | – |

Reviewers may still ask for an external method. The options are to run SOCIA-EVO, starting with one pilot, or to explain the differences above.
