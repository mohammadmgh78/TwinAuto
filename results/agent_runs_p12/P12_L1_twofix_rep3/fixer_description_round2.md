## System description

### Logic

**Entities and servers.** Orders arrive over time. Each order has an id, an arrival time and a size (its number of items). Server 1 is Picker 1, server 2 is Picker 2, server 3 is the packer. Each server serves at most one order at a time.

**Queues.**
- Pick queue (`queue`): orders that have arrived and have not yet started picking. First come, first served. No limit on its length. An order joins it at its arrival time.
- Pack queue (`pack_queue`): orders whose picking has ended and that are waiting for the packer. First come, first served. No limit on its length. An order joins it at the moment its picking ends. The order being packed by server 3 is not in the pack queue.

**Picking and packing.** Picking and packing are never interrupted. When a picker finishes an order, that order joins the pack queue at that instant and the picker becomes free. When the packer finishes an order, the order leaves the system at that instant and the packer becomes free.

**Which server starts which order.**
- Picker 1 or Picker 2, when free: may start picking only if the pack queue holds fewer than 4 orders, counted at that moment (the order being packed is not counted). If the pack queue holds 4 or more orders, the picker does not start. It also starts only if the pick queue holds at least 3 orders, or the order at the head of the pick queue has waited at least 6 minutes since its arrival. If it may start, it starts the order at the head of the pick queue, which is the order that has waited longest since its arrival. The order leaves the pick queue and its wait is the start time minus its arrival time.
- Packer, when free: if the pack queue is not empty, it starts the order at the head of the pack queue. It has no other condition.

**When the rules are checked.**
- Events are processed one at a time, in time order. The events are: an order arrives, a picker finishes picking, the packer finishes packing.
- Events at the same instant are processed in this order: picking ends for server 1, then server 2, then packing ends for server 3; then arrivals, in increasing id.
- After each event, the offer loop runs. The offer loop offers work to the free servers in the order Picker 1 (server 1), Picker 2 (server 2), packer (server 3). It then repeats the same sequence of offers, again and again, until a full pass starts nothing. A picker that was blocked by the pack-queue condition may start in a later pass, because a start by the packer may have lowered the pack queue.
- Before any event at `t_start` is processed, run the offer loop once on the given state, so that a free server that can start an order at `t_start` does so.
- The rules are checked at every event, and also at the instant when the head of the pick queue reaches a wait of 6 minutes while a picker is free, the pick queue holds fewer than 3 orders and the pack queue holds fewer than 4 orders. At that instant the offer loop runs, as after an event; no event is recorded. Otherwise the rules are not checked between events.
- A service requirement is determined when the order starts service (see Input models), unless `fixed['service']` gives it.

**Outputs.** Let the window be `[t_start, t_stop)`.
- `y1`: the mean of (start of picking minus arrival) over the orders whose picking starts in the window; NaN if none.
- `y2`: the mean of (end of packing minus arrival) over the orders whose packing ends in the window; NaN if none.
- `y3`: among the orders whose picking starts in the window, the share whose wait (start of picking minus arrival) is more than 10 minutes; NaN if none.
- `y4`: the time average over the window of the number of orders in the pick queue, that is, the integral of the pick-queue length over `[t_start, t_stop)` divided by `t_stop − t_start`. Orders being picked and orders in the pack queue are not counted.

### Input models

**Arrivals.** Family: Poisson process with a separate constant rate for each half-hour period. Period `p` (p = 0 to 15) has rate λ_p, and within a period the arrivals form a homogeneous Poisson process with the rate of that period. The 16 rates are the parameters; fit each λ_p separately from the recorded arrivals of period p. Arrival times are in minutes from the period start. If `fixed['arrivals']` is given, use those arrivals instead.

**Order size.** Family: empirical distribution of the recorded order sizes, pooled over all recorded orders (one distribution, the same in every period). Fit it as the relative frequency of each observed size. Draw the size once for each simulated order, at its arrival, independently of everything else. If `fixed['arrivals']` is given, use the sizes given there.

**Picking time (servers 1 and 2).** Family: lognormal, one distribution for all pick times (both pickers, all orders, all sizes). Parameters: the mean μ and the standard deviation σ of the logarithm of the pick time, fitted to all recorded pick times together. Draw the pick time when the picking starts (or take it from `fixed['service']` when given). For an order already being picked in the given state:
- if `total` is given, the remaining time is `total − elapsed`;
- if `total` is `None`, draw the full pick time from the lognormal distribution conditioned on exceeding `elapsed`: draw `U` uniform on `(F(elapsed), 1)`, where `F` is the lognormal distribution function, set `total = F⁻¹(U)`, and the remaining time is `total − elapsed`. If `elapsed` is 0, this is an unconditioned draw.

**Packing time (server 3).** Family: exponential, one distribution for all orders. Parameter: the rate ν, fitted to all recorded pack times together. Draw the pack time when the packing starts (or take it from `fixed['service']` when given). For an order already being packed in the given state:
- if `total` is given, the remaining time is `total − elapsed`;
- if `total` is `None`, draw a fresh exponential time; the remaining time is that draw (the exponential distribution has no memory).

### Changes from the previous version

None (first version).

