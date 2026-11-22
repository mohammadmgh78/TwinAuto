## Validation results (round 1)

Historical periods used: 240. Runs per period and configuration: 100. One **joint test of both outputs (y1, y2)** per configuration: the pair of recorded outputs is transformed to a pair of PIT values (Rosenblatt transform, y1 then y2 given y1), and W₂ is the distance between the 240 PIT pairs and the uniform distribution on the unit square. W₂ is never 0, even for a correct model; compare it with the "95% if correct" column (the 95th percentile of W₂ when your model is right). p-values: null from 20 refits of the agent fit.py (other-member KDE); Holm-adjusted over the 7 configurations (full replay is not tested). Each value is the mean over 3 independent runs; the range across runs is in brackets. p-values are averaged and approximate.

| Configuration | W₂ | 95% if correct | p-value (Holm) |
|---|---|---|---|
| all simulated | 0.213 [0.212–0.217] | 0.114 | 0.007 |
| Premium arrivals sim, Standard arrivals sim, service hist | 0.221 [0.218–0.223] | 0.106 | 0.007 |
| Premium arrivals sim, Standard arrivals hist, service sim | 0.237 [0.235–0.241] | 0.103 | 0.007 |
| Premium arrivals sim, Standard arrivals hist, service hist | 0.293 [0.291–0.297] | 0.120 | 0.007 |
| Premium arrivals hist, Standard arrivals sim, service sim | 0.228 [0.225–0.233] | 0.111 | 0.007 |
| Premium arrivals hist, Standard arrivals sim, service hist | 0.245 [0.242–0.248] | 0.105 | 0.007 |
| Premium arrivals hist, Standard arrivals hist, service sim | 0.260 [0.255–0.263] | 0.097 | 0.007 |

**Importance scores (shares, sum to 1):**

| Arrivals P | Arrivals S | Service | Logic |
|---|---|---|---|
| 0.01 | 0.04 | 0.03 | 0.92 |
