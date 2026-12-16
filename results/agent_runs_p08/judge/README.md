# LLM judge scores of the final P08 models (no new runs)

**What:** each final model (`simulator.py`, `fit.py`, `params.json` of the last round) scored out of 10 against the true
system by Haiku 5.5. Three judges per model, each in its own headless session and folder, with the same flags as the agents.

**Blind:** each judge saw only `truth.md` (the true logic and the true input models with their parameter values, written
from the harness simulator and `make_history.py`), `TASK.md` (the rubric) and one model under a code M1–M4
(`codes.json`). It saw nothing about which approach made the model, and no transcripts, reports or test results. No judge
read outside its folder (checked in the transcripts).

**Rubric (10 points):** arrivals 2, service 2, patience 2, routing 3, mechanics (event order at ties, agent choice,
carry-over, y1–y4) 1. For routing, 3 = the same rule; 2 = the right structure with a wrong constant or condition;
1 = a different mechanism that may match only on average; 0 = wrong.

| Run | Code | arrivals | service | patience | routing | mechanics | Total (3 judges) |
|---|---|---|---|---|---|---|---|
| A: our framework, run 1 | M1 | 2 | 2 | 2 | 3 | 1 | **10** (10, 10, 10) |
| A: our framework, run 2 | M3 | 2 | 2 | 2 | 3 | 0.5 | **9.5** (9.5, 9.5, 9.5) |
| B: LLM review, run 1 | M4 | 2 | 2 | 2 | 1 | 1 | **8** (8, 8, 8) |
| B: LLM review, run 2 | M2 | 2 | 2 | 2 | 1 | 0.5 | **7.5** (7.5, 7.5, 7.5) |

- The 0.5 lost on mechanics (A run 2, B run 2): hang-ups are handled before service completions at equal times
  (the truth handles completions first). The judges noted that exact ties almost never happen with continuous times.
- Routing for B: no hang-up memory. The 2-minute cutoff after a Standard hang-up is replaced by a random choice of the
  Standard customer: one fixed probability in run 1, probabilities by period and by the type served before in run 2.
- Judging cost $0.1186, 1.28 M tokens (input + output + cache), 10.0 min of judge time (run 6 at a time).
  Details per judge: `scores.csv` (with tokens, cost, time and reasons); transcripts `M*_j*_transcript.jsonl`.

**First attempt (`try1/`, not used):** my `truth.md` was unclear on two points. It did not say that y3/y4 count
customers who start at once, and it did not say that state times are relative to the period start. Some judges then
marked down correct code (A run 2 got 8.5 from two judges). I fixed the wording and reran all 12 judges ($0.12).

Code: `experiments/method_p08/judge_models.py`, figures `experiments/method_p08/make_judge_figures.py` -> `figures/F6_*`, `F7_*`.
