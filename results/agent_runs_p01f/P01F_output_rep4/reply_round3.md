I've lowered Server 2's threshold again, from 4 to 3 waiting customers. That's the only change this round.

**Files read since my last message:** `feedback/round2.md`, `CLAUDE.md` (re-read from disk; I checked the System description section), and `sim/params.json` (through the debug runs).

**CLAUDE.md compared with the model:** the System description is word-for-word the same as in rounds 1 and 2, and it still says "at least 5 customers are waiting". So the only difference between the text and `sim/` is the threshold, which I lowered on purpose from the feedback (5 → 4 in round 2, now 3). Everything else matches the text: capacity 8 and balking, one first-come-first-served queue, non-preemptive service, Server 1 checked when a customer joins or Server 1 finishes, Server 2 checked only when it finishes or a customer joins, the order at the same instant, and all three input models.

**What the round-2 feedback shows:** going from 5 to 4 helped in every configuration, but the model is still off in the same direction:
- **y2:** mean PIT is 0.58, 0.59 and 0.64 (it was 0.66–0.74), and W is 0.078–0.138 (was 0.16–0.24). The model still underpredicts how busy Server 2 is.
- **y1:** mean PIT is 0.36, 0.27 and 0.35 (was 0.23–0.30), and W is 0.14–0.23 (was 0.20–0.27). The model still overpredicts time in system.
- **Importance scores:** logic still accounts for 0.83 of the y1 misfit and 0.88 of the y2 misfit.

**Rule changed:** Server 2 now starts a customer when it is idle and at least **3** customers are waiting, down from **4** in round 2 (5 in the original text). The check moments are unchanged. As in round 2, I chose the step from the direction of the feedback and did not tune it against the history.

**Where it changed:** `"s2_threshold": 3` in `sim/fit.py:42`, with a comment giving the history of the change. `sim/params.json` is regenerated, and the simulator's fallback default and docstring are updated (`sim/simulator.py:8-9`, `:54`).

**Debug check:** in a made-up scenario, Server 2 started as soon as 3 were waiting. It started again when it finished with 3 waiting, and stayed idle when it finished with 2.

The service share of the y1 misfit rose from 0.07 to 0.17. The service model still follows the description, and the feedback doesn't yet point to a specific service problem, so I left it alone.

READY FOR REVIEW
Summary: Lowered Server 2's threshold from 4 to 3 waiting customers. Round 2 moved y1 and y2 toward the history, but y2 was still underpredicted (mean PIT 0.58–0.64) and y1 overpredicted (0.27–0.36), with logic the main cause. Everything else is unchanged and matches the System description.