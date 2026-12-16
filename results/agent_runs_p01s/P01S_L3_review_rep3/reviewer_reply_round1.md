I wrote `reports/round1.md`. The simulator follows the round-1 description correctly, but the description gets three things wrong about the real help desk, and the simulator inherits them.

**Problems found**

1. **Capacity is 8, not 7.** The real log has 8 customers in the system after 162 joins, never 9. All 114 balks happen at 8. The round-1 log has 286 balks against 114 real, and 4175 service starts against 4471.
2. **Server 2 starts with 3 or more waiting, not 5.** At 2,215 Server 2 checks with 2 or fewer waiting, it never started. At 3 to 6 waiting it started 1,071 times.
3. **Server 2 takes the head of the queue, not the tail.** All 1,071 real Server 2 starts took the customer who had waited longest. Server 1 is FIFO as described.

**Evidence the corrections fit the data.** I ran the unchanged round-1 simulator code in `tmp/`, changing only those three points, on all 240 recorded periods. The event sequences match the real log in every period, and so do the balk counts and y2. y1 matches in the 66 periods where no pre-period customer departs. With the round-1 rules, 164 periods disagree on events.

**What checks out.** Arrivals are consistent with a Poisson process per period. Service is consistent with one lognormal for both servers (KS p = 0.27). `fit.py` and `params.json` reproduce from the history. The ordering of simultaneous events matches the real log.

**Limits.** I did not check the saved `model_log/round1.csv` byte-for-byte against a fresh run, because the draws for customers in service at the start of each period are not recorded. I also did not re-derive the `t_start`/`t_stop` window logic, since the round-1 log only runs whole periods.

Scratch scripts are in `tmp/`. Nothing in the protected folders was changed.

VERDICT: PROBLEMS FOUND