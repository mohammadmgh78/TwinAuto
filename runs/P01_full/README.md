# P01 full workspace

Three agent folders, one agent in each, plus `true_model/`. Open each in its own VS Code window (`code -n <folder>`), never the parent folder.

| Folder | Agent | Reads | Writes |
|---|---|---|---|
| `collector/` | Talks with you (the decision maker), reads the documents and the validation reports, and decides what the model is: the logic, the stochastic components and the distribution family for each | `documents/` (your prompt and any other documents), days 1–15 with the event log, `from_test/`, your answers | the `## System description` section of `builder/CLAUDE.md`; its own `spec/round<k>.md`, `conversation.md`, `log.md` |
| `builder/` | Builds the simulator exactly as the System description says, fits the input-model parameters, and makes the simulator record its events and states. Nothing else | its `CLAUDE.md`, days 1–15 | `sim/` |
| `test/` | Tests the builder's `sim/`: step replay of the logic, then subtrace-conditional tests of the input models. It never fixes the model | the builder's `sim/` and `data/` (copied by `run_test.py`), all 30 days with the event log | `reports/<round>/`; with `--deliver`, `collector/from_test/<round>.md` |
| `true_model/` | none (for you only) | | `true_description.md`: the true system (Server 2 threshold 3) and the true input models |

The builder never sees the validation reports; the collector decides what changes. The collector does not reconstruct the logic from the event log on its own: changes to the logic come from you or from a validation report.

## One round

1. **Collector:** "Read CLAUDE.md and prepare round 1." It asks you questions, writes the builder's System description and ends with `DESCRIPTION READY: round 1`.
2. **Builder:** "Read CLAUDE.md and build." It ends with `READY FOR REVIEW`.
3. **Test:** "Run round 1 and deliver it." (`python -I run_test.py --round 1 --deliver`). The report has two parts:
   - **Part 1, logic (step replay):** mismatches per component (admission, queue discipline, Server 1, Server 2, timing, bookkeeping), the states where they occur, and examples;
   - **Part 2, input models (subtrace-conditional):** W, the 95% value if the model were correct, Holm p-values and importance shares.
4. **Collector:** "The round 1 report is in from_test/round1.md. Prepare round 2." It discusses the report with you and revises the description, or ends with `NO CHANGE`.
5. Repeat steps 2–4. To finish, check the held-out days in `test/` (never delivered): `python -I run_test.py --tag final --split certify --seeds 5`.

Part 1 alone is fast: `python -I run_test.py --round 1 --only replay`.

## Starting over

From this folder: `python -I reset.py` (or `--dry-run` first). It deletes everything in `collector/spec`, `collector/from_test`, `collector/tmp`, `builder/sim`, `builder/tmp`, `test/reports`, `test/submissions` and `test/tmp`; resets `collector/log.md` and `collector/conversation.md`; replaces the builder's System description with a placeholder for the collector; and clears the agents' Claude Code memory files for these folders. The other `CLAUDE.md` text, `collector/documents/`, the data, the test engine and `true_model/` are never touched.
