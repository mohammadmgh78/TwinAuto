Round 4 is prepared. Stage 1 passes again, and stage 2 rejects one configuration (arrivals and service both simulated, W 0.3278 against a bound of 0.3102, p 0.030).

**What the report shows**
- Importance shares are now arrivals 75.9%, service 16.6%, logic 7.5%. Service is no longer the main problem: the round 3 change brought it down from 82.4%, and configuration 3 passes.
- Arrival counts clearly vary by half-hour period, from about 10 calls per period in period 0 to about 24 in period 11. The homogeneity test over periods gives χ² = 326 on 15 df. The prompt says the rate is the same all day, so this is a contradiction with the documents.
- Within-period variance is close to the mean, so a Poisson process per period still fits well.

**What I changed** (only the arrival input model, and the Changes section, in the builder's `System description`)
- **Arrivals:** a separate constant Poisson rate λ_p for each of the 16 half-hour periods, the same on every day. Each rate is fitted from the arrivals in that period over all 15 days. Generated arrivals use the rate of the `period` being simulated.
- Service and the logic are unchanged. The builder file has CRLF line endings and unchanged headings, and I checked that only the section changed.

**Decisions to confirm**
- Under `decision_maker_note.md`, I overrode the prompt's "same rate all day" on the evidence and recorded it in `conversation.md` for the decision maker.
- I did not add a per-day rate. Daily totals vary a bit more than Poisson (variance 340 against mean 263), but with 15 days that is not clearly significant. It is listed as an open question in `spec/round4.md`.

**Files:** `spec/round4.md`, plus new entries in `log.md` and `conversation.md`. The analysis script is `tmp/arr_r4.py`.

Note: `log.md` and `conversation.md` show as changed on disk. My edits rewrote them with LF line endings, so the change is only in line endings. The earlier entries are still there.

DESCRIPTION READY: round 4