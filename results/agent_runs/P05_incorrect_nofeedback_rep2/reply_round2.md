I reviewed the model and made two improvements. The Standard mean waits now fit well, but simulated Premium waits are still somewhat too low, so I'm not marking this final.

**Changes:**
1. **Customers listed in the queue at the start of a period.** The simulator previously treated every listed Standard customer as present. It now samples whether each one is currently away waiting to call back, using the same hang-up and callback process up to their current wait.
2. **Fitting the hang-up settings.** I changed how `sim/fit.py` chooses them. It still matches averages by period of the day, and now also scores how well the model predicts each recorded period's two mean waits. I raised the runs per period from 3 to 6 because the choice was unstable at 3. The fit now takes about 40 seconds. It picks a hang-up rate of 0.5 per minute, a 75% chance of calling back, and an 11-minute average retry delay.

**Checks that led to no change:**
- **Cutoff by day:** no day shows Premium and Standard errors moving in opposite directions, so a fixed 3-minute cutoff stays. Changing the cutoff only shifts error from one class to the other.
- **Random agent absences:** in busy periods the number of calls started matches three always-available agents exactly, so they aren't the cause.

**Validation** (each recorded period simulated 40 times from its recorded state; the figure is how often the observed mean wait falls inside the model's 90% range, which ideally is 0.90):

| Mode | Premium | Standard |
|---|---|---|
| Recorded arrivals and call lengths | 0.82 | 0.90 |
| Fully random | 0.84 | 0.89 |

Before the changes these were 0.83/0.85 and 0.85/0.88, so Standard improved and Premium is about the same.

**Remaining weaknesses:**
- Simulated Premium waits are still somewhat too low: observed values land in the top of the simulated range too often.
- The exact way callback customers interact with the dispatch rule is inferred rather than confirmed. A handful of periods still can't be reproduced exactly.

Files read since my last message: `sim/simulator.py`, `sim/fit.py`, and `data/history.jsonl` through the analysis scripts in `tmp/`.

READY FOR REVIEW
Summary: listed Standard customers can now start a period away on a callback, and the hang-up settings are now chosen partly on how well each period's mean waits are predicted, with more runs per setting.