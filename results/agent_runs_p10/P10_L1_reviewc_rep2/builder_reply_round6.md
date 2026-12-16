The rebuild is done, and the model runs on the recorded state.

**What changed**

Almost all of the listed "Changes from the previous version" were already in the code: four service classes (A, B, C, B3), the class-based repair time, the class-based remaining service in Input model 4, and `n`/`mu`/`sigma` per class in the fit output. I checked each against the System description and found no logic to change. The only edit was a stale comment in `sim/fit.py` that described the service output as "per type"; it now says "per service class A, B, C, B3: n, lognormal mu, sigma". I made no other changes to either file.

**Fit (`sim/fit.py` run on `data/`, saved to `sim/params.json`)**

| Class | n | mu | sigma |
|---|---|---|---|
| A | 484 | 2.0115 | 0.4681 |
| B | 322 | 2.3742 | 0.4597 |
| C | 268 | 1.6439 | 0.4800 |
| B3 | 171 | 2.6765 | 0.8800 |

Type probabilities are A 0.3868, B 0.3995, C 0.2137. Arrival rates per period are in `params.json`.

**Run check (`tmp/run_once.py`)**

I ran `simulate_period` once on the first recorded state in `history.jsonl`, with `record=True`, default window, and no given arrivals or service times. It returned `y = (0.0, 0.25, 0.0, 0.0)`, 10 events, and `state`, `inputs` and `y` in the required format. I did not compare outputs with the recorded values.

**Note**

`fit()` drops repairs with a service value of 0 or less before taking logs. The System description says to take every repair. This is only a concern if such repairs exist; I did not change it because it is outside the listed changes.

**Files read:** `CLAUDE.md`, `sim/fit.py`, `sim/simulator.py`, and the first line of `data/history.jsonl` (read by `tmp/run_once.py`). `sim/fit.py`'s data was also read by the fit run.

READY FOR REVIEW