The rebuild is done. I changed only the service-requirement fit and the service draws, as the "Changes from the previous version" subsection lists.

**Files read since my last message:** `CLAUDE.md` (from disk), `sim/fit.py`, `sim/simulator.py`. I also listed the `sim/` folder.

**What changed**

- **`sim/fit.py`:** the service data is now split into servers 1–2 and server 3. The fit returns `service_mu12` (mean log-service for servers 1 and 2), `service_mu3` (mean log-service for server 3) and `service_sigma`. Sigma is the common MLE: the root of the pooled squared deviations of each log from its own group mean, divided by the count. The old `service_mu` key is gone. The arrival fit and the zero-service exclusion are unchanged.
- **`sim/simulator.py`:** `_Run` takes `mu12` and `mu3` and stores a per-server dict `self.mu`. Both draw sites use it: the `t_start` draw for a caller in service with `total` None uses the log-mean of the server it is on, and so does the in-window draw in `draw_service`. `simulate_period` reads the new keys. Dispatch, events and outputs are untouched.

**Run results**

- `fit` on `data/` wrote `sim/params.json`: λ = 0.5479 calls/min, μ₁₂ = 0.9725, μ₃ = 1.6520, σ = 0.4768. There were 3,448 service starts on servers 1–2 and 496 on server 3, with no zero-service exclusions.
- One `simulate_period` call on the first recorded state (`data/history.jsonl`, line 1), with `record=True` and no fixed inputs, ran without error. It returned `y` as a 4-tuple, 45 events, and `state` and `inputs` with the required keys.

I did not compare outputs or events with the recorded values. The check script is in `tmp/check_run.py`.

READY FOR REVIEW