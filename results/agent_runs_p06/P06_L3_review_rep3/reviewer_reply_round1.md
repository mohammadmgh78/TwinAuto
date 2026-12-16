I wrote `reports/round1.md`. The round-1 simulator does not reproduce the real call centre. I found three problems, and each one has a rule that fits the recorded data.

1. **Premium choice is first-come-first-served, not most-recent-first.** The real system took the earliest-arrived Premium in all 929 cases where it took a Premium, including all 385 with two or more Premium waiting. The simulator takes the latest caller. The description and the documents both say "most recently", so the collector should decide how to record this.

2. **The 5-minute Standard threshold depends on the number of waiting Standard customers.** The real system takes the longest-waiting Standard when `wait + 0.5 × nS ≥ 5`, where `nS` counts the Standard customers waiting, including that one. This matches all 2,236 real dispatch decisions. The simulator uses a fixed 5 minutes and gets 257 of them wrong. I did not find a mechanism behind the 0.5 term, so this is an empirical fit.

3. **Service times are not exponential.** The coefficient of variation is 0.50, against 1.0 for an exponential, and a KS test rejects the exponential (D = 0.29). A lognormal with σ ≈ 0.47 and median ≈ 2.69 min fits well (D = 0.007), and the mean stays about 3.0 min.

With the two selection rules corrected in a scratch copy, the simulator reproduces all 240 recorded periods exactly, including event order, customer ids and both outputs. As written, 97 periods diverge and 135 of the 480 outputs are wrong. For example, day 1, period 5 has a real Premium mean wait of 23.34 min, against 4.31 min simulated.

The arrival model checks out. Its Poisson rates, uniform arrival times within periods and absence of a day effect all hold, and the output definition matches the history.

Two gaps remain. I did not run a free simulation with fitted inputs, so I have not measured how far the exponential service assumption shifts the waits. The random-draw branches for customers in service without a given total were checked by reading the code only.

I worked in `tmp/` and changed nothing in the protected folders. The scratch copies of the simulator are only for checking.

VERDICT: PROBLEMS FOUND