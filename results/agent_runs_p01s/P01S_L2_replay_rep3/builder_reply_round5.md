I re-read `CLAUDE.md` from disk. The System description is the same as in the last round, and the rules, input models and interface lines match the simulator code I compared then.

**Lines compared (no change since last round)**
- L44: balk when 8 are in the system; never enters the queue. Implemented as `n_in_system >= CAPACITY` → balk (`sim/simulator.py` L184–186).
- L45: joins the **tail** of the queue. Implemented as `queue.append` (L189).
- L50: Server 1 takes the **head**. Implemented as `queue.pop(0)` in `server1_rule` (L148).
- L51: Server 2 starts only when **at least 3** are waiting. Implemented with `S2_QUEUE_THRESHOLD = 3` (L14) in `server2_rule` (L152).
- L52–53, L55–56: Server 2 checks only when it frees up and when a customer joins; no check after Server 1 starts a customer; idle servers wait for the next trigger. Implemented in L177–178 and L191 only.
- L54: Server 2 takes the **head**. Implemented as `queue.pop(0)` (L153).
- L60–63: completions before arrivals; Server 1 before Server 2. Implemented in L167–178 and L180–191.
- L64: start at `t` finishes at `t + s`. Implemented as `"end": t + s` (L140).
- L70–72 and L131: outputs over `[t_start, t_stop)`. Implemented in L195–204.
- L76: Poisson arrivals at rate `λ_p`, drawn from `t_start`. Implemented in `poisson_arrivals` (L109–119).
- L78: lognormal service requirements drawn at start. Implemented in `draw_service` (L54–60).
- L80: residual service by conditional lognormal inversion. Implemented in `_residual_total` (L21–28) and `end = t0 + (total − e)` (L92).
- L122, L126–128: `total`/`arrivals`/`service` handling and ids. Implemented in L63–96 and L99–125.
- L133–134: `events` and end `state` with `elapsed` and `total`. Implemented in L204–214.

Nothing differs, so no changes to the model this round.

**Files read since my previous message:** `builder/CLAUDE.md` (re-read from disk). I did not re-read `sim/simulator.py` this round; it has not been edited since I last read it and compared it, so the comparison above is against that verified version.

READY FOR REVIEW — no changes this round. `sim/simulator.py`, `sim/fit.py` and `sim/params.json` are unchanged from the last build.