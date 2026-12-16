Round-2 report written to `reports/round2.md`.

Two of the three round-1 problems are fixed. The Premium rule now takes the earliest-arrived Premium, and the service model is lognormal with parameters matching my fit. One problem remains.

**Remaining problem:** the Standard-versus-Premium choice is not reproduced. The round-2 rule uses a sharp 3.5-minute cut, but the real system switches gradually between about 3.25 and 4.5 minutes. The rule gets 85 of 1091 decisions with both types waiting wrong, and its event log differs from the real log in 50 of 240 periods. I tested every recorded feature I could think of as a separating factor, and none explains the spread. I have not identified the actual rule, so the report leaves it to the collector and does not propose a replacement.

Other checks passed: the window-splitting and free-run tests, the conditional draw for customers already in service, and the Premium-versus-Premium choices (861 of 861).

VERDICT: PROBLEMS FOUND