I re-read `CLAUDE.md` from disk. The System description is the same as in the previous round, so nothing differs and I made no code changes.

**Lines compared against `sim/simulator.py` (unchanged since I last verified it)**
- L44–46: balk at 8 in system, never enters the queue, balked customers not in queue → `n_in_system >= CAPACITY` branch (`simulator.py` L184–186).
- L45: joins the **tail** → `queue.append` (L189).
- L50: Server 1 takes the **head** → `server1_rule` / `queue.pop(0)` (L145–148).
- L51: Server 2 starts at **at least 3** waiting, queue count includes the new joiner → `S2_QUEUE_THRESHOLD = 3` (L14), `server2_rule` (L150–153), called after the join (L191).
- L52–53, L55–56: Server 2 checks only when it frees up and when a customer joins; idle servers wait for the next trigger → Server 2 rule called only at L177–178 and L191.
- L54: Server 2 takes the **head** → `queue.pop(0)` (L153).
- L60–63: completions before arrivals; Server 1 before Server 2 → L167–178 and L180–191.
- L64: start at `t` finishes at `t + s` → L140.
- L70–72, L131: outputs over `[t_start, t_stop)` → L195–204.
- L76: Poisson arrivals at `λ_p` from `t_start` → `poisson_arrivals` (L109–119), rate from `params["arrival_rate"][period]` (L41).
- L78: lognormal service drawn at start → `draw_service` (L54–60).
- L80: residual by conditional inversion `u ~ U[F(e),1)`, `F⁻¹(u) − e` → `_residual_total` (L21–28), `end = t0 + (total − e)` (L92).
- L122, L126–128: `total`, fixed arrivals, fixed service, ids → L63–125.
- L133–134: `events` and end `state` → L204–214.

**Files read since my previous message:** `builder/CLAUDE.md` (re-read from disk). I did not re-read `sim/simulator.py` this round; the comparison is against the version I verified in the round before, which has not been edited since.

READY FOR REVIEW — no changes this round. `sim/simulator.py`, `sim/fit.py` and `sim/params.json` are unchanged from the last build.