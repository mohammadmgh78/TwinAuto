Round 4 is prepared. The round 3 logic is clean, but the input-model tests still fail, and the cause is patience.

**What the round 3 report showed**
- Part 1: 0 mismatches, no errors. The logic now matches the real system in every recorded state.
- Part 2: rejected tests in every configuration that simulates patience. Y3 (Premium hang-up share) fails everywhere with p = 0.008. In the one configuration with arrivals and service both fixed to history, y1 to y4 all fail, so patience is the only simulated input there and the cause.
- The mean PIT values point in opposite directions by type. The model overpredicts Premium hang-ups (y3 mean PIT 0.41) and underpredicts Standard hang-ups (y4 0.59).

**What the data showed (diagnosis only)**
- Patience is a Weibull per type, with a censored fit because only hang-ups show an exact patience. Premium scale is about 11.6 min and Standard about 4.5 min. Both shapes are about 2.45, so the difference is in the scale.
- Separate per-type fits beat the common fit by 148 log-likelihood units.
- Patience does not vary by period within either type (LR p = 0.95 for Premium, 0.22 for Standard).

**What I changed**
- The builder's Patience bullet now has one Weibull for Premium and a separate Weibull for Standard. Each is fitted with right-censoring for customers who started service or were still waiting at day end. The parameters are the same in every period and on every day.
- The documents say one Weibull shared by both types. The report and the data contradict that, so I recorded the decision in `conversation.md` as taken under the decision maker note.
- Logic, the Weibull family, and the arrival and service families are unchanged. Nothing in the report points to them.
- I checked that the builder's System description matches `spec/round4.md`.

**Still open for the decision maker**
1. Patience by type: the documents say one shared Weibull; the data say separate scales. Keep the separate scales?
2. The hang-up route in choice rule 2 (2-minute wait plus a Standard hang-up in the last 10 minutes). It fits all 1050 choices, but the documents do not mention hang-ups.
3. Order of simultaneous events (completion, hang-up, call); still provisional and untested.
4. Whether patience and service of customers already in the system are drawn conditionally on survival; still untested.

Files: `spec/round4.md`, `log.md`, `conversation.md`, and the diagnosis scripts `tmp/patience_fit.py` and `tmp/patience_period.py`.

DESCRIPTION READY: round 4