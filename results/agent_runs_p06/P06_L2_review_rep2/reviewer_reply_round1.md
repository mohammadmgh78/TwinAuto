I wrote `reports/round1.md`. The simulator does not reproduce the real call centre, so the verdict is problems found, with two problems.

1. **The Standard-priority rule is wrong.** The description takes the longest-waiting Standard customer when its wait is at least 5 minutes. The real system does not follow that. The rule that reproduces the log is: take it if `w + 0.5 × n_S ≥ 5`, where `w` is its wait and `n_S` is the number of Standard customers waiting, including it. The description's rule gets 257 of 2,236 queued departures wrong. The real system took a Standard customer after only 2.56 minutes of waiting, and took a Premium customer while a Standard customer had waited 4.45 minutes. With the builder's code as submitted, 65 of 240 periods have wrong `y1` or `y2` when replayed on recorded inputs. With only this rule changed in a scratch copy, all 13,706 events and all 240 periods match exactly. The collector should confirm the mechanism, since the log fits this form but I cannot show it is the true mechanism.

2. **Service times are not exponential.** The mean is right (3.00 minutes, same for both types and all agents). The shape is not: the CV is 0.50 where an exponential has 1, and the exponential fit is rejected. A lognormal with log-mean ≈ 0.988 and log-sd ≈ 0.47 fits. The residual service of customers already in service at period start averages 1.83 minutes, where the exponential assumption gives 3.00. I did not measure the effect of this on outputs in free simulation, since the replay uses recorded service times.

Arrival rates, the other logic rules, and the builder's `params.json` and log all check out. The partial-window interface was read but not run against the real log.

The scripts are in `tmp/`. Nothing in the protected folders was changed.

VERDICT: PROBLEMS FOUND