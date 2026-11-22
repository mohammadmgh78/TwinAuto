# Extension of subtrace-conditional validation

Workspace for extending the subtrace-conditional (SC) validation method itself. The direction is not chosen yet.

## The method as it stands

Sources: the arXiv paper (Ghasemloo, Eckman, Li, 2607.17088, `Subtrace conditional validationi.pdf`), the extended WSC2026 version (`WSC2026_Trace_Driven_Validation.pdf`), and the notebooks in `external/Subtrace_Conditional/`.

**Setting.** A system runs over periods t = 1..T. At the start of each period we see the state/action ξ_t. The period is driven by random primitives ζ_t = (ζ_t1, ..., ζ_tS), one stream per input process (arrivals, service at each station, ...). The output is Y_t = H(ξ_t, ζ_t). From history we observe (ξ_t, the trace z_t, y_t), one realization per period.

**Core idea.** Between marginal validation (simulate every input; Rhodes-Leader & Nelson 2023) and trace-driven validation (replay every input; Kleijnen et al. 1998), fix a *subset* A of input processes to their historical trace and simulate the rest from the fitted models. This gives a family of 2^S subtrace-conditional output distributions:

  F_{t,A}(y) = P(Y_t ≤ y | ξ_t, ζ_{t,A} = z_{t,A}).

**Test per configuration A.**
1. Hot-start from ξ_t, run R replications with A fixed and A^c simulated, giving an ecdf F̂_{t,A}.
2. PIT the observed output: U_{t,A} = F̂_{t,A}(y_t). Under a correct model these are i.i.d. U(0,1), so the T periods can be pooled despite different states.
3. Statistic W_A = W1(empirical U, U(0,1)), closed form in 1-D. p-value by Monte Carlo or bootstrap.
4. Multiplicity across 2^S − 1 configurations (full replay excluded): Bonferroni or Holm.

Marginal validation is the special case A = ∅. The main example is error cancellation: an M/M/1 model with λ̂ = 1.5, μ̂ = 2.5 against true λ = 1, μ = 2 passes at A = ∅ (p = 0.76) but fails when either arrivals or services are replayed.

**Attribution.** Encode each configuration as z_A ∈ {0,1}^S (1 = replayed). Bootstrap the R replications to get B copies of W_A per configuration at no extra simulation cost. Then regress W on z, using ANOVA/response grid plots, stepwise selection, or regression-tree importance (RSS reduction per factor). Fractional factorials are used when 2^S is too large.

**Added in the WSC2026 version.**
- **Multivariate outputs** via the Rosenblatt transform (fixed ordering, KDE conditionals) and W against U([0,1]^K) (Halton points + assignment).
- **Practical significance**: a Wasserstein ball of radius ε around F_{t,A} gives a PIT interval per period. The test asks whether any choice of PITs inside the intervals is uniform (W_A^ε ≤ c_α). Type I error ≤ α under H0: W(F_true, F_sim) ≤ ε. There is also a location-shift / DerSimonian–Laird variant (`practical_significance_tutorial.ipynb`).
- **Logic.** (i) A full-trace replay check: the share of periods with |y_t − ỹ_t| > ε_k must be ≤ γ_k. (ii) Logic as one extra binary factor, with an anchor row (all replayed + real logic, W = 0) in the attribution tree.
- Holm correction made explicit.

**Assumptions and open edges named in the papers.**
- H correct (arXiv version), or logic treated as a single binary factor (WSC version).
- Periods are conditionally independent given ξ_t.
- Input processes are separable streams, and "fix A" is well defined. The *Remark*: if simulated A^c generates more entities than history, extra A-primitives must be generated, so the conditioning event is only approximate.
- Continuous outputs (ties are handled in the engine by a randomized PIT).
- Rosenblatt ordering is fixed in advance (`rosenblatt_ordering_misspecification.ipynb` studies sensitivity).
- Future work listed: multivariate outputs (now done), **censored traces** (started in `censored_subtrace_queue_experiment.ipynb`, M/M/1+M with censored patience), sequential tests on streaming data (§2.3, SPRT only mentioned).

## How TwinAuto uses it

`engine/` implements the method (runner, stats, joint, attribution, logic, uncertainty) to validate agent-written simulators. Gaps found in the pilots are listed in `reports/EXTENSIONS.md` (G1–G15). The most relevant ones for extending SC itself:
- G4: day-level dependence breaks the i.i.d. PIT assumption.
- G7/G8: attribution shares are uninformative when nothing is rejected, and there is no localization inside the logic.
- G14: inputs that are endogenous (policy-dependent) cannot be fixed to history.
- G1/G3: refitted wrong models compensate, and the refit-based null can be widened.

## Extension direction

The methodology for the paper (deterministic then stochastic evaluation, with the figure plan) is in [methodology.md](methodology.md). Real P01 figures are in [results_p01.md](results_p01.md). The first draft of the paper report (introduction, methodology, experiments) is [report_draft.md](report_draft.md).

_To be decided with the user._ Candidate under discussion: localizing which logic component is wrong by token replay (hot-start the model before every real event and compare the step), in [token_replay.md](token_replay.md), with a computed example from [token_replay_example.py](token_replay_example.py).
