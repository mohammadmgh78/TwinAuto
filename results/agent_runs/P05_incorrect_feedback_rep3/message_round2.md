## Validation results (round 1)

Historical periods used: 240. Runs per period and configuration: 100. One **joint test of both outputs (y1, y2)** per configuration: the pair of recorded outputs is transformed to a pair of PIT values (Rosenblatt transform, y1 then y2 given y1), and W₂ is the distance between the 240 PIT pairs and the uniform distribution on the unit square. W₂ is never 0, even for a correct model; compare it with the "95% if correct" column (the 95th percentile of W₂ when your model is right). p-values: null from 20 refits of the agent fit.py (other-member KDE); Holm-adjusted over the 7 configurations (full replay is not tested). Each value is the mean over 3 independent runs; the range across runs is in brackets. p-values are averaged and approximate.

| Configuration | W₂ | 95% if correct | p-value (Holm) |
|---|---|---|---|
| all simulated | 0.090 [0.085–0.095] | 0.121 | 1.000 |
| Premium arrivals sim, Standard arrivals sim, service hist | 0.084 [0.082–0.086] | 0.102 | 1.000 |
| Premium arrivals sim, Standard arrivals hist, service sim | 0.091 [0.085–0.098] | 0.121 | 1.000 |
| Premium arrivals sim, Standard arrivals hist, service hist | 0.094 [0.092–0.097] | 0.099 | 0.772 |
| Premium arrivals hist, Standard arrivals sim, service sim | 0.085 [0.084–0.088] | 0.122 | 1.000 |
| Premium arrivals hist, Standard arrivals sim, service hist | 0.089 [0.086–0.091] | 0.101 | 1.000 |
| Premium arrivals hist, Standard arrivals hist, service sim | 0.093 [0.088–0.099] | 0.129 | 1.000 |

**Importance scores (shares, sum to 1):**

| Arrivals P | Arrivals S | Service | Logic |
|---|---|---|---|
| 0.06 | 0.07 | 0.07 | 0.80 |


End your message as TASK.md instructs (READY FOR REVIEW or FINAL), and list the files you read.