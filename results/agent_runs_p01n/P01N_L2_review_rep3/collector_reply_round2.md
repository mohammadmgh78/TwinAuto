Round 2 is written, with both report problems addressed. The builder's System description now has the new text, and `spec/round2.md`, `log.md` and `conversation.md` record the changes.

**What changed**
- **Server 2 threshold: 5 → 3 waiting.** The validation report replays all 240 recorded periods and gets an exact match only with threshold 3. The real log has Server 2 starting with 3 or 4 waiting and never with 2 or fewer. The check moments are unchanged.
- **Service: exponential → lognormal.** The fitted parameters are m = 0.3055 and s = 0.5523 on the log scale, the same for both servers and all periods. I re-checked the fit on the recorded service times: lognormal p = 0.27, gamma p = 0.002, Weibull p ≈ 0, exponential p ≈ 1e-242.
- **Remaining service of a customer already in service:** now a lognormal draw conditioned on exceeding the elapsed service time (inverse CDF on the interval above the elapsed time's CDF value), not Exp(μ).

**What did not change:** the arrival model, the order of processing at a shared instant, the outputs `y1`, `y2`, `n_balk`, capacity and balking, and the Server 1 rule. The report confirmed each of these.

**Decisions to confirm when the decision maker is back.** Both changes contradict `documents/user_prompt.md`. I took them under the standing note, because the report's evidence is clear. The decision maker should confirm both. The balk totals don't decide between the service shapes (130 vs 91 balks in free runs, against 114 real), so the case rests on the service-shape test and the exact replay.

DESCRIPTION READY: round 2