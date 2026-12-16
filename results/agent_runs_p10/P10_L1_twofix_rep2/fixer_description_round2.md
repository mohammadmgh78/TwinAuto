## System description

### Logic

**Entities.** Jobs have a type A, B or C and an arrival time. Three servers (technicians): server 1 = Technician 1, server 2 = Technician 2, server 3 = Technician 3. Technician 1 can repair types A and C. Technician 2 can repair types B and C. Technician 3 can repair types A, B and C. Each job is repaired by one technician, without interruption, and leaves the shop when its repair ends.

**Queue.** There is one queue of waiting jobs. It has no limit. A job joins the queue at its arrival time and leaves it when a technician starts its repair.

**Arrivals.** Jobs arrive as a Poisson process whose rate depends on the half-hour period of the day (see Input models). Each arriving job gets the next id (jobs are numbered 1, 2, 3, ... in order of arrival within the day) and a type: A, B or C, each with probability one third.

**Working time.** A technician works in spells. A spell is a run of repairs with no idle time between them: a technician that finishes a repair and starts its next one at the same instant stays in the same spell; a technician that is free for any time before its next start begins a new spell. When a spell ends with a repair completion and the spell has lasted 60 minutes or more (from its first start to that completion), the technician takes a break of 15 minutes from that completion: during the break it is not offered work and starts no repair, and it is offered work again 15 minutes after the completion. Other than this, the technicians work through the day. Repairs are not interrupted.

**Repair time.** The repair (service) time of a job depends only on its type (see Input models). It is the same for every technician.

**Dispatch rule.** Whenever something happens (a job arrives, or a repair finishes), the free technicians are offered work in the order server 1, server 2, server 3. A free technician that is offered work takes one waiting job, chosen as follows:
1. If there is at least one waiting type-C job that this technician can repair, it takes the type-C job that has waited longest.
2. Otherwise it takes the waiting job that it can repair and that has waited longest.

"Waited longest" means the earliest arrival time; if two jobs have the same arrival time, the one with the lower id. A job's waiting time is measured from its arrival time. The technician starts the repair of the chosen job at that instant. A free technician that can take no waiting job stays free. The offer is made once to each free technician in the order above, at each instant where the rule applies. A technician that finishes a repair becomes free and is offered work in the same way.

**Order of processing at the same instant.** Events are processed one at a time in time order. If several events happen at the same instant, repair completions are processed first (in order of server number), then arrivals (in order of job id). After each event, the dispatch rule is applied.

**Window.** The simulation covers the window `[t_start, t_stop)`. The given state is taken at `t_start`; the dispatch rule is applied to that state at `t_start` (a free technician with a job it can repair starts it at `t_start`). Every event at a time `t` with `t_start <= t < t_stop` is processed. Events at `t_stop` or later are not processed.

**Outputs.** Computed over the window `[t_start, t_stop)`:
- `y1`: mean wait (start of repair minus arrival time) of the jobs that start repair in the window, including jobs that start at once (wait 0); NaN if no job starts in the window.
- `y2`: of the jobs that start repair in the window, the share started by Technician 3 (server 3); NaN if none start.
- `y3`: of the jobs that start repair in the window, the share whose wait is more than 15 minutes; NaN if none start.
- `y4`: the time-average number of jobs waiting (in the queue, not in repair) over the window, that is the integral of the number of waiting jobs over the window divided by the window length (`t_stop - t_start`).

### Input models

1. **Arrivals.** Poisson process with a separate rate per half-hour period (period 0 to 15). Family: Poisson process (exponential interarrival times). Within a period with rate `lambda_p` (jobs per minute), arrivals form a Poisson process with rate `lambda_p`. Fit one rate per period. When the arrivals of the whole period are not given (`fixed['arrivals']` is None), generate them from this process over the window.

2. **Job type.** Each arriving job is of type A, B or C with probability 1/3 each, independently. No parameters to fit.

3. **Repair (service) time.** Lognormal distribution, one per job type (A, B, C), the same for every technician. Family: lognormal. For type `k`, a service time is `exp(mu_k + sigma_k * Z)` with `Z` standard normal. Fit `mu_k` and `sigma_k` to all repairs of type `k` (all technicians, all days).

4. **Remaining service time of a job already in repair at `t_start`.** Only when its `total` is None: the job has elapsed service `e` (`elapsed`) and its type is `k`. Draw the total service time from the type-`k` lognormal conditioned on exceeding `e`, that is, the remaining service is the drawn total minus `e`. Use the conditional draw by inverse-CDF sampling: draw `u` uniformly on `[F_k(e), 1)` with `F_k` the lognormal CDF for type `k`, and the total is `F_k^-1(u)`. If `F_k(e)` is 1 (numerically), the remaining service is 0. If `total` is given, use it instead.

5. **Given service times.** If `fixed['service']` is given, the service requirement of each job a server starts at or after `t_start` is taken from its list in order; if a list runs out, draw further service times from item 3.

### Changes from the previous version

None (first version)

