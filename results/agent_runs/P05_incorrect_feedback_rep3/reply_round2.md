No configuration was rejected: every Holm-adjusted p-value is well above 0.05. The closest call is "Premium arrivals simulated, Standard arrivals and service from history", with W₂ = 0.094 against a threshold of 0.099 and p = 0.772.

**Files read since my last message:** none.

The importance scores put 0.80 of the misalignment on the Logic. These are only shares of a misalignment that stays below the rejection threshold in every configuration, so they don't show a real fault. The weakest part of the model is the dispatch rule. I fitted it to the data (reservations for Agents 1 and 2, then first-come-first-served) because I couldn't pin down the exact rule the system uses. Changing it without new evidence could make the model worse, so I'm leaving it as it is.

**What the final model in `sim/` does, compared with the manager's description:**
- **Hang-ups:** Standard callers do hang up: about 42% are impatient (average patience about 3.3 min) and the rest never hang up. Premium callers don't hang up.
- **Agent 2's break:** Agent 2 is away for all of periods 5 and 6. It finishes the call it has at the start of period 5 and comes back shortly after period 7 starts, about 1 min later on average.
- **Call durations:** they are lognormal, with a mean of about 3.1 min for Agents 1 and 2 when the caller didn't wait. Agent 3's calls are about 1.5 times longer. Calls are about 1.4 times longer for callers who waited at least 3 minutes.
- **Arrivals:** Poisson for each class, with a constant rate within each half-hour period.
- **Dispatch:**
  - Each arriving Standard caller is reserved, at random, for Agent 1 or Agent 2 if that agent has no reservation yet. Agent 3 takes Agent 2's place while Agent 2 is on break.
  - A free agent takes its reserved caller once that caller has waited at least 3.5 minutes; 3.5 fitted better than the described 3.
  - Otherwise the agent serves the caller who has waited longest. Agent 3 serves almost purely in arrival order.

`sim/fit.py` estimates all the parameters from any data folder in about 10 seconds, and `sim/params.json` holds the values fitted on `data/`.

FINAL