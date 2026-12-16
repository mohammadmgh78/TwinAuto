I wrote `reports/round1.md`. The round-1 simulator does not reproduce the real call centre, and there are three problems.

1. **Premium customers are taken in the wrong order.** The description and the code take the most recently called Premium. The real system takes the earliest-arrived one. This holds in 198 of 198 decisions with several Premiums waiting and no Standard overdue.
2. **The Standard override threshold is about 3.5 minutes, not 5.** With the Premium rule corrected, 3.5 minutes matches 96% of the 2236 decisions where customers were waiting, and 5 minutes matches 88.5%. About 4% of decisions are still unexplained by any threshold I tested, so the exact rule is not yet identified.
3. **Service times are lognormal, not exponential.** The lognormal fits the 4574 recorded service times (KS p = 0.97), and the exponential is rejected (p ≈ 0). The shape is the same for both types, all agents, and all period blocks. This does not show up in the recorded-input replay, which uses the recorded service times, but it affects any run that draws service times.

The arrival model is fine: arrival totals match the history exactly, and the within-period checks show no systematic trend. The event mechanics, the `y1`/`y2` definitions, and the interface's window-splitting behaviour also check out.

The builder's run differs from the real event log in 97 of 240 periods, and its `y1`/`y2` differ in 70. In a scratch copy with only the Premium rule and the threshold changed, 50 periods still differ, all at which-customer-starts choices. The copy was only for diagnosis and is not sent to the builder.

My scripts are in `reviewer/tmp/`. Nothing in the restricted folders was changed.

VERDICT: PROBLEMS FOUND