# Validation report, round 1

Scope: `description/round1.md`, `submission/round1/sim/` (`simulator.py`, `fit.py`, `params.json`), `model_log/round1.csv`, checked against `data/` (days 1–15). Scratch scripts are in `tmp/`. Nothing outside `tmp/` and `reports/` was changed.

## Problems found

### 1. Choice of the Standard customer when a Premium customer is also waiting (description, Logic, rule 1)

- **Simulator does:** at a departure, if the longest-waiting Standard customer has waited at least 5 minutes, it takes that Standard customer; otherwise it takes the longest-waiting Premium customer (rule 2).
- **Real system does:** the choice depends on the number of Standard customers waiting as well as on the wait of the longest-waiting one. The rule that reproduces every recorded choice is:
  - take the longest-waiting Standard customer if `w + 0.5 × n_S ≥ 5`, where `w` is its wait in minutes at the departure instant and `n_S` is the number of Standard customers waiting at that instant, including that customer; otherwise rule 2 applies as written.
- **Evidence:**
  - In the real log, 2,236 departures found a non-empty queue. The description's rule chooses a different customer from the real one in **257** of them (`tmp/check_rules_real.py`).
  - Among the 1,091 departures where both a Standard and a Premium customer were waiting, the real system took the longest-waiting Standard customer when its wait was as low as **2.56 min** (for example day 1, period 4, t = 6.885: Standard customer 5 waited 2.64 min and was taken ahead of Premium customer 12 who had waited longer; the description's rule takes customer 12). It took a Premium customer while the longest-waiting Standard customer had waited up to **4.45 min**. No single threshold on the Standard wait separates the two cases: the best one (3.5 min) still gets 85 of 1,091 wrong.
  - Let `x = w + k·n_S`. For `k = 0.5` the threshold 5 separates the 1,091 decisions exactly (the separating window is 4.992 < c ≤ 5.009). For `k = 0.48` or `k = 0.52` there are errors. Adding a term in the number of waiting Premium customers makes things worse, and the Premium count is not needed.
  - **Full replay check:** I replaced only the rule-1 condition in a scratch copy of the builder's code with `w + 0.5 × n_S ≥ 5`, and replayed every recorded period (16 periods × 15 days) with the recorded arrivals, service times and start state (`tmp/events_match2.py`, `tmp/replay_builder.py`). The replayed event sequence matches `data/events.csv` on **all 13,706 rows** (0 differences), and the replayed `y1`, `y2` match the recorded values in all **240** periods.
  - With the builder's code as submitted, the same replay gives 1,020 differing event rows against `events.csv`, and `y1` or `y2` disagree in **65 of 240** periods (maximum difference 3.49 min for `y1`, 1.86 min for `y2`). Example: day 1, period 4, recorded y2 = 5.237, simulated y2 = 5.793.
- **Rule should be:** Replace rule 1 by: *if `w + 0.5 × n_S ≥ 5` for the longest-waiting Standard customer (w = its wait, n_S = number of waiting Standard customers including it), take that Standard customer; otherwise rule 2 and rule 3 as written.* The description's "at least 5 minutes" is the threshold, but the quantity compared with it is not the Standard wait alone. The data fit a Standard-count term with coefficient exactly 0.5; I cannot tell from the log whether the mechanism is this exact form or another rule with the same effect, so the collector should confirm it against the decision maker's knowledge if possible. The rule still applies only at the instant an agent becomes free, as the description says (I found no evidence against this).

### 2. Service requirements are not exponential (description, Input models 2)

- **Simulator does:** draws every service requirement from an exponential distribution with one common rate `μ = n / Σ requirements`.
- **Real system does:** service requirements have the same mean for all customers, but the shape is not exponential. They are close to a lognormal distribution with log-mean ≈ 0.988 and log-standard-deviation ≈ 0.47 (mean ≈ 3.00 min).
- **Evidence** (`history.jsonl`, `service` lists, 4,574 requirements; `tmp/svc_shape.py`, `tmp/svc_map.py`):
  - Mean 3.001 min, standard deviation 1.499, so **CV = 0.50**. An exponential has CV = 1.
  - Kolmogorov–Smirnov test against an exponential with the fitted mean: p ≈ 0. A gamma fit is also rejected (p ≈ 0). A lognormal fit is not rejected (p = 0.97).
  - The requirements are not affected by type or agent: Premium 3.01 vs Standard 2.99 min (Mann–Whitney p = 0.98); Agents 1, 2, 3 at 3.00, 3.04, 2.96 min (Kruskal–Wallis p = 0.53). Period means range from 2.83 to 3.13 min. So a single common scale and mean is correct; only the shape is wrong.
  - Pre-existing service: the customers in service at a period start have a mean remaining time of **1.83 min** (n = 436, from `state`: total − elapsed). The exponential assumption in Input model 3 implies 3.00 min. The residual mean implied by the fitted lognormal is about 1.87 min, which matches the data. The distribution of these residuals is rejected as exponential (KS p = 0.002).
- **Rule should be:** draw each new service requirement from a lognormal distribution with the log-mean and log-standard-deviation estimated by `fit.py` (mean and standard deviation of `ln(requirement)` over all requirements, not `1/mean`). For a customer already in service at the simulation start with elapsed time `e` and no recorded total, draw the total from the same lognormal conditioned on exceeding `e`, instead of drawing an exponential remaining time. The description must say this and must not claim exponential service.
- Note: the common mean `μ = n / Σ` used by `fit.py` gives the right mean (3.00 min), so the mean-based check is fine. My replay could not test the effect of the wrong shape on the outputs, because the replay uses the recorded service times. The effect on the outputs in free simulation has not been measured.

## What I checked

- **Arrivals (Input model 1):** the builder's rates match the MLE formula: `lam_s[0] = 0.2244 = 101 / (15 × 30)`, and similarly for the others, so `fit.py` is correct. The count dispersion per period is close to 1 (Poisson-like). Within each period the arrivals are spread evenly: first-half versus second-half counts across periods give chi-square p = 0.56 for Premium and p = 0.28 for Standard, and 5-minute bins are flat. Constant rates per period are supported.
- **Logic, checked on the real event log:**
  - Every customer started at a departure is the longest-waiting customer of its type (FCFS within each type). No exception in 2,236 departures.
  - A departure with a waiting customer is always followed at the same instant by a start on that agent. No agent sat idle with customers waiting.
  - An arrival is given to the lowest-numbered idle agent, and no arrival started service while the queue was non-empty.
  - Departures at an instant are processed before arrivals at that instant, and no event out of time order appears.
  - Rule 2 (longest-waiting Premium) and rule 3 (longest-waiting Standard when no Premium waits) are consistent with the log once the rule-1 correction above is applied (0 mismatches).
- **Builder's code:** the simulator's own log, `model_log/round1.csv`, is exactly what the submitted code produces when replayed on the recorded inputs (0 differences), so the log is not a separate source of error. The arrival-id, queue and in-service id conventions match `events.csv`. `fit.py` computes `mu = n / Σ` on all requirements and the per-period rates correctly. `params.json` matches what `fit.py` produces from `data/`.
- **Not checked:** the partial-window interface (`t_start`/`t_stop`, `record` state) was only read, not run against the real log.

VERDICT: PROBLEMS FOUND
