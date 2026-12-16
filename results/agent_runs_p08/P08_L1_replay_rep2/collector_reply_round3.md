Round 3 is written. Part 1 of the round 2 report is clean, but Part 2 rejects the patience model, so I changed the description.

**What the report showed**
- **Part 1 (logic):** 0 mismatches in every component and no simulator errors. The logic is unchanged.
- **Part 2 (input models):** rejected tests for y3 in every configuration, for y4 in most, and for y1 when arrivals and service are fixed to the history. Every configuration simulates patience, so the patience model is the suspect. y2 is not rejected anywhere.

**What I found in the data**
I fitted a censored Weibull to the patience of each type. The data cover all arrivals from days 1–15.
- Premium: shape 2.45, scale 11.6 minutes. Hang-up share 2.3%.
- Standard: shape 2.47, scale 4.5 minutes. Hang-up share 10.9%.
- A single pooled Weibull is rejected decisively (likelihood-ratio p ≈ 6e-65).

This matches the direction of the Part 2 failures. The pooled model overpredicts Premium hang-ups (y3 mean PIT 0.42) and underpredicts Standard hang-ups (y4 mean PIT 0.56).

**What I changed**
- Input model 2: the family stays Weibull, but there is now one Weibull per type, each with its own shape and scale. The documents said one Weibull for both types. The standing note lets me follow the evidence, and I recorded this in `conversation.md`.
- Rule 1 (the 2-minute / 10-minute threshold from round 2) is unchanged, because the report gives no reason to change it.

**Open points for the decision maker**
- The two shapes are almost equal (2.45 and 2.47). The data do not show whether they should be shared. I kept them separate.
- The round 2 threshold rule is still a data-derived policy, not in your documents. It awaits your confirmation, as does the 10-minute boundary.
- Patience by period was not raised by the report, so I did not change it.
- The order of processing at one instant and the tie-break rules are still my choices.

**Files**
- Builder: `builder/CLAUDE.md`, the System description section only. Headings are unchanged.
- Collector: `spec/round3.md`, `log.md` (findings 18–22), `conversation.md` (round 3 entry), and `tmp/patience_fit.py`.

DESCRIPTION READY: round 3