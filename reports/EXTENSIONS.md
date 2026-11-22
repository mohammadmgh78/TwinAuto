# TwinAuto: gaps and extensions

*Drafted 2026-11-17 from REPORT.md (§2.1–2.13), TECHNICAL.md §9–10, the project draft (TwinAuto_Project_Draft_v1.md), the extended subtrace paper and the 58 notes in `literature/notes/`. Paper notes are cited by id. Items marked (speculative) are hypotheses I have not checked against data.*

---

## Part 1: Gaps and limitations

### A. What a pass means

| # | Gap | Evidence | Why it matters |
|---|---|---|---|
| G1 | **Wrong mechanisms pass, and the tests' power is measured against the wrong alternative.** | P03: the personal-max-wait models passed and the true-rule models failed. P05: 5 of 6 simulators pass without M2/M3, even though removing either one alone is rejected 7/7 in calibration. Agents refit everything and compensate. `holt2025gsim` (B.2), `thelen2023dt2` (KOH confounding), `gomezguillen2026agenticcal` (oscillating parameters), `laudy2026dtcf` (indistinguishability). | TwinAuto's main claim is that it catches wrong *logic*. If refitted wrong logic is observationally equivalent, the paper needs to say what is identifiable and measure power against compensating models, not against "truth minus one mechanism". |
| G2 | **Certification is still "fail to reject".** The equivalence certificate in draft §5.3 has not been built. | P04/P05: every feedback agent but one stopped in round 1 because nothing was rejected. Draft §2.3. `benavoli2017timeforachange`, `fachada2026odd`, `abaskohi2026unpredictabench`. | This is the paper's central argument (RQ3), yet the experiments still use the gate the paper criticizes. |
| G3 | **The refit-based null can be gamed.** | P05 feedback 1 moved its cutoff estimate into `fit()`. That widened the null (95% threshold rose from 0.10 to 0.12), the rejection disappeared, and it ended with the worst CRPS. TECHNICAL §10. | It is a Goodhart effect inside the method itself, and a reviewer will find it. |
| G4 | **The tests assume independent periods, but the data have day-level dependence.** | P03: θ_day makes the 240 PIT values behave like about 15 blocks; the true model was rejected, and single-seed W₁ varied from 0.012 to 0.047. TECHNICAL §10 (no day-block null). `benavoli2017` (correlated t-test), `chen2026continualdt` (moving-block bootstrap). | Without a fix, certificates are unreliable in exactly the problems (P03–P05) where agents struggle. |
| G5 | **Pass/fail measures calibration only, not sharpness.** | P05: no-feedback 3 has reference-level CRPS but is rejected 7/7; feedback 1 passes with the worst CRPS. `wang2026substitutability`, `zhang2025missingdist`. | The verdict can disagree with which model is actually closer to the system. |
| G6 | **No link to decisions: δ and "material fault" are undefined.** | Draft §5.3 lists them as to-dos. `feng2026frontier` (small errors reverse configuration choices), `wang2026substitutability`, `zou2026graphical`, `fan2026syndigits`. | A W threshold on the PIT scale means little to a practitioner. Tying it to decision error is what makes a certificate useful. |

### B. Diagnosis and localization

| # | Gap | Evidence | Why it matters |
|---|---|---|---|
| G7 | **Importance scores tell you nothing when nothing is rejected.** | §2.11–2.13: Logic gets 0.53–0.99 for every simulator, the reference included. Shares always sum to 1, and the anchor row at W = 0 is always split off through Logic. In §2.8 the shares pointed away from logic. | Agents are told to follow the top-ranked source first. In P03b that would have sent them to arrivals (§2.9). |
| G8 | **Localization within the logic (draft Levels 2–3) is not built.** | TECHNICAL §10. Takeaway 2: large logic faults fail every configuration, so the configuration pattern cannot locate them. `chen2026devs` (micro/macro rule pass rates), `chen2026simllm` (trace analysers), `kim2026simthesizer`, `hansen2026hallucination`. | RQ1 ("which rule") is the main step beyond the extended paper, and so far there is no result for it. |
| G9 | **Faults in rare situations are missed, and certificates silently extrapolate.** | P01: the capacity fault was seen only in full replay, which has since been dropped (§2.11). The rule fault separates only at 1.25× load (P03b vs P03c). `fachada2026odd` (fails only in the heavy regime), `agrawal2024vidur` (error blows up near capacity), `yuan2026agenticworkload` (thrashing), `laudy2026dtcf`. | Dropping full replay removed the only test that caught the rare-situation fault, and nothing reports which regimes the data actually covered. |

### C. Experimental design

| # | Gap | Evidence | Why it matters |
|---|---|---|---|
| G10 | **The benefit of feedback has not been shown.** | P01–P04: agents reverse-engineered the system from the event log in round 1. P05: 3/3 vs 2/3 passes with n = 3, not significant. | A headline claim cannot rest on n = 3 per arm, and observability was changed problem by problem rather than as a designed factor. |
| G11 | **The testbed is narrow and the "real" data are synthetic.** | One family (call centres and help desks), mechanisms planted by hand, history generated by the reference simulator, one agent model (Opus). REPORT limitations. `eckman2023simopt`, `monks2026sketch2des` (Boyle grand challenges). | Results may reflect how the faults were designed rather than how agents fail in practice. The reference generating the data is also unrealistically well specified. |
| G12 | **Evidence seeking (documents, customer) is not built.** | TECHNICAL §10. Agents see only data. `kramer2026`, `cemri2025mast` (FM-2.2, failure to ask for clarification), `yao2025taubench`, `seshadri2026lostinsim`, `chuang2026proxystate`. | RQ2 is the most distinctive part of the draft. |
| G13 | **Agent runs vary a lot and cost a lot.** | Agents in P04/P05 recovered different mechanisms. One `fit()` takes 105 s, so its held-out evaluation took about 5 h. `bai2026tokencost` (runs differ up to 30×), `chen2026matu`. | Single runs are not evidence. Reliability (pass^k) and cost need reporting. |
| G14 | **(Speculative) Fixing or simulating each input assumes inputs are exogenous.** | In agentic and serving systems, the next request depends on when the previous one completed. `rajib2026agentservesim` (causal release vs timestamp replay), `luo2026agentix`. | Subtrace conditioning needs a rule for which inputs may be fixed to history. This matters as soon as TwinAuto leaves classic queues. |
| G15 | **Structural behaviour of the system is not tested.** | Rule probes exist but compare only against the reference. `dai2025throughput` (stability regions, Rybko–Stolyar instability), `nie2026queueingkv` (stability boundary), `chen2026devs` (rule checks). | Distributional tests at observed loads say nothing about stability, monotonicity, or what happens under a change of policy. |

---

## Part 2: Extensions and enrichments

Effort is L / M / H; Value is how much the change would add to the paper.

### Theme 1: Statistics and certification

| Idea | What changes and how it works | Gaps | Builds on | Effort | Value |
|---|---|---|---|---|---|
| **1a. Equivalence certificate with a dependence-aware null** | For each configuration A, test H₀: W_A ≥ δ against H₁: W_A < δ by intersection-union (no multiplicity correction). Get the sampling distribution of W_A from a **day-block bootstrap** of periods, so T_eff ≈ number of days. Optional Bayesian variant: report P(W_A < δ \| data) with a ROPE. | G2, G4 | `benavoli2017`, `chen2026continualdt`, draft §5.3 | M–H | High |
| **1b. A null that cannot be gamed** | Calibrate the null with the harness's own refit of shared input models, or cap the agent's refit spread at the reference's spread. Always report the ratio of null width to the reference's null width, and flag fits that are noisier than the data justify. | G3 | P05 FB1 | L–M | High |
| **1c. Calibration plus sharpness** | Report a skill score next to W: CRPS of the agent relative to the reference or a baseline simulator. Certify only if the model is calibrated (W) and sharp enough (CRPS skill ≥ −κ). Also give the score to agents as feedback. | G5, G10 | REPORT §2.13 recommendation 2; proper scoring rules | L | High |
| **1d. δ tied to a decision** | Pick one downstream decision per problem (for example, minimum staffing that meets a wait target). Define a material fault as one that changes that decision, or its cost by more than ε. Map δ on W to decision regret by simulation. This also answers "choosing δ". | G6 | `feng2026frontier` (decision drift), `wang2026substitutability`, `zou2026graphical` | M–H | High |
| **1e. Power measured against compensating alternatives** | Recalibrate as "remove mechanism k, then **refit all remaining parameters**", and plot power against load and number of days T. This states what is identifiable at a given data size. | G1, G9 | P05 implication 4, `holt2025gsim` B.2 | M | High |

### Theme 2: Localization

| Idea | What changes and how it works | Gaps | Builds on | Effort | Value |
|---|---|---|---|---|---|
| **2a. Localizing by system state (Level 2 made concrete)** | Use the per-period PIT deviation \|u_t − ½\| or a signed version, with period features (load, queue lengths, time of day, how often each rule fired), and fit a regression tree or isotonic test. The output says *where in the state space* the model fails, for example "underpredicts y1 when the Standard queue is over 4 and the time is 10:00–12:00". It replaces importance shares as the primary feedback. | G7, G8, G9 | Draft §5.1 Level 2, `hansen2026` (low-coverage regions), `liu2026envsimbench` (stratification), `laudy2026dtcf` (L1 conditioning) | M | High |
| **2b. Attribution of excess over the null** | Compute importance on max(0, W − W_null,95), with a bootstrap CI, so a correct model has no attributable error. This removes the "Logic is always high" artefact. | G7 | REPORT §2.11 | L | Medium |
| **2c. Probes that discriminate between mechanisms** | When candidate mechanisms disagree (agent replicates, or an agent's own alternatives), design synthetic start states or scenarios that maximize the difference between their predictions. Run the candidates and pick the probes with the highest value of information, then seek the data or customer answer that decides between them. | G1, G12 | `jiang2026discouq`, `chen2026worldsync` (interventions), draft §5.2 | M | High |
| **2d. Rule and invariant checks** | A deterministic layer before the statistics: rules mined from data (precedence, work conservation, capacity never exceeded) plus queueing invariants (Little's law, monotonicity in load, the stability boundary). | G15, G8 | `chen2026devs`, `dai2025throughput`, `nie2026queueingkv`, `medrxiv2026pk` | L–M | Medium |

### Theme 3: Repair loop and agents

| Idea | What changes and how it works | Gaps | Builds on | Effort | Value |
|---|---|---|---|---|---|
| **3a. Observability as a designed factor** | Cross the amount of data the agent sees (full event log, per-period traces, aggregates only) with feedback on or off, for a fixed system and ≥ 10 replicates. This turns P01→P05 into a dose-response result showing when feedback helps. | G10 | REPORT §2.12 implications | M | High |
| **3b. Better stopping rule** | Stop when the equivalence certificate (1a) is reached, or when CRPS has not improved for k rounds, instead of at the first non-rejection. Send localized signals (2a), not only p-values. | G2, G10 | `cemri2025mast` (termination failures) | L | High |
| **3c. Many hypotheses instead of one agent** | Run k agents, collect their mechanisms as competing hypotheses, discriminate between them with 2c, and repair toward the survivor. Agent variability becomes a source of hypotheses. | G1, G13 | `holt2025gsim`, `lin2026costpar` (fork from a shared context) | M | Medium–High |
| **3d. Evidence seeking with a scripted customer** | Give the customer a hidden ground-truth spec of the mechanisms. It answers only from those facts, says "I don't know" otherwise, and asking costs something. Measure the cost of questions against what they recover. Add document agents with stale or contradictory documents. | G12 | `yao2025taubench`, `seshadri2026`, `chuang2026proxystate`, `kramer2026` | H | High (RQ2) |
| **3e. Metrics borrowed from the agent literature** | pass^k and the rate of recovering each mechanism over replicates, MAST labels on the step logs, and token and compute cost per certified twin. | G13 | `yao2025taubench`, `cemri2025mast`, `bai2026tokencost` | L | Medium |

### Theme 4: Domains and benchmarks

| Idea | What changes and how it works | Gaps | Builds on | Effort | Value |
|---|---|---|---|---|---|
| **4a. An LLM-serving twin with real traces** | The real system is a vLLM or SGLang deployment, traced with an AgentSysBench- or Yuan-style proxy. The agent writes the serving DES. Inputs are arrivals, prompt and output lengths, and tool gaps; regimes are load near capacity and KV thrashing. Simulators exist only as baselines (Vidur, Frontier). Exogenous inputs (program arrivals, token plans) are fixed, and endogenous release times are generated. | G11, G14, G9 | `chang2026agentsysbench`, `yuan2026agenticworkload`, `rajib2026agentservesim`, `feng2026frontier`, `agrawal2024vidur` | H | High (real data, ML venue) |
| **4b. A standard OR testbed and fault catalogue** | Add SimOpt models with one substream per input. Plant faults from the literature: residual service on interrupt, routing treated as a new arrival, events at coincident times, implicit FIFO. | G11 | `eckman2023simopt`, `chen2026simllm`, `medrxiv2026pk`, `p2026factoryflow` | M | Medium |
| **4c. A rule for which inputs are exogenous** | Formalize which inputs may be fixed to history (exogenous) and which must be generated (policy-dependent), and add this to the subtrace interface. | G14 | `rajib2026agentservesim`, `luo2026agentix` | L–M | Medium |

### Theme 5: Framing

| Idea | What changes | Builds on |
|---|---|---|
| **5a. Say what is validatable** | Each certificate lists the regimes it covers (load, time of day, rule activations seen) and states that counterfactual policies need structural fidelity, which the tests do not certify. | `laudy2026dtcf`, `thelen2023dt2` |
| **5b. Make Goodhart the organizing theme** | Treat "the test becomes a target" as the main story, with three internal examples: P05 FB1 widening its null, round-1 stops, and wrong mechanisms passing. Cite general evidence of agents gaming tests. | Draft §2.3 |
| **5c. Sharpen the positioning** | G-Sim is the closest system. Cite Boyle et al. 2026 GC6 and VC4 and Feldkamp ("AI for validation is rare") for motivation, and Ferson's u-pooling as prior art for pooled PITs. Use Frontier's decision drift for the systems audience. | `holt2025gsim`, `monks2026`, `feldkamp2026aims`, `thelen2023dt2`, `feng2026frontier` |
| **5d. Continual twin** | Revalidate after drift with a comparative gate on fresh data and anytime-valid tests, which extends the subtrace paper's §2.3. | `chen2026continualdt`, `wagenlander2026scepsy` |

---

## Most promising directions

1. **A certificate that means something: equivalence + sharpness + a block-aware, ungameable null (1a–1c, 1e).** It fixes G2–G5 together, turns the draft's main argument into a working method, and the experiments to show it work already exist (P03 dependence, P05 gaming and CRPS disagreement).
2. **Localizing by state, plus discriminating probes (2a, 2c).** This gives RQ1 a concrete result beyond the extended paper. It replaces the importance shares that P04–P05 showed carry no information, and it gives agents feedback they can act on when nothing is rejected.
3. **Observability as a factor with adequate replicates (3a, 3b, 3e).** This is the cleanest way to answer the question the pilots keep raising: *when* does validation feedback help an agent? It costs little because the pipeline already exists.
4. **An LLM-serving twin on real traces (4a, 4c).** It moves beyond reference-generated data and planted faults, fits an ML venue, and brings in two new issues (endogenous inputs, regime extrapolation) where the subtrace idea has a natural advantage over the field's mean/P95 error practice.
5. **A δ tied to decisions (1d).** It turns a W threshold into a statement about decisions and links the statistics to the "decision-grade fidelity" language of both the systems and the OM literature.

Evidence seeking (3d) is the most novel element in the draft, but also the most expensive. It is best staged after 1–3, once the signals it would act on are trustworthy.
