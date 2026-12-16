I re-read `CLAUDE.md` and `sim/simulator.py` from disk. The System description is unchanged, and the model already implements it, so I made no changes.

**Lines compared**
- L44, "If at that instant 8 customers are in the system … the customer **balks** … It never enters the queue." → `simulator.py` L183–186, `CAPACITY = 8` (L13).
- L45, "joins the **tail** of the queue" → L189.
- L50, "It takes the customer at the **head** of the queue" → `server1_rule`, L145–148.
- L51, "at least **3** customers are waiting … The queue count includes a customer who has just joined" → `S2_QUEUE_THRESHOLD = 3` (L14), `server2_rule` L150–153, called after a join at L191.
- L52–53 and L55–56, Server 2 checks only when it frees up and when a customer joins; idle servers wait for the next trigger → Server 2 rule called only at L177–178 and L191.
- L54, "it takes the customer at the **head** of the queue" → `queue.pop(0)`, L153.
- L60–63, completions before arrivals; Server 1 before Server 2 → L167–178 and L180–191.
- L64, "finishes at `t + s`" → L140.
- L70–72 and L131, outputs over `[t_start, t_stop)` → L195–204.
- L76, Poisson arrivals at `λ_p` from `t_start` → `poisson_arrivals` L109–119, rate L41.
- L78, lognormal service drawn at start → `draw_service` L54–60.
- L80, residual by conditioned inversion, `F⁻¹(u) − e` → `_residual_total` L21–28, `end` L92.
- L122 and L126–128, `total`, fixed arrivals, fixed service, ids → L63–125.
- L133–134, `events` and end `state` → L204–214.

Nothing differs.

**Files read since my previous message:** `builder/CLAUDE.md`, `builder/sim/simulator.py`.

READY FOR REVIEW — no changes this round. `sim/simulator.py`, `sim/fit.py` and `sim/params.json` are unchanged from the last build.