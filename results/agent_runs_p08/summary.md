# P08 case 1: results (two runs per approach)

| | A run 1 | A run 2 | B run 1 | B run 2 |
|---|---|---|---|---|
| Final rule | exact | exact | random choice at 2–5 min | random choice, more parts |
| Patience | per type (right) | per type (right) | per type (right) | per type (right) |
| Own verdict | clean | clean | "no problem found" | never clean (8 rounds) |
| Rounds | 4 | 3 | 3 | 8 (limit) |
| **Held-out tests rejected (of 32)** | **0** | **0** | **1** | **0** |
| Tests rejected, days 1–15, final model | 0 | 0 | 0 | 3 |
| Held-out logic mismatches | 0 | 0 | 162 | 174 |
| Cost | $0.62 | $0.32 | $0.36 | $1.49 |
| Time | 31.0 min | 27.4 min | 26.1 min | 44.2 min |
| Total tokens (input + output + cache) | 9.25 M | 5.17 M | 7.44 M | 22.29 M |
| Output tokens | 146 k | 136 k | 191 k | 292 k |
| Tool calls | 97 | 71 | 130 | 233 |

Total cost of the four runs: $2.79.

## How the runs went

- Our framework, both runs: round 1 test showed 356 wrong type choices; the report's pair table picked Standard wait x
  "Premium starts since the last Standard hang-up"; the collector found the 2-minute cutoff after a Standard hang-up. Once
  the logic was right, the output tests rose from 10–12 to 21–25 rejected: the two errors had partly cancelled, and the
  patience error now showed on its own. The collector then fitted patience per type. Run 1 needed one more round.
- LLM review, both runs: the reviewer saw that Standard customers are often taken before 5 minutes, and that patience
  differs by type. Patience was fixed correctly in round 2. For the rule, collectors wrote a probability of taking Standard
  between 2 and 5 minutes. Run 1's reviewer then passed it; run 2's reviewer kept finding differences, and the collector
  kept adding parts to the probability until the round limit.

## What this shows

- By the agreed accuracy measure (held-out tests rejected), the four final models are almost the same: 0, 0, 1, 0 of 32.
  The random rules match the outputs; only step replay shows they are wrong (about 170 wrong decisions held out).
- Our framework cost less in one run and more in the other; median $0.47 against $0.93 for LLM review, which had the most
  expensive run ($1.49) and the longest (44 min).
- Two runs per approach; the results show how they behave, not a reliable difference.
- Isolation: no terms from our method in any LLM review transcript; no agent read outside its allowed folders.

## LLM judge score against the true system (out of 10; no new runs)

Three blind Haiku judges per final model, given the true specification and the model's code and fitted parameters
(see `judge/README.md`). All three judges gave the same score to every model.

| | A run 1 | A run 2 | B run 1 | B run 2 |
|---|---|---|---|---|
| **Judge score (of 10)** | **10** | **9.5** | **8** | **7.5** |
| Routing (of 3) | 3 | 3 | 1 | 1 |
| Input models (of 6) | 6 | 6 | 6 | 6 |
| Mechanics (of 1) | 1 | 0.5 | 1 | 0.5 |

Unlike the rejected-tests measure, the judge score separates the approaches: every input model is right in all four
runs, and the difference is the routing rule (the exact rule for A, a random stand-in for B).
