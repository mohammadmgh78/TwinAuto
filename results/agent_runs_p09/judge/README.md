# LLM judge scores of the final P09 models

Same method as P08 (`../../agent_runs_p08/judge/README.md`): Haiku 5.5, blind (codes M1–M4, `codes.json`), 3 judges
per model, the true specification in `truth.md` with interface conventions, the model's whole `sim/` folder.
Rubric (10 points): arrivals 2, service 3, Agent 3 rule 4, mechanics 1. Calibration on harness models before use:
true model 10, documents' model 6 (`../judge_calibration/`).

Result: all 12 judges gave 10/10 to all four models. Cost $0.1636, 1.61 M tokens, 17.2 min of judge time.

Directed runs (A2), judged later with the same files (codes M5, M6): 10/10 from all 6 judges. Total judging cost for all six models $0.2403.
