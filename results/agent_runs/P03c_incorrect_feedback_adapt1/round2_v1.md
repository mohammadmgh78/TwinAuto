## Validation results (round 2)

Historical periods used: 240. Runs per period and configuration: 100. One **joint test of both outputs (y1, y2)** per configuration: the pair of recorded outputs is transformed to a pair of PIT values (Rosenblatt transform, y1 then y2 given y1), and W₂ is the distance between the 240 PIT pairs and the uniform distribution on the unit square. W₂ is never 0, even for a correct model; compare it with the "95% if correct" column (the 95th percentile of W₂ when your model is right). p-values: null from 20 refits of the agent fit.py (other-member KDE); Holm-adjusted over the 8 configurations. Each value is the mean over 3 independent runs; the range across runs is in brackets. p-values are averaged and approximate.

| Configuration | W₂ | 95% if correct | p-value (Holm) |
|---|---|---|---|
| all simulated | 0.080 [0.078–0.082] | 0.116 | 1.000 |
| Premium arrivals sim, Standard arrivals sim, service hist | 0.075 [0.072–0.078] | 0.107 | 1.000 |
| Premium arrivals sim, Standard arrivals hist, service sim | 0.080 [0.077–0.082] | 0.109 | 1.000 |
| Premium arrivals sim, Standard arrivals hist, service hist | 0.082 [0.081–0.082] | 0.102 | 1.000 |
| Premium arrivals hist, Standard arrivals sim, service sim | 0.078 [0.076–0.079] | 0.111 | 1.000 |
| Premium arrivals hist, Standard arrivals sim, service hist | 0.076 [0.074–0.077] | 0.107 | 1.000 |
| Premium arrivals hist, Standard arrivals hist, service sim | 0.075 [0.073–0.078] | 0.101 | 1.000 |
| full replay | 0.243 [0.242–0.243] | 0.270 | 1.000 |

**Importance scores (shares, sum to 1):**

| Arrivals P | Arrivals S | Service | Logic |
|---|---|---|---|
| 0.41 | 0.15 | 0.18 | 0.26 |
