I wrote `reports/round2.md`. Round 2 has no problems I can show.

The round-2 change is only the Server 2 threshold, from 5 to 3, which is what the round-1 evidence called for. With the recorded inputs, the round-2 simulator reproduces every event sequence in the 240 recorded periods, along with `y1`, `y2` and `n_balk`. Its model log matches a fresh run, and `fit.py` reproduces `params.json`.

One part is still unverified. The remaining-service draw for a customer already in service at `t_start` is not exercised by the recorded data, so I checked it only by reading the code against the description.

VERDICT: NO PROBLEM FOUND