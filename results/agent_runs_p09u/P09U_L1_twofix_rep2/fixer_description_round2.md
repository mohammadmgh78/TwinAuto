## System description

### Logic

**Entities and queue.** Callers arrive at the help desk, wait in one queue, are served by one of three agents (servers 1, 2 and 3), and leave when the call ends. The queue has no limit on its length, callers never hang up, and the queue is first come, first served: the caller who has waited longest is the head of the queue. A caller's wait is measured from its arrival (which is also the time it joins the queue) to the start of its service.

**Agent roles.** Agents 1 and 2 always take calls from the phones. Agent 3 is on the phones while it is serving a call and for 10 minutes after each call ends (it becomes free at the end of the call), and it is in the back office once those 10 minutes have passed without a new call starting on it. Service is non-preemptive: a call that has started is never interrupted or handed to another agent.

**Events.** The model is a discrete-event simulation with three kinds of event: `arrive` (a caller calls), `depart` (a call ends on server 1, 2 or 3), and `start` (a caller begins service on a server). A `start` is never a separate trigger: it happens immediately as the consequence of an `arrive` or `depart` event, or of the starting condition at `t_start`, according to the dispatch rules below.

**Order of processing.** Events are processed one at a time in time order. Events at the same time are processed in this order: first all `depart` events, in order of server 1, then 2, then 3; then all `arrive` events, in order of caller id. After each single event, its effect is applied (for an arrival, the caller joins the tail of the queue; for a depart, the server becomes free and the caller leaves), and then the dispatch rules are applied, before the next event is processed.

**Dispatch rules (applied after every event, and once at `t_start` before the first event).** Repeat the following three steps until none of them changes anything:
1. If Agent 1 is free and the queue is not empty, Agent 1 starts service for the head of the queue.
2. If Agent 2 is free and the queue is not empty, Agent 2 starts service for the head of the queue.
3. If Agent 3 is free and either 4 or more callers are waiting in the queue, or Agent 3 is on the phones (it became free less than 10 minutes ago) and at least one caller is waiting, Agent 3 starts service for the head of the queue.

**Agent 3 after a call ends.** When a `depart` event occurs on server 3 (Agent 3 finishes a call), the rules are: if the queue is not empty, Agent 3 starts service for the head of the queue at once (it stays on the phones, regardless of how many callers are waiting); if the queue is empty, Agent 3 stays on the phones for 10 minutes from that moment: a caller arriving within those 10 minutes starts service on Agent 3 at once, and after 10 minutes without such a start Agent 3 is in the back office. This rule is applied before the dispatch rules above for that event.

**Agent 3 at `t_start`.** Agent 3 is on the phones at `t_start` if its last completion today (the last call that ended on server 3 since the start of the day, from `today`) was less than 10 minutes before `t_start`, and in the back office otherwise; if no call has ended on server 3 today, it is in the back office. The time since that completion is then tracked through the window.

**Starting service.** When a caller starts service on server s at time t: its wait is t minus its queue-joining time, it leaves the queue, server s is busy with it, its service requirement is the value taken from `fixed['service']` for server s if given, otherwise drawn from the service-time model below, and a `depart` event for it is scheduled at time t plus its service requirement. A caller with a service requirement of 0 departs at time t.

**Callers in service at `t_start`.** Each server that is busy in the given state is serving the caller in its `s1`, `s2` or `s3` entry. Its service requirement is `total` if given; otherwise it is drawn once at `t_start` from the service-time model (see *Input models*), conditioned on the service having lasted `elapsed` already. Its `depart` event is at `t_start + total − elapsed`.

**Outputs.** Computed over the window `[t_start, t_stop)`:
- `y1`: the mean of the waits of all callers that start service within the window (including those with wait 0), or NaN if no caller starts service within the window.
- `y2`: the number of callers that start service within the window on Agent 3, divided by the number of callers that start service within the window, or NaN if none starts.
- `y3`: the number of callers that start service within the window with wait strictly greater than 2 minutes, divided by the number of callers that start service within the window, or NaN if none starts.
- `y4`: the time-average number of callers waiting (in the queue, not in service) over the window, that is the integral over `[t_start, t_stop)` of the number of waiting callers, divided by `t_stop − t_start`.

### Input models

1. **Arrivals.** Family: Poisson process with a single constant rate λ (calls per minute), the same for the whole day and all 16 half-hour periods. Fit one rate λ to all the arrivals in the data, by maximum likelihood. When `fixed['arrivals']` is None, the arrivals in the window are generated from this Poisson process: the first arrival time is `t_start` plus an exponential draw with mean 1/λ, and later arrivals follow by exponential inter-arrival times, all drawn from `rng`. New callers are numbered `next_id + 1`, `next_id + 2`, … in order of arrival time.

2. **Service requirements.** Family: lognormal, with one distribution for all three agents and all periods. Parameters: the mean and the standard deviation of the logarithm of the service requirement, fitted by maximum likelihood to all the service requirements in the data. When a caller starts service and no value is given in `fixed['service']`, its service requirement is drawn from this lognormal distribution using `rng`. For a caller already in service at `t_start` with `total` None: draw its full service requirement T from the lognormal distribution conditioned on T being greater than `elapsed` (for `elapsed` 0 this is the unconditioned distribution), using `rng`; its remaining service is T minus `elapsed`.

### Changes from the previous version

None (first version)

