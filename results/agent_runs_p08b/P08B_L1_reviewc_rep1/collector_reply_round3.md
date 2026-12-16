Round 3 is prepared. The round 2 report's one problem is a balk gap, and the evidence points to the arrival input model rather than the service model.

**Diagnosis.**
- **Arrivals (the cause).** Real calls per half-hour period vary strongly over the day, with the same shape for both classes. Periods 3–5 and 9–12 carry about 380–400 calls each, against about 190 in periods 0, 1, 7, 14 and 15. Against a constant rate the chi-square is 245 for Premium and 254 for Standard on 15 df. The balks cluster in the same busy periods. The model's constant rate cannot produce that peak, so it balks too rarely.
- **Service (not the cause).** The reviewer suspected the service parameters. I checked: the `history.jsonl` fit in the description gives mu 0.9966 and sigma 0.5299, and the `events.csv` durations give 0.9958 and 0.5295. `params.json` matches the history fit, so I did not change the service model.

**What I changed in the builder's System description.**
- The arrival rate is now one constant rate per class and per half-hour period (`lambda_{c,p}`), instead of one rate per class for the whole day.
- The fit for each period is its call count over the 15 days, divided by 15 × 30 minutes. Balked calls are included.
- A window uses the rate of the period being simulated.
- The Logic line on rates and the *Changes from the previous version* line are updated to match. The diff against my pre-round-2 backup touches only those lines.

**Decision you should check.** Your `user_prompt.md` says each type's rate is the same all day. The data clearly contradicts that, so under `decision_maker_note.md` I followed the evidence and recorded it in `conversation.md`. If you overrule it, I can revert input model 1 and the Logic line.

**Not verified.** I cannot run the simulator, so I have not confirmed that per-period rates bring the balk counts to the real level. The next report will show that. I also did not adopt the reviewer's proposed refit of the service parameters, because the description's fit already gives the same values.

Records are in `spec/round3.md`, `log.md` and `conversation.md`.

DESCRIPTION READY: round 3