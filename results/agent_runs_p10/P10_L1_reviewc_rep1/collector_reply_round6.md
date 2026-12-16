Round 6 is prepared, but the description's logic and input models are unchanged. I checked the round 5 report's Technician 3 problem and found no rule in the documents or the data that would fix it.

**What the round 5 report raised**

1. **Technician 3 share too high (28.2% in the model vs 25.0% in the data).** The report's suggested cause is that real repairs are shorter than the model's. The data don't support that. The repair-time fit from our `events.csv` (A 2.011, B 2.468, C 1.637) matches the reviewer's own `params.json` to three decimals. I left the repair-time rule alone.

2. **`params.json` not regenerated.** The fit is the builder's to run, and I cannot run it. The builder's `Changes` subsection is now `None`. The round 5 change to `fit.py` is already in the code, according to the report.

**The open question for the decision maker**

The real arrivals are A 38.7%, B 40.0% and C 21.4%. The documents say one third each. This is the one input I have found that could explain the Technician 3 gap, because type C is served by Technician 1 or 2. Testing that would need a simulation, which I cannot run, and I did not change the stated probabilities. The options are:
- keep one third (the current description);
- change Input model 2 to the data's mix (needs the decision maker's decision);
- test the data's mix in a later round (also needs their decision).

I also suggest the decision maker ask the builder to run `fit.py` on `data/` and report the values. If the values still match round 3, the builder has not run it.

**Files**

- `spec/round6.md`: description copy, changes and open questions.
- `log.md` and `conversation.md`: round 6 entries.
- `tmp/builder_CLAUDE_before_round6.md` and `tmp/sysdesc_r6.md`: working copies.

I am not ending with `NO CHANGE`, because the report raises problems that I answered rather than resolved. The description is complete as it stands.

DESCRIPTION READY: round 6