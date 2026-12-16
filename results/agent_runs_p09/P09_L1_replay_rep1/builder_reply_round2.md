I re-read CLAUDE.md from disk and compared it with the model. The System description changed in one place: Agent 3 now time-outs, and the model has been updated to match.

## What changed in the description

Compared against the earlier version, these lines differ:

- **Completion, Agent 3 (line 61):** before, with nobody waiting, Agent 3 "goes back to the back office at time t at once." Now: "Agent 3 stays on the phones as a free agent, and the time-out described below starts at time t."
- **Line 63:** Agent 3 leaves the phones "only by the time-out rule below" (was: "only by this rule").
- **New section "Time-out of Agent 3 on the phones" (lines 65–70):** if Agent 3 is free on the phones and no caller has started with it since its last completion t_c, it goes to the back office at t_c + 10. A caller arriving while Agent 3 is free and Agents 1 and 2 are busy starts with Agent 3. The time-out is processed in completion order, before arrivals at the same instant.

Unchanged, compared and kept as before: arrival rule (lines 51–54), Agents 1/2 completion (line 60), starting service (line 74), order of processing (lines 78–80), outputs (lines 86–89), and input models (lines 93–95). The data, the fitted parameters, and `fit.py` are unchanged, so `params.json` was not rewritten.

## What I changed in `sim/simulator.py`

1. An Agent 3 completion with nobody waiting leaves Agent 3 free on the phones and sets a time-out at t + 10. Any start with Agent 3 cancels the time-out.
2. When the time-out fires, Agent 3 goes to the back office. It is not recorded as an event, since the event types are only `arrive`, `start` and `depart`.
3. Arrival step 1 can now pick Agent 3 when it is free on the phones.
4. At the start of a window, Agent 3 is busy if it is serving. If it is not, it is on the phones free if `today['agents'][2]['last_completion'] + 10 >= t_start`, and otherwise in the back office. This is the one place the simulator now reads `today`. If `today` is missing, Agent 3 is treated as in the back office.

## Ambiguities I resolved

- **Timed-out vs. back office in `state`:** the output `state` has `None` for both a free Agent 3 on the phones and one in the back office, so the next window depends on `today` carrying `last_completion`.
- **Ties:** a time-out at the same instant as an arrival goes first. A time-out and a completion at the same instant are ordered by agent number. Ties are not expected in continuous times.

## Checks (debugging only)

`tmp/debug_sim.py` passes all checks:
- **Rule replay:** 300 random periods, replaying the stated rules and including the time-out.
- **Directed time-out cases:** an arrival before the time-out goes to Agent 3, and one after it queues.
- **Initial status from `today`:** a last completion at t = −5 keeps Agent 3 on the phones; one at −12 puts it in the back office.
- **Split windows:** a period run as [0,15) then [15,30) with `today` passed on matches the full run.
- **Made-up states:** 100 runs complete.

I did not compare outputs or events with the recorded data.

Files read since my previous message: `CLAUDE.md` (from disk, to compare the rules). I also re-ran `tmp/debug_sim.py`, which I wrote in this round.

READY FOR REVIEW. Summary: Agent 3 time-out rule added to `sim/simulator.py`. The initial state for Agent 3 is read from `today`. `fit.py` and `params.json` are unchanged.