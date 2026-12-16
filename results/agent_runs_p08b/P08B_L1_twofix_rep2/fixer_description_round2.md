## System description

### Logic

**Entities and resources**

- Callers of two classes: Premium (`P`) and Standard (`S`). Each caller has an id (numbered 1, 2, 3, … in order of arrival within the day), a class, and an arrival time (the moment it calls).
- Three agents, numbered 1, 2 and 3. Each agent is either free or serving exactly one caller.
- One waiting queue, with no limit on its length. It holds the callers who have joined and are waiting for an agent. A caller in service is not in the queue.

**Arrivals and balking**

- Premium calls and Standard calls arrive as two independent Poisson processes. The rate of each class is the same in all 16 half-hour periods of the day.
- When a caller calls, it **balks** if the number of callers in the queue at that instant is at least its threshold: 8 for Premium, 5 for Standard. A balking caller leaves at once, does not join the queue, is not offered an agent, and does not call again. It is recorded as a balk.
- Otherwise the caller joins the queue at its arrival instant (its arrival time and its queue-joining time are the same), and the dispatch rule below is then applied.
- Waiting callers never hang up.

**Service**

- Service is non-preemptive: once a caller starts service it keeps its agent until its service requirement is complete, and then its call ends. The caller then leaves the system and its agent becomes free.
- The service requirement of a caller is drawn when it starts service (see *Input models*), unless a given value is supplied.

**Dispatch: which caller an agent takes**

- Dispatch is run after each event (see *When the rules are checked*). It offers the free agents callers in the order 1, 2, 3. A free agent that is offered callers takes one caller, if the queue is not empty, by these rules, checked in order:
  1. Let `S*` be the Standard caller in the queue who has waited longest (earliest arrival time; ties broken by lower id). If `S*` exists and has waited at least 5 minutes (current time minus its arrival time ≥ 5, compared with a tolerance of 1e-6), the agent takes `S*`.
  2. Otherwise, if `S*` exists, has waited at least 2 minutes (current time minus its arrival time ≥ 2, compared with a tolerance of 1e-6), and a Standard caller balked at some instant `b` with current time minus 10 ≤ `b` ≤ current time (tolerance 1e-6; balks earlier in the day count, and a balk at the current instant counts), the agent takes `S*`.
  3. Otherwise, if at least one Premium caller is waiting, the agent takes the Premium caller who has waited longest (earliest arrival time; ties broken by lower id).
  4. Otherwise (no Premium caller is waiting), the agent takes `S*`, however long it has waited.
- The caller taken starts service at the current instant, on that agent.
- One pass through agents 1, 2, 3 is enough: after it, the queue is empty or all agents are busy.
- A caller who calls when an agent is free therefore starts service at once, on the lowest-numbered free agent.

**When the rules are checked and the order of processing**

- Events are processed one at a time, in order of time. Two kinds of event exist: a call ends (a service completes), and a caller calls (arrives).
- Events at the same instant are processed in this order: first all call ends, in order of agent number (1, 2, 3); then all arrivals, in order of caller id. After each event, dispatch is run (see *Dispatch*) before the next event is processed.
- At the start of the window (`t_start`), before any event there is processed, dispatch is run once on the given state. A call whose remaining service is 0 at `t_start` ends at `t_start` (processed as a call end at that instant).

**Outputs** (for the window `[t_start, t_stop)`)

- `y1`: mean wait (start of service time minus arrival time; 0 if the caller starts at once) of the **Premium** callers who **start** service at a time in the window, including callers who joined before `t_start`. `NaN` if no such caller.
- `y2`: the same, for the **Standard** callers.
- `y3`: of the **Premium** callers who **call** (arrive, including those who balk) at a time in the window, the share who **balked**. `NaN` if no such caller.
- `y4`: the same, for the **Standard** callers.

### Input models

**1. Arrivals (Poisson process, one per class)**

- Family: Poisson process, separately for Premium and for Standard calls. The two processes are independent of each other and of service times.
- Rate: one constant rate per class for the whole day (not per period). Parameters: `lambda_P` and `lambda_S`, in calls per minute.
- Fit: `lambda_c` = (number of calls of class `c` in `history.jsonl`, balked calls included) ÷ (number of distinct days in `history.jsonl` × 480 minutes).
- Simulation: when `fixed['arrivals']` is `None`, draw the arrival process of each class from the window start `t_start` with exponential inter-arrival times at its rate, drawn with `rng`. Merge the two classes in time order and number the new callers `next_id + 1`, `next_id + 2`, … in order of time.

**2. Service requirements (lognormal, one distribution for all)**

- Family: lognormal, one distribution for all callers of both classes, served by any agent.
- Parameters: `mu` and `sigma`, the mean and the standard deviation (divisor n) of the natural logarithm of the service requirements.
- Fit: from all service requirements recorded in `history.jsonl` (the `service` field of each `starts` entry, over all callers and all agents).
- Simulation: when a caller starts service and no given value is supplied, draw its service requirement from this lognormal with `rng`.

**3. Remaining service of a caller already in service at `t_start`**

- Used only when the server's `total` is `None` in the given state.
- With elapsed service `e` (the given `elapsed`) and `F` the fitted lognormal distribution function, draw `u` uniform on (0, 1) with `rng` and set the total requirement to `T = F⁻¹(F(e) + u·(1 − F(e)))`, so that `T > e` (this is a draw from the lognormal conditioned on exceeding `e`). The remaining service is `T − e`. If `e` is 0, this is an ordinary lognormal draw.
- If `total` is given in the state, use it: the remaining service is `total − elapsed`.

### Changes from the previous version

None (first version)

