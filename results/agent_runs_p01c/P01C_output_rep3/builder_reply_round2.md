I rebuilt the model. The only change in the System description is Server 2's start threshold, which went from **5 to 4** waiting customers. I updated the model to match.

**Files read since my last message:** `CLAUDE.md` (System description section, lines 33–82), `sim/params.json` (checked the refitted values), and `tmp/debug2.py`, which I re-ran.

## What changed
- **`sim/simulator.py`:** Server 2 now starts the front customer when it is idle and at least 4 customers are waiting. That count includes the customer who just joined and is taken after any start by Server 1. I updated the docstring to match.
- **`sim/fit.py` and `sim/params.json`:** the `s2_threshold` field is now 4 and I re-ran the fit. This field is only a label: the simulator takes the threshold from its own constant. The fitted values did not change: μ = 0.3055, σ = 0.5523, same 16 arrival rates.

## Compared and unchanged
- **Capacity and balking:** "At most 8 customers can be in the system… If N ≥ 8, the customer balks… Record a `balk` event and no `arrive` event."
- **Queue discipline:** "One single first-come-first-served queue."
- **Server 1:** "if Server 1 is idle and the queue is not empty, Server 1 starts serving the customer at the front of the queue."
- **Processing order:** "departures first (Server 1's before Server 2's), each followed by the dispatch rule; then arrivals, in arrival order…" and a customer with 0 remaining service departs at `t_start`.
- **Outputs:** the definitions of `y1`, `y2` and `n_balk` over the window are the same.
- **Arrivals:** a non-homogeneous Poisson process with one rate per period, λ_p = arrivals (balks included) / (days × 30). Same as before.
- **Service:** lognormal fitted by maximum likelihood on all the `service` lists. Same as before.
- **Customers already in service with unknown total:** U uniform on (F(e), 1), total = F⁻¹(U). Same as before.

## Debug check on a made-up state
- With Server 1 busy, Server 2 now starts at the arrival that makes 4 customers waiting (t = 4), not 5.
- Simulating a period in two windows still gives exactly the same events and balk count as one run of the whole period.

READY FOR REVIEW
Summary: Server 2's overflow threshold changed from at least 5 waiting to at least 4, in `sim/simulator.py` and in the `s2_threshold` field of `sim/fit.py` and `sim/params.json`. All other rules and input models were unchanged.