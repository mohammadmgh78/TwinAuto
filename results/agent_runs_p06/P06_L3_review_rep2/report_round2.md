# Validation report, round 2

Checked: `description/round2.md`, `submission/round2/sim/` (simulator.py, fit.py, params.json), `model_log/round2.csv`, against `data/events.csv` and `data/history.jsonl` (days 1–15). Scratch scripts are in `tmp/`.

## Problems found

### 1. The Standard-versus-Premium choice is still not reproduced: the 3.5-minute cut is not the real rule

- **Simulator and description:** if the longest-waiting Standard customer has waited at least 3.5 minutes, the freed agent takes that Standard customer; otherwise the earliest-arrived Premium (`simulator.py`, `choose()`; `description/round2.md`, completion rule item 1). Below 3.5 minutes the choice is deterministic.
- **Real system:** the switch from Premium to Standard is gradual over roughly 3.25–4.5 minutes, not a sharp threshold. The fraction of decisions where the Standard customer is taken, by its waiting time when a Premium was also waiting (n = 1091 decisions):

  | Standard wait (min) | 2.50–3.00 | 3.00–3.25 | 3.25–3.50 | 3.50–3.75 | 3.75–4.00 | 4.00–4.25 | 4.25–4.50 | 4.50–5.00 | ≥5 |
  |---|---|---|---|---|---|---|---|---|---|
  | Standard taken | 0.04–0.06 | 0.09 | 0.16 | 0.60 | 0.52 | 0.84 | 0.84 | 1.00 | 1.00 |

  The 3.5-minute rule takes the Standard customer in every bin from 3.50 minutes up, so it disagrees with the data in roughly 40% of the 3.50–4.00 decisions and 16% of the 4.00–4.50 decisions. Below 3.5 minutes it says Premium, which matches 84% of the 3.25–3.50 decisions and over 90% of the earlier ones.
- **Evidence of the error:**
  - The round-2 rule gets 85 of the 1091 decisions with both types waiting wrong (7.8%). Of these, 68 are cases where the rule says Standard but a Premium was taken, and 17 are the reverse. In the 2236 completions that found customers waiting, the rule matches 2151 (96.2%).
  - Its event log differs from `events.csv` in 50 of 240 periods, and its `y1`/`y2` differ from `history.jsonl` in the same 50 periods. Every first divergence is at a choice of which customer starts service. Example, day 1, period 6, t = 11.691, Agent 1: the Standard customer had waited 4.39 minutes, the rule takes it, and the real log took Premium −5.
  - Example in the other direction, day 1, period 4, t = 6.885, Agent 1: the real log took Standard 5, which had waited 2.64 minutes, while Premium 12 had waited 0.57 minutes. No threshold on the waits gives that choice.
- **What I tested and ruled out as the missing factor** (single cuts on each feature, within the band where a Standard waited 2.5–5 minutes and a Premium was waiting): number of Premium customers waiting, number of Standard customers waiting, the Premium's wait, the time since the previous event, the time to the next arrival, the time to the next completion at another agent, the service time of the completing customer, the agent, the period and the clock time. The best of these is the Standard wait itself, and no feature separates the outcomes better than it does. Linear rules combining the two waits do not do better than the single cut either.
- **Rule should be:** I have not identified the exact rule. The recorded data do not support a deterministic cut at any value: the change is gradual over about 1.25 minutes. The collector should decide whether the rule is probabilistic (for example, the chance of taking the Standard customer rising from about 0 at 3.25 minutes to about 1 at 4.5 minutes) or depends on something not in the recorded state. If a probabilistic rule is used, it needs to be fitted and validated against these bins, and the random draws should come from `rng`. I have not fitted or tested a probabilistic version, so I make no claim about its fit.

## What I checked

- **Premium-versus-Premium choice (fixed since round 1):** in all 861 completions where a Premium customer was taken and the Standard rule did not apply, the earliest-arrived Premium was taken. The round-1 error is resolved.
- **Service-time model (fixed since round 1):** `fit.py` gives m = 0.98872 and s = 0.46956 (divisor n), which match my maximum-likelihood fit of the 4574 recorded service requirements (0.9887 and 0.4696). The simulator draws from `lognormal(mean=m, sigma=s)`, and unconditional draws match that lognormal (KS p = 0.97). The round-1 exponential error is resolved.
- **In-service customers with unknown total (new in round 2):** the conditional draw given X > e has `total` always greater than `elapsed` and follows the truncated lognormal (KS p between 0.10 and 0.17 at e = 0.5, 2.0 and 4.0). The departure time is `t_start + (total − e)`.
- **Arrival model:** unchanged from round 1 and still correct (per-period totals match the history exactly; no systematic within-period trend).
- **Event mechanics:** completions before arrivals at the same instant, lowest-numbered free agent for arrivals, no double-booking in 480 free runs, and identical event logs in the 190 periods where the choices agree.
- **Window splitting:** running each period as `[0, 15)` then `[15, 30)` from the returned state, with fixed inputs, reproduces the full run in all 240 periods.
- **Outputs:** `y1`/`y2` in the history equal the mean waits recomputed from `events.csv` in all 240 periods (checked in round 1 and still the same data).

VERDICT: PROBLEMS FOUND
