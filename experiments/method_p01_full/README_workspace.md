# P01 full workspace

Two agent folders, one agent in each, plus `true_model/`. Open each in its own VS Code window (`code -n <folder>`), never the parent folder.

| Folder | Agent | Reads | Writes |
|---|---|---|---|
| `builder/` | Writes the simulator exactly as the System description in its `CLAUDE.md` says, fits the input-model parameters, and makes the simulator record its events and states. It never tests the model | its `CLAUDE.md`, days 1–15 with the event log, `feedback/` | `sim/` |
| `test/` | Tests the builder's `sim/`: step replay of the logic, then subtrace-conditional tests of the input models. It never fixes the model | the builder's `sim/` and `data/` (copied by `run_test.py`), all 30 days with the event log | `reports/<round>/`; with `--deliver`, `builder/feedback/<round>.md` |
| `true_model/` | none (for you only) | | `true_description.md`: the true system (Server 2 threshold 3) and the true input models |

The builder's System description has the Server 2 threshold at **5**, so there is a logic fault for the test to find. You fix it by editing the System description yourself.

## One round

1. **Builder:** "Read CLAUDE.md and build." It ends with `READY FOR REVIEW`.
2. **Test:** "Run round 1 and deliver it." (`python -I run_test.py --round 1 --deliver`). The report has two parts:
   - **Part 1, logic (step replay):** mismatches per component (admission, queue discipline, Server 1, Server 2, timing, bookkeeping), the states where they occur, and examples;
   - **Part 2, input models (subtrace-conditional):** W, the 95% value if the model were correct, Holm p-values and importance shares.
3. **Builder:** "The round 1 report is in feedback/round1.md. Read it." If Part 1 points at a rule that the System description states, the builder reports it and does not change it; you decide whether to edit the System description.
4. Repeat. To finish, check the held-out days in `test/` (never delivered): `python -I run_test.py --tag final --split certify --seeds 5`.

Part 1 alone is fast: `python -I run_test.py --round 1 --only replay`.

## Starting over

From this folder: `python -I reset.py` (or `--dry-run` first). It deletes everything in `builder/sim`, `builder/tmp`, `builder/feedback`, `test/reports`, `test/submissions` and `test/tmp`, and clears the agents' Claude Code memory files for these folders. The `CLAUDE.md` files, the data, the test engine and `true_model/` are never touched.
