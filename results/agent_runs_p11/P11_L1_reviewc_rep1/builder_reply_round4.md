The rebuild is done. Both changes from the "Changes from the previous version" subsection are in place, and nothing else was touched.

**Files read since my last message:** `builder/CLAUDE.md`, `builder/sim/fit.py`, `builder/sim/simulator.py`, `builder/sim/params.json` (listed by Glob only, not read), and `builder/data/history.jsonl` (first line only, for the single check run). The check script is `builder/tmp/run_once.py`.

**What changed**

- **`sim/fit.py`**: added the shape `j` of the period factor `F`, using the moment rule. For each record, `E = (T[d]/μ)·30·λ_p`, `R = Σ(n−E)²/E / (days·16 − 30)`, and `j = (μ/16)/(R−1)`. The result is stored as `params['j']`. The service-requirement source was already `starts` in `history.jsonl`, so no change was needed there.
- **`sim/simulator.py`**, in `_make_arrivals`: after drawing `D` as before, the period factor `F` is drawn in every call from Gamma(shape `j + N_p`, rate `j + D·λ_period·t_start`), where `N_p` counts today's arrivals with `0 ≤ t < t_start`. The arrival rate is now `D·F·λ_period`.

**Choices I made**

- If `R ≤ 1`, the rule gives no positive `j`. In that case I set `j = 1e6`, which makes `F` essentially 1. This guard is not in the description. It did not trigger on `data/`, where `j` = 7.595.
- The `E[d,p] = 0` case is skipped in the sum, since such a period has no arrivals to contribute. It does not occur on `data/`.

**Results of the required runs**

- `fit.py` on `data/` saved `sim/params.json`. Fitted values: `k` = 47.27, `j` = 7.595, `p_urgent` = 0.284, `n_days` = 15.
- `simulate_period` on the first recorded state (period 0 of day 1), `record=True`, ran without error. It returned `y`, `events` (16 entries), `state` (keys `next_id`, `triage_queue`, `doctor_queue`, `servers`) and `inputs` (`arrivals`, `service`) in the required format. I did not compare the outputs with the record.

READY FOR REVIEW