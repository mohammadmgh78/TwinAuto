I wrote `reports/round1.md`. The round-1 simulator has two problems: the Server 2 threshold is wrong, and the service distribution is wrong.

1. **Server 2 threshold is 3, not 5.** In the real log, Server 2 starts a customer whenever 3 are waiting after Server 1's step. It never starts with 1 or 2 waiting. The "at least 5" rule comes from the documents, and the data contradict it. I replayed all 240 real periods through the round-1 simulator with the recorded state, arrivals and service times. With the threshold at 5, 164 periods differ from the real event log. With it at 3, all 240 match exactly, in order. The round-1 log also has 188 balks against 114 real.

2. **Service times are not exponential.** The CV is 0.578, where an exponential has 1. The exponential fit is rejected with p ≈ 1e-242. A lognormal fits well (log-mean 0.3055, log-sd 0.5523, KS p = 0.27). The remaining service of a customer in service must then be drawn conditional on the elapsed time, not memorylessly. The round-1 log fixes all service times, so it does not test this rule. The problem is shown by the service data, not by the log.

The rest checks out. The event logic, balking at 8, the starting-state handling and the per-period Poisson arrival model all agree with the data. The arrival dispersion test gives p = 0.41.

The report's last line is `VERDICT: PROBLEMS FOUND`.

VERDICT: PROBLEMS FOUND