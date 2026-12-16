I've written `reports/round1.md`. The round 1 simulator has two problems, and the logic is otherwise correct.

**1. Standard override rule is wrong.** The description says an agent takes the longest-waiting Standard customer only if that customer has waited at least 5 minutes. In the real log, the agent took the Standard customer when `w + N_S/2 ≥ 5`, where `w` is that customer's wait and `N_S` is the number of Standard customers waiting. This separates all 1,091 decisions with both types waiting, with no exceptions. The description's rule gets 257 of them wrong, all by taking a Premium customer where the real agent took a Standard one. The builder's simulator, replayed on the recorded inputs, matches the real event sequence in only 175 of 240 periods. With the corrected rule, all 240 match exactly. I have not found the reason for the ½ factor, so the collector should confirm it with the decision maker.

**2. Service times are not exponential.** The coefficient of variation is 0.50, not 1, and the exponential is rejected by a KS test (p ≈ 0). A lognormal with log-mean 0.9887 and log-SD 0.4696 fits well (p = 0.97) and keeps the mean at 3.0 minutes. With the rule corrected, the lognormal reproduces total waiting within about 1% for both types. The exponential is about 8% low for Premium and 3% low for Standard. The predictive check also shows the exponential predictive intervals are too wide. The remaining-service rule also needs changing, because the memoryless argument does not hold for a lognormal.

The arrival model checks out. Rates, Poisson dispersion, and within-period timing are all consistent with the data.

Both fits are in-sample; I had no holdout period. Scratch scripts are in `tmp/`, and I did not change any protected folder.

VERDICT: PROBLEMS FOUND