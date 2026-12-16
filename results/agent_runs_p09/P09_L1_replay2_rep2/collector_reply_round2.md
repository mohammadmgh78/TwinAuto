Round 2 is written. Two things in the round 1 report needed changing, and the decision maker's note let me follow the evidence on both.

**What the report showed**
- **Part 1 (logic):** 133 mismatches, all in one place. Agent 3 was the only free agent and one caller was waiting. The real system started that caller with Agent 3 and the model did not.
- **Part 3 (input streams):** all three service streams were rejected. Agent 3's calls average 6.09 min against 3.04 for Agents 1 and 2, and the one shared lognormal gave about 3.4 for everyone.
- **Part 2:** not used for changes, because Part 1 mismatches mix logic and input errors.

**What I checked in the data** (`tmp/diag_a3_stay.py`, `tmp/diag_cutoff.py`)
- Agent 3 takes a waiting caller, or a fresh arrival while Agents 1 and 2 are busy, only within about 10 minutes of his last completion. All 122 such arrivals with a gap of 8 minutes or less were taken by Agent 3. The largest gap with a take is 9.72 min, and the smallest gap without one is 10.02 min.
- The threshold rule for four or more waiting is unaffected. The report shows no mismatch there.

**What changed in the System description**
1. **Agent 3 stays on the phones for 10 minutes after a completion with nobody waiting.** He returns to the back office at completion + 10 unless a call starts first. This overrides "goes back at once" in your document. I used 10 minutes as the constant, within the data bound.
2. **One lognormal per agent** (agents 1, 2 and 3, each with its own parameters). The family stays lognormal. This overrides "one lognormal for all agents". I chose one parameter pair per agent rather than pooling Agents 1 and 2, which look alike.
3. The timed return of Agent 3 is processed with the completions, before arrivals at the same instant.

Both overrides are recorded in `conversation.md` as taken under the note, with the evidence.

**Still my choices, open for the decision maker:** the exact 10-minute constant, the same-instant order, whether the four-caller count includes the arriving caller, and the remaining-service draw for calls already in service.

Files: the builder's `## System description` (only that section changed, read back and checked), `spec/round2.md`, `log.md` and `conversation.md`.

DESCRIPTION READY: round 2