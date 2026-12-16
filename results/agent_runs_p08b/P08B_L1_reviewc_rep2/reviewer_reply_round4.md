I wrote `reports/round4.md`. Round 4 overshoots the fix: with a 2-minute threshold, Standard callers now wait too little and Premium callers too long.

- **Wait tails:** Standard periods with a mean wait of 3 minutes or more are 5.9% in the model against 18% in the real log. Premium periods with a mean wait of 3 minutes or more are 18.5% against 13%. The real values fall between the round-3 threshold of 5 and the round-4 threshold of 2, so the period-level tails point to roughly 3–4 minutes.
- **Day-1 cases disagree:** at 118.01, Premium 64 is served while Standard 61 has waited 3.70 minutes, which rules out a threshold of 2. At 125.25, Standard 71 is served after 2.19 minutes while Premium 70 has waited 4.53, which rules out anything above 2.19. No single threshold fits both, so the rule itself may differ from the documented form.
- **Recommendation:** estimate the threshold from the full 15-day log by counting how many real Standard-versus-Premium choices each candidate value explains, then check the tails. The description still says 5 minutes and needs reconciling.

Balks and starts are unchanged from round 3, which is expected because the priority rule only changes who waits longest. The round-3 balk checks still hold.

I could not run the model. `fit.py` still reads `data/history.jsonl`, which is not in `data/`, so the service-time fit cannot be reproduced from the folder.

VERDICT: PROBLEMS FOUND