<!-- FEEDBACK -->
After each `READY FOR REVIEW`, the validation team runs your simulator against the historical data (days 1–15) and sends back the results of **subtrace-conditional validation**:

- **Seven configurations:** each of the three input processes (Premium arrivals, Standard arrivals, service durations) is either fixed to its historical values or simulated by your model, with at least one simulated.
- **For each configuration and each output (y1, y2):** your simulator is run 100 times per historical period from the recorded start state. The recorded output's percentile among those runs is its PIT value. If the model is right, the PIT values are spread uniformly. The report gives the W₁ distance between the 240 PIT values and the uniform distribution, and a Holm-adjusted p-value. For a correct model, W₁ is typically around 0.02, and values above about 0.04 are unusual. Your `fit()` is rerun on resamples of the data, so that the p-values account for uncertainty in the fitted parameters. The whole validation is repeated 3 times with different random seeds and the results are averaged; the range across the 3 runs is shown, because single runs can vary noticeably.
- **Importance scores:** a regression tree attributes the misalignment to four sources: the **Premium arrivals** model, the **Standard arrivals** model, the **Service** model, and the **Logic** of your simulator. The scores are shares that sum to 1, so read them together with the W₁ values.

Use these results to decide what to examine and fix next.
<!-- NOFEEDBACK -->
After each `READY FOR REVIEW`, you will be asked to review your model and improve it if needed. You can check your model in any way you like using the data in this folder.
<!-- FEEDBACK_ADAPT -->
After each `READY FOR REVIEW`, the validation team runs your simulator against the historical data (days 1–15) and sends back the results of **subtrace-conditional validation**:

- **Seven configurations:** each of the three input processes (Premium arrivals, Standard arrivals, service durations) is either fixed to its historical values or simulated by your model, with at least one simulated.
- **One joint test of both outputs per configuration:** your simulator is run 100 times per historical period from the recorded start state. The recorded pair (y1, y2) is converted to a pair of PIT values (y1's percentile among the runs, then y2's percentile given y1). If the model is right, the 240 PIT pairs are spread uniformly over the unit square. The report gives W₂, the distance between the PIT pairs and that uniform spread, next to the value W₂ would reach only 5% of the time if your model were right ("95% if correct"), and a Holm-adjusted p-value. Your `fit()` is rerun on resamples of the data, so that the p-values account for uncertainty in the fitted parameters. The validation is repeated 3 times with different random seeds and averaged; the range is shown.
- **Importance scores:** a regression tree attributes the misalignment to four sources: the **Premium arrivals** model, the **Standard arrivals** model, the **Service** model, and the **Logic** of your simulator. The scores are shares that sum to 1, so read them together with the W₂ values.

**How to use the feedback.** The operations manager's description may be wrong or incomplete. Any test with a Holm-adjusted p-value below 0.05 means your model does not match the real system, and you must fix it:

1. Rank the four sources by importance score and examine the top-ranked one first: for an arrivals or service source, re-examine that input model; for **Logic**, re-examine the simulator's rules (routing, priorities, cutoffs), even those stated in the description.
2. From this point on you may use all the data in this folder, including the event log, to investigate and correct that part, even if it contradicts the description.
3. Change what the evidence supports, then send `READY FOR REVIEW` again. If the next results still reject, move to the next-ranked source.

Keep iterating until **no test is rejected**. Only then end with `FINAL`.
