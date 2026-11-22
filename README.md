<p align="center">
  <img src="docs/banner.svg" alt="TwinAuto — validating digital twins written by AI coding agents" width="100%">
</p>

<p align="center">
  <a href="#"><img alt="Python" src="https://img.shields.io/badge/python-3.12-3776AB?logo=python&logoColor=white"></a>
  <a href="LICENSE"><img alt="License: MIT" src="https://img.shields.io/badge/license-MIT-green"></a>
  <a href="https://arxiv.org/abs/2607.17088"><img alt="arXiv" src="https://img.shields.io/badge/arXiv-2607.17088-b31b1b"></a>
  <img alt="Status" src="https://img.shields.io/badge/status-active%20research-6a4fd6">
  <img alt="Agents" src="https://img.shields.io/badge/agents-isolated%20headless%20runs-e8693a">
</p>

<p align="center">
  <b>Can we trust a simulator that an LLM agent wrote?</b><br>
  TwinAuto is a testing harness that tells a coding agent <i>whether</i> its digital twin is wrong,<br>
  <i>which component</i> is wrong, and <i>where in the state space</i> — then certifies the repair on unseen data.
</p>

---

## TL;DR

Coding agents can now write a discrete-event simulator of a real system (a call center, a help desk, a factory) from a description and some historical data. The hard part is knowing whether the result is **right**. Output-level statistical tests can pass a wrong model when errors cancel, and even when they fail they cannot say which rule in the code is broken.

TwinAuto separates the two sources of error and checks each with the right tool:

| Stage | What it tests | How | What the agent gets back |
|---|---|---|---|
| **1 · Step replay** | the *logic* (deterministic rules) | hot-start the simulator just before every real event and compare the single next step | which component disagrees, in which states, with examples |
| **2 · Subtrace-conditional tests** | the *input models* (stochastic parts) | fix a subset of inputs to their historical trace, simulate the rest, PIT + Wasserstein test with Holm correction | which input model is off, with W, p-values, attribution |
| **3 · Held-out certification** | the whole twin | both stages on days the agent never saw | pass / fail |

<p align="center">
  <img src="extension/figures_p01/F1_pipeline.png" alt="TwinAuto pipeline" width="92%">
</p>

## Highlights

> All numbers come from the P01 help-desk system in this repository; see [`extension/results_p01.md`](extension/results_p01.md) for every figure and how it was produced.

- **Exact localization.** Across **12 planted logic faults**, step replay attributes **100 %** of mismatches to the planted component, with **0 mismatches** for the correct simulator over 9,052 real events.
- **Catches what output tests miss.** For **4 of the 12** faults, *no* output-level test rejects at all (e.g. capacity 7 instead of 8, a balking customer still joining the queue).
- **Error cancellation exposed.** A simulator with a wrong Server-2 rule and input models tuned to compensate passes the main output test (Holm p = 0.98) and is blamed on the *service model* by output-level attribution; step replay finds all 892 wrong decisions on Server 2 and nothing else.
- **Faster, cheaper agent repair.** With real, isolated Claude agents fixing a wrong rule: **5/5** pass at round 2 with step-replay feedback vs **2/5** with output-level feedback only; median cost **$0.99 vs $1.48** per agent. All 10 final twins have 0 held-out mismatches.

<p align="center">
  <img src="extension/figures_p01/F5_localization_accuracy.png" alt="Localization accuracy over 12 planted faults" width="100%">
  <br><sub><b>Left:</b> step replay puts every mismatch on the planted component. <b>Right:</b> output-level attribution can only say “Logic”, and four faults are never detected.</sub>
</p>

<p align="center">
  <img src="extension/figures_p01/F7_repair_curves.png" alt="Agent repair curves" width="88%">
  <br><sub>Real builder agents repairing a wrong Server-2 threshold, with and without step-replay feedback.</sub>
</p>

## How it works

**Setting.** A system runs over periods *t = 1…T*. Each period starts in an observed state ξₜ and is driven by input processes (arrivals, service times, …). History records the state, each input's trace, the outputs, and (when available) an event log.

**Stage 1 — Step replay (logic).** For every real event, the agent's simulator is hot-started from the true state just before it, fed the true next input, and asked for one step. Any disagreement is a mismatch, tagged by the component that made the decision (admission, queue discipline, Server 1, Server 2, timing, bookkeeping). Because every step restarts from the truth, one wrong decision never contaminates the rest of the trace — the localization stays clean. For random decisions, a per-decision randomized PIT gives a calibrated test.

**Stage 2 — Subtrace-conditional validation (inputs).** Following [Ghasemloo, Eckman & Li (arXiv 2607.17088)](https://arxiv.org/abs/2607.17088), for every subset *A* of input processes we fix *A* to its historical trace and simulate the rest from the fitted models, giving 2ˢ conditional output distributions. Pooling PIT values over periods and measuring the W₁ (or joint W₂, via a Rosenblatt transform) distance to uniform yields a test per configuration; Holm corrects across configurations, and a regression tree on bootstrapped W values attributes the failure to an input. A refit-based null keeps false alarms calibrated when input models are estimated.

**Stage 3 — Certification.** Both stages are rerun on held-out days 16–30, which no agent ever sees, together with CRPS sharpness and rule probes.

**Agents.** Every builder agent runs as an isolated headless `claude -p` process in its own folder — no web, no MCP, no shared memory — and only sees the description, training data and the harness's feedback ([`engine/isolated_agent.py`](engine/isolated_agent.py), [`engine/agent_loop.py`](engine/agent_loop.py)).

## Repository layout

```text
TwinAuto/
├── engine/          Trusted validation engine (agents never see it)
│   ├── runner.py          hot-started replications per subtrace configuration
│   ├── stats.py           randomized rank PIT, W₁, Monte Carlo p-values, Holm
│   ├── joint.py           bivariate KDE + Rosenblatt PIT, W₂ to a Halton set
│   ├── uncertainty.py     refit-calibrated null for estimated input models
│   ├── attribution.py     bootstrapped W → regression-tree importance
│   ├── sharpness.py       CRPS, predictive SD, coverage
│   ├── env_validate.py    the validator that produces agent feedback
│   ├── env_evaluate.py    held-out certification + rule probes
│   └── isolated_agent.py / agent_loop.py   isolated multi-round agent runs
├── problems/        Test systems P01–P05 (reference simulators + 30-day histories)
├── experiments/     Agent environments, task templates, prompts, harnesses
│   └── method_p01_full/   step replay (token_replay.py) + agent experiment
├── extension/       Step-replay method, P01 experiments and figures
├── reports/         Running results report, gap analysis, figure scripts
├── results/         Calibration runs, planted-fault results, agent transcripts & evaluations
├── runs/P01_full/   Two-agent workspace (builder + test harness with step replay)
└── TECHNICAL.md     Full technical guide (module by module, end-to-end commands)
```

### Test systems

| Problem | System | Hidden from the agent |
|---|---|---|
| **P01** | 2-server help desk, overflow rule, capacity 8 | overflow rule and capacity |
| **P02** | 3-agent call center with priority and a waiting-time override | rule and service distribution |
| **P03 / P03b / P03c** | daily random promotion cutoff θ ~ U(3, 7), higher load in P03c | θ and its dependence on the queue |
| **P04** | + callbacks, a reserved agent, longer calls after long waits | four mechanisms |
| **P05** | + abandonment, a slow agent, a scheduled break; **no event log** | seven mechanisms |

## Quick start

```bash
git clone https://github.com/mohammadmgh78/TwinAuto.git
cd TwinAuto
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# Regenerate a problem's 30-day history from its reference simulator
python -I problems/P01_helpdesk/reference/make_history.py

# Reproduce the planted-fault experiments and figures (step replay + subtrace tests)
python -I extension/p01_experiments.py
python -I extension/make_figures_p01.py
```

Running live agents additionally needs the [Claude Code](https://claude.com/claude-code) CLI, logged in. The full end-to-end workflow — building agent folders, multi-round runs, held-out evaluation, sharpness and figures — is in [`TECHNICAL.md`](TECHNICAL.md).

## Documentation

| Document | Contents |
|---|---|
| [`TECHNICAL.md`](TECHNICAL.md) | Architecture, data interface, every engine module, reproduction commands |
| [`extension/methodology.md`](extension/methodology.md) | The two-stage method (deterministic, then stochastic evaluation) |
| [`extension/token_replay.md`](extension/token_replay.md) | Step replay in detail, with a worked example |
| [`extension/results_p01.md`](extension/results_p01.md) | P01 results: localization, attribution, agent repair, cost |
| [`reports/REPORT.md`](reports/REPORT.md) | Running results across pilots P01–P05 |
| [`reports/EXTENSIONS.md`](reports/EXTENSIONS.md) | Open gaps found in the pilots (G1–G15) |

## Status and limitations

This is active research toward a machine-learning conference submission. Honest caveats, also discussed in the reports:

- Agent experiments are small (5 agents per arm); the P01 round-2 difference is suggestive (one-sided Fisher p ≈ 0.08), not significant.
- Step replay assumes the event log is observable; P05 tests the setting without one.
- The stage-2 null ignores day-level dependence, which causes some false alarms on held-out days (gap G4).
- Next: agent runs on faults that output tests cannot detect, larger systems, and an equivalence certificate.

## Related work

- **Subtrace-conditional validation** — M. Ghasemloo, D. J. Eckman, Y. Li. *Subtrace-Conditional Validation of Simulation Models and Digital Twins.* [arXiv:2607.17088](https://arxiv.org/abs/2607.17088). Code: [mohammadmgh78/Subtrace_Conditional](https://github.com/mohammadmgh78/Subtrace_Conditional).

## Citation

```bibtex
@software{ghasemloo2026twinauto,
  author = {Ghasemloo, Mohammadmahdi},
  title  = {TwinAuto: Validating Agent-Written Digital Twins with Step Replay and Subtrace-Conditional Tests},
  year   = {2026},
  url    = {https://github.com/mohammadmgh78/TwinAuto}
}
```

## Author

**Mohammadmahdi Ghasemloo** — Industrial & Systems Engineering, Texas A&M University · [GitHub @mohammadmgh78](https://github.com/mohammadmgh78)

Released under the [MIT License](LICENSE).
