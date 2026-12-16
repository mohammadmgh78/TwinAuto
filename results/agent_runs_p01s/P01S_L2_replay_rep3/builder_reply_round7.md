I re-read `CLAUDE.md` and `sim/simulator.py` from disk and compared them line by line. The System description is unchanged, so no rebuild is needed.

**Lines compared**
- L44 (balk at 8 in system, never enters queue) → `simulator.py` L183–186, `CAPACITY = 8` (L13).
- L45 (joins the **tail**) → L189.
- L50 (Server 1 takes the **head**) → `server1_rule`, L145–148.
- L51 (Server 2 needs **at least 3** waiting, joiner counted) → `S2_QUEUE_THRESHOLD = 3` (L14), `server2_rule` L150–153, called after a join at L191.
- L52–53, L55–56 (Server 2 checks only when it frees and when a customer joins; idle servers wait for the next trigger) → Server 2 rule called only at L177–178 and L191.
- L54 (Server 2 takes the **head**) → `queue.pop(0)`, L153.
- L60–63 (completions before arrivals; Server 1 before Server 2) → L167–178 and L180–191.
- L64 (start at `t` finishes at `t + s`) → L140.
- L70–72 and L131 (outputs over `[t_start, t_stop)`) → L195–204.
- L76 (Poisson arrivals at `λ_p` from `t_start`) → `poisson_arrivals` L109–119, rate L41.
- L78 (lognormal service drawn at start) → `draw_service` L54–60.
- L80 (residual by conditioned inversion, `F⁻¹(u) − e`) → `_residual_total` L21–28, `end` L92.
- L122, L126–128 (`total`, fixed arrivals and service, ids) → L63–125.
- L133–134 (`events` and end `state`) → L204–214.

Nothing differs. I made no code changes.

**Files read since my previous message:** `builder/CLAUDE.md` and `builder/sim/simulator.py`.

READY FOR REVIEW — no changes this round. `sim/simulator.py`, `sim/fit.py` and `sim/params.json` are unchanged from the last build.