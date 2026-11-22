## Validation results (round 2)

Historical periods used: 240. Runs per period and configuration: 100. One **joint test of both outputs (y1, y2)** per configuration: the pair of recorded outputs is transformed to a pair of PIT values (Rosenblatt transform, y1 then y2 given y1), and W₂ is the distance between the 240 PIT pairs and the uniform distribution on the unit square. W₂ is never 0, even for a correct model; compare it with the "95% if correct" column (the 95th percentile of W₂ when your model is right). p-values: null from 20 refits of the agent fit.py (other-member KDE); Holm-adjusted over the 7 configurations (full replay is not tested). Each value is the mean over 3 independent runs; the range across runs is in brackets. p-values are averaged and approximate.

| Configuration | W₂ | 95% if correct | p-value (Holm) |
|---|---|---|---|
| all simulated | 0.130 [0.129–0.132] | 0.146 | 1.000 |
| Premium arrivals sim, Standard arrivals sim, service hist | 0.124 [0.121–0.127] | 0.133 | 1.000 |
| Premium arrivals sim, Standard arrivals hist, service sim | 0.114 [0.112–0.115] | 0.135 | 1.000 |
| Premium arrivals sim, Standard arrivals hist, service hist | 0.109 [0.108–0.110] | 0.127 | 1.000 |
| Premium arrivals hist, Standard arrivals sim, service sim | 0.126 [0.125–0.128] | 0.139 | 1.000 |
| Premium arrivals hist, Standard arrivals sim, service hist | 0.114 [0.112–0.118] | 0.128 | 1.000 |
| Premium arrivals hist, Standard arrivals hist, service sim | 0.110 [0.105–0.113] | 0.129 | 1.000 |

**Importance scores (shares, sum to 1):**

| Arrivals P | Arrivals S | Service | Logic |
|---|---|---|---|
| 0.00 | 0.02 | 0.01 | 0.97 |
