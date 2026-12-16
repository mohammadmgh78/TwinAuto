The model now uses the Server 2 threshold of 3 from the current System description. This was the only difference from my previous build.

**CLAUDE.md check (re-read from disk):** the Server 2 rule on line 47 now says "at least 3 customers are waiting" (was 5), and it adds "the customer it takes is one of them." The added clause doesn't change the logic, since the customer taken is still the front one. I compared the other sections line by line: Logic (lines 37–60), Input models (64–68), Data (72–78), Outputs (82–84), and Interface (88–124). None of them differ from my build.

**Changes made:**
- `sim/simulator.py`: `OVERFLOW_THRESHOLD = 3`, and the module docstring now says 3.
- `tmp/debug_sim.py`: the invariant check now asserts at least 3 waiting for Server 2 starts.
- `sim/fit.py` and `sim/params.json` are unchanged. The threshold does not affect the fitted arrival rates or lognormal parameters.

**Checks:** all debug checks pass, including the 300 random-period invariant trials and the split-window consistency check on 200 seeds. I also traced a 7-arrival example by hand under the threshold of 3. Server 2 starts customer 1 at t=3 when the third customer joins, and again at t=13. The result is y1 = 15 and y2 = 20/30, which matches the simulator output.

READY FOR REVIEW: the model is rebuilt for the threshold-3 System description, with `sim/fit.py`, `sim/simulator.py`, and `sim/params.json` in place.

**Files read since my last message:** `CLAUDE.md` (from disk). I edited `sim/simulator.py` and `tmp/debug_sim.py`, and ran the existing `tmp/debug_sim.py`. I did not open `data/` files again.