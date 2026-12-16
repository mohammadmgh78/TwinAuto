Re-read `CLAUDE.md` from disk and compared it with the model. One rule changed, and I've updated the model to match.

**What changed**

- **Server 2 threshold (line 46):** the description now says "if Server 2 is idle and n ≥ 3 … n is 0 to 2, it stays idle". My build used 5. I changed `S2_THRESHOLD` in `sim/simulator.py` from 5 to 3, updated the comment and the Server 2 rule comment, and updated the Server 2 assertion in `tmp/smoke.py`.

**What I compared and found unchanged**

- Line 43: "A customer that has just joined the queue is counted in n." The code already appends the arrival to the queue before dispatch, so it counts that customer.
- Line 45: "if Server 1 is idle and n ≥ 1, Server 1 starts the customer at the front of the queue." Matches.
- Line 48: the Server 2 rule is checked on departures from Server 2 and admitted arrivals. Matches.
- Lines 37–39: capacity 8, and the balk test after departures at that instant. Matches.
- Line 51–52 and 54: departures before arrivals, Server 1 before Server 2 on ties, and the window handling. Matches.
- Line 63: arrival rates per period, λ_p = arrivals ÷ (30 × days). Matches `sim/fit.py`.
- Line 65: lognormal service, pooled MLE. Matches.
- Line 67: remaining service from the lognormal conditioned on T > e. Matches.
- Lines 57–59: outputs `y1`, `y2`, `n_balk`. Matches.
- Lines 111–121 (interface): unchanged.

The input models did not change, so I did not refit. `sim/params.json` is still the fit from the earlier build.

**Checks**

`tmp/smoke.py` passes on made-up inputs. The replay confirms no Server 2 start with fewer than 3 waiting, no admission above 8, and no idle Server 1 with a queue at the end of an instant. The split-window and simulated-input runs also work. I did not compare against the history.

Files read since my last message: `builder/CLAUDE.md` (from disk). I edited `sim/simulator.py` and `tmp/smoke.py` and reran `tmp/smoke.py`.

READY FOR REVIEW