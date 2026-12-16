# P08 (call centre where customers hang up): stored problem set, the reference case

This problem set shows what the method is meant to show. The two approaches tie on the output tests (held-out
rejections 0, 0, 1, 0 of 32), but they differ on the true model. Our framework recovered the exact history-dependent
rule in both runs, with logic mismatches 0 and judge scores 10 and 9.5. LLM review replaced it with a random rule, with
about 170 held-out mismatches and judge scores 8 and 7.5.

| What | Where |
|---|---|
| Problem: truth, history generator (seed 2031), data | `problems/P08_hangup/` |
| Method code: harness simulator and fit, test, runner, experiment driver, prompts, agent CLAUDE.md files, figures, judge | `experiments/method_p08/` |
| Design and the checks before any agent | `results/agent_runs_p08/README.md` |
| Results, how the runs went, judge section | `results/agent_runs_p08/summary.md` |
| Tokens, cost, time and accuracy for every step | `results/agent_runs_p08/results.md`, `results.csv`, `usage_*.csv`, `ledger.jsonl` |
| Every round of every run: models, reports, transcripts, replies, steps in order | `results/agent_runs_p08/P08_L1_*/` |
| LLM judge (blind, out of 10) | `results/agent_runs_p08/judge/` |
| Figures F1–F7 | `results/agent_runs_p08/figures/` |
| Test harness folder as used, with every report | `results/agent_runs_p08/archive/P08_test.zip` |
| Agents' workspaces at the end of each run (collector, builder, reviewer, free-run outputs) | `results/agent_runs_p08/archive/P08_L1_*.zip` |
| Judges' working folders | `results/agent_runs_p08/archive/P08_judge.zip` |

The originals of the archived folders are in `C:/TwinAutoRuns/P08_*`. All agents ran on Haiku 5.5, between 2026-11-25
and 2026-11-26. The four runs cost $2.79 and the judging $0.24 (two attempts).
