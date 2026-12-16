I re-read `CLAUDE.md` from disk and re-read `sim/simulator.py` to compare it directly. Nothing differs, so the model stands as built and I made no code changes.

**Lines compared (System description vs `sim/simulator.py`)**
- L44: "If at that instant 8 customers are in the system … the customer **balks** … It never enters the queue." → `if n_in_system >= CAPACITY` (L184): balk, `n_balk += 1`, no queue entry. `CAPACITY = 8` (L13).
- L45: "joins the **tail** of the queue" → `queue.append` (L189).
- L50: "Server 1 … takes the customer at the **head** of the queue" → `server1_rule` pops index 0 (L148).
- L51: "at least **3** customers are waiting" → `S2_QUEUE_THRESHOLD = 3` (L14); checked in `server2_rule` (L152).
- L52–53: Server 2 checks only when it becomes free and when a customer joins → `server2_rule` called only in the Server 2 completion branch (L177–178) and after an arrival joins (L191).
- L54: "takes the customer at the **head** of the queue" → `queue.pop(0)` (L153).
- L55: no Server 2 check after Server 1 starts a customer → Server 1 rule (L176, L190) does not call Server 2 rule except as in L177–178 and L191.
- L56: idle servers wait for the next triggering event → checks run only inside the event loop (L168–191); no check at `t_start`.
- L60–63: completions before arrivals; Server 1 then Server 2 → completion loop over `(0, 1)` (L169), then arrival loop (L181), with Server 1 rule before Server 2 rule (L190–191).
- L64: start at `t` finishes at `t + s` → `"end": t + s` (L140).
- L70–72: outputs over `[t_start, t_stop)` → `dep_sum/dep_count` or NaN (L195), Server 2 busy overlap clipped to window (L197–202), `n_balk` (L185).
- L76: Poisson with rate `λ_p`, exponential interarrivals from `t_start` → `poisson_arrivals` (L109–119), `rate = params["arrival_rate"][period]` (L41).
- L78: lognormal service, drawn at start → `draw_service` (L54–60), `rng.lognormal(mu, sigma)`.
- L80: residual `u ~ U[F(e),1)`, total `F⁻¹(u)`, remaining `F⁻¹(u) − e` → `_residual_total` (L21–28); `end = t0 + (total − e)` (L92).
- L122: `total` given only when fixed; `None` → simulate → L85–86.
- L126: fixed arrivals, ids = position, arrivals before `t_start` skipped → `fixed_arrivals` (L99–107).
- L127: fixed service consumed in order, then simulated → `draw_service` (L56–59).
- L130–134: `events` and end `state` with `elapsed` up to `t_stop`, `total` filled, `ids` → L204–214.

**Files read since my previous message:** `builder/CLAUDE.md` (re-read from disk) and `builder/sim/simulator.py` (re-read to compare). I did not read `sim/fit.py`, `sim/params.json` or any file in `data/` this round.

READY FOR REVIEW — no changes this round. `sim/simulator.py` matches the current System description; `sim/fit.py` and `sim/params.json` are unchanged.