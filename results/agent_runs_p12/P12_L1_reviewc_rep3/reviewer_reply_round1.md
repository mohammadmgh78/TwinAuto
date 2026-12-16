I wrote the round-1 report to `reports/round1.md`. The verdict is **PROBLEMS FOUND**.

The main problem is that the model starts picking too early. In the real data, most orders that arrive while a picker is idle wait about exactly 6.0 minutes before picking starts. The model starts them at once, with zero wait.

- **Real system:** day 1 orders 1–6 and day 3 orders 1–6, 8, 9, 11, 12 and 15 each wait 6.00 minutes with a picker free.
- **Model:** `offer` in `simulator.py` starts an order as soon as a picker is free, so its waits are near zero.
- **Outputs:** the real y1 (mean pick wait) is about 4.4–7 in most periods, against about 0–2 in the model. The real y4 (queue) is about 0.7–3, against about 0–0.5 in the model.

The exact rule is not settled. Some real waits are not 6 minutes (day 1 order 7 waited 1.8, day 3 order 7 waited 3.5, and day 1 order 9 waited 0). So the report asks the collector to check every start against its arrival across all 15 days before writing the rule. I could not run code, so these counts come from reading the event log and the output table.

The report also notes one unverified point: `fit.py` reads `history.jsonl`, which is not in `data/`, so I could not confirm that `params.json` was fitted from the data in this folder.