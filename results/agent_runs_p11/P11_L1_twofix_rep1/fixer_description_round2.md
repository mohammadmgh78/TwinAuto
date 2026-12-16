## System description

### Logic

**Entities and resources.** Patients. Three servers: the triage nurse (server 1), Doctor 2 (server 2) and Doctor 3 (server 3). Each server serves at most one patient at a time. Patient ids are 1, 2, 3, … in order of arrival within the day (`next_id` is the last id given so far).

**Queues.**
- Triage queue: first come, first served. Holds patients waiting for server 1.
- Doctor queue: holds patients waiting for server 2 or server 3. Order of service from the doctor queue (at the moment a doctor takes a patient, with wait = now − `q`): first, every patient who has waited more than 30 minutes (wait > 30), of either class, in order of longest wait (earliest `q`) first; then the urgent (`U`) patients who have waited 30 minutes or less, longest wait first; then the routine (`R`) patients who have waited 30 minutes or less, longest wait first.

**Events.**
1. Arrival. A new patient is created with the next id and arrival time = now. Its class is `U` or `R` (input model below). It joins the triage queue at now (its `q` = now).
2. Triage end (server 1 finishes a patient). The patient leaves server 1 and joins the doctor queue at that moment (its `q` = now). Server 1 becomes free.
3. Consultation end (server 2 or server 3 finishes a patient). The patient leaves the system. That server becomes free.

**Starting service (dispatch rule).** Whenever something happens (an arrival, a triage end or a consultation end), and also at `t_start` before the first event, the free servers are offered patients in this order: server 1, then server 2, then server 3.
- Server 1 (triage nurse), if free and the triage queue is not empty: takes the first patient in the triage queue and starts triage on it at now. Its triage service requirement is drawn (input model below).
- Server 2 or server 3, if free and the doctor queue is not empty: takes the first patient in the doctor queue by the ordering above and starts a consultation at now. Its consultation service requirement is drawn (input model below). Record the wait = now − `q`.
- A free server that cannot take a patient stays free. Servers 2 and 3 never take patients from the triage queue; server 1 never takes patients from the doctor queue.
- Once started, service is never interrupted. No patient leaves without being seen; there is no limit on either queue.

**Order of processing.** Events are processed one at a time in time order. At each event, the event's own change is made first (for a triage end: the patient joins the doctor queue and server 1 becomes free; for a consultation end: the patient leaves and its server becomes free; for an arrival: the patient joins the triage queue), and then the free servers are offered patients in the order server 1, server 2, server 3 as above. Events at the same time are processed in this order: consultation ends (server 2, then server 3), then triage ends, then arrivals (in id order). After one event is fully processed (including all offers), the next event is taken.

**Simulation window.** Simulate the given state at `t_start`: first apply the dispatch rule to the given state (so a free server with a waiting patient starts it at `t_start`), then process events with `t_start ≤ t < t_stop` in time order. Every consultation or triage start at or after `t_start` counts as a start in the window. Events at `t_stop` or later are not processed. Each triage or consultation that is still in progress at `t_stop` is kept in the returned state with its `elapsed` value.

**Outputs** (computed over the window `[t_start, t_stop)`):
- `y1`: mean of `wait` (= start time − `q`, the time spent in the doctor queue) over all consultations that start in the window; NaN if none start.
- `y2`: the same mean, over routine (`R`) patients who start a consultation in the window; NaN if none start.
- `y3`: among the patients who start a consultation in the window, the share whose `wait` is strictly more than 30 minutes; NaN if none start.
- `y4`: time-average number of patients in the doctor queue over the window, i.e. the integral of the doctor-queue length over `[t_start, t_stop)` divided by `t_stop − t_start`.

### Input models

1. **Arrivals.** A Poisson process. The rate is separate for each of the 16 half-hour periods (period index 0–15): within period `p` the arrivals form a Poisson process with rate `λ_p` per minute, and the window of a call uses the rate of its `period`. Fit one rate per period. When `fixed['arrivals']` is None, draw arrivals from `t_start` to `t_stop` with this process; arrivals before `t_start` are already in `state` and are not drawn.
2. **Class of an arriving patient.** Each arriving patient is urgent (`U`) with probability `p`, otherwise routine (`R`), independently of everything else. One value of `p` for all periods. Family: Bernoulli. Fit `p` as the share of urgent patients.
3. **Triage service requirement.** Lognormal, one distribution for all patients (both classes, all periods). Family: lognormal. Fit its parameters from all triage service times.
4. **Consultation service requirement.** Lognormal, one distribution for all patients, the same for urgent and routine patients and for all periods. Family: lognormal. Fit its parameters from all consultation service times.
5. **Remaining service of a patient already in service** (when `total` is None in `state`): the patient's service requirement is a lognormal of the same family as its kind (triage distribution for server 1, consultation distribution for servers 2 and 3) drawn conditional on exceeding the elapsed service `elapsed`; the remaining service is that draw minus `elapsed`. If `total` is given, use it and draw nothing. A remaining service of 0 means the service ends at `t_start`.
6. **Given service lists** (`fixed['service']` not None): for each server, use the given service requirements in order for the patients that server starts at or after `t_start`; if a list runs out, draw the rest from the distribution of that server's kind (items 3 and 4).

### Changes from the previous version

None (first version).

