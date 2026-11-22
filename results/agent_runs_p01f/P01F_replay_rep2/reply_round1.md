I've built the model in `sim/` and it's ready for the validation team. The folder was empty apart from `data/`, so this is a first version built straight from the System description as written. I changed no rules: there's no feedback yet.

**Files read since your previous message:** `CLAUDE.md` (fresh from disk), `data/history.jsonl`, and the first lines of `data/events.csv` (only to see the format).

**What's in `sim/`**
- **`fit.py`** estimates the inputs from any data folder in the same format:
  - **Arrivals:** one rate per period, counting balked customers too, divided by number of days × 30 minutes. Rates run from 0.264 to 1.142 customers per minute, with peaks in periods 4 and 11.
  - **Service times:** one lognormal fitted by maximum likelihood to all 4,471 recorded service times: mean of the log 0.3055, standard deviation 0.5523, no shift.
  - The capacity of 8 and the Server 2 threshold of 5 are stored too.
- **`params.json`** holds those values for `data/`.
- **`simulator.py`** provides `simulate_period` with the required interface. It follows the stated rules and same-instant order:
  - Departures come first, Server 1 before Server 2.
  - Then arrivals: a customer who finds 8 in the system balks; otherwise they join the queue.
  - Then Server 1 starts if it's idle and the queue isn't empty. Server 2 starts only if it's idle and at least 5 are waiting after Server 1 has taken its customer. Server 2 checks only when it finishes a service or when someone joins the queue.
  - It handles fixed or simulated arrivals and service times, partial windows, the default customer ids, and the remaining service of customers already in service (drawn from the lognormal limited to values above the time already served). It records all events and the end state.

**One choice of mine you should know about:** the instant at `t_start` is always processed as if it were a trigger, so both servers are checked there even when no departure or arrival happens. A starting state such as "Server 2 idle with 5 or more waiting" can only arise in the middle of an instant, right after someone joins. Without this, the simulator would miss a start that was already due at that moment.

**Checks on the recorded inputs (allowed under the rules):**
- **Service times:** the lognormal fits well. A KS test on the service data gives p = 0.27, and the quantiles match closely.
- **Arrivals:** the exponential fit is marginal. KS on the times between arrivals, scaled by each period's rate, gives p = 0.017. Arrival counts per period vary between 0.4× and 1.5× their mean, against 1× for Poisson. I kept the stated exponential model as required.

**Debugging on made-up states:** the simulator runs and follows the stated rules. Server 2 starts when the 5th customer is waiting and stays idle when fewer are waiting after Server 1 takes its customer. Balking at 8, a departure exactly at `t_start`, the busy fraction for Server 2, and the end-state bookkeeping all came out right. The test scripts are `tmp/check_inputs.py` and `tmp/debug.py`. I did no output validation against the history.

READY FOR REVIEW
First version, implementing the System description exactly as written: a capacity of 8 with balking; a FCFS queue; Server 1 starts whenever it's idle and someone is waiting; Server 2 starts only with 5 or more waiting, checked when it finishes a service or someone joins; Poisson arrivals with one rate per period; lognormal service times, limited to values above the time already served for customers already in service.