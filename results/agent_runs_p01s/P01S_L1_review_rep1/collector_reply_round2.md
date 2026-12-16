Round 2 is written: the Server 2 overflow threshold is now 3 waiting customers, not 5. The validation report's evidence is strong enough to change it, and the decision maker's note says the data take precedence.

**Why the change:** the report replays all 240 recorded periods with threshold 3 and reproduces the recorded events in 240 of 240. With threshold 5 it reproduces only 76 of 240. I checked the example the report cites (day 1, period 3, t = 3.419 min) in `events.csv`. The arriving customer starts on Server 2 with 2 already waiting, so 3 counting the arrival, and that matches the report.

**What changed in the builder's System description:** one line only. It now reads "at least 3 customers are waiting". The rest of the section is unchanged, and the headings are at the same offsets as before.

**Carried over with no change:**
- Capacity 8, Server 1's rule, the Server 2 check moments, and the processing order (including Server 1 first at ties). The report confirms these.
- The arrival model (Poisson with one rate per period) and the service model (lognormal, shared by both servers and all periods). The report finds both supported.

**Open:**
- The decision maker has not confirmed the threshold of 3. It is recorded as a decision under their note in `conversation.md`, and should be confirmed when they are available.
- The rule that checks Server 2 at `t_start` if it is idle is still untested by the data. I kept it, as the report says it is harmless.

**Files:**
- `spec/round2.md` holds the description, the changes and the open questions. Its description matches the builder file exactly.
- `conversation.md` and `log.md` have the round 2 entries.

I did not open the report's referenced `submission/` or `description/` paths. Those are not in my folder, and the report's evidence is enough for this change.

DESCRIPTION READY: round 2