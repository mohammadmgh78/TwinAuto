<!-- FEEDBACK -->
After each `READY FOR REVIEW`, the validation team runs your simulator against the historical data (days 1–15) and sends back the results of **subtrace-conditional validation**:

- **Eight configurations:** each of the three input processes (Premium arrivals, Standard arrivals, service durations) is either fixed to its historical values or simulated by your model. "Full replay" fixes all three; it is also run 100 times per period, so any other random elements in your model are included.
- **For each configuration and each output (y1, y2):** your simulator is run 100 times per historical period from the recorded start state. The recorded output's percentile among those runs is its PIT value. If the model is right, the PIT values are spread uniformly. The report gives the W₁ distance between the 240 PIT values and the uniform distribution, and a Holm-adjusted p-value. For a correct model, W₁ is typically around 0.02, and values above about 0.04 are unusual. Your `fit()` is rerun on resamples of the data, so that the p-values account for uncertainty in the fitted parameters.
- **Importance scores:** a regression tree attributes the misalignment to four sources: the **Premium arrivals** model, the **Standard arrivals** model, the **Service** model, and the **Logic** of your simulator. The scores are shares that sum to 1, so read them together with the W₁ values.

Use these results to decide what to examine and fix next.
<!-- NOFEEDBACK -->
After each `READY FOR REVIEW`, you will be asked to review your model and improve it if needed. You can check your model in any way you like using the data in this folder.
