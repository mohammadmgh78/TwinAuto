Round 2 is written. I changed the description on all three problems in `from_test/round1.md`, and the report's verdict was PROBLEMS FOUND, so this is not a NO CHANGE round.

**What changed in the System description**
- **Premium choice:** when no Standard customer qualifies, the agent takes the Premium customer who has waited longest, not the one who called most recently. Your document says "most recently". The report found that all 929 real Premium choices were the longest-waiting Premium, and none were the most recent. I checked one cited event (day 1, period 4, t = 22.45, agent 3), and it matches.
- **Standard threshold:** the 5-minute test is now `w + 0.5 × nS ≥ 5`, where `w` is the wait of the longest-waiting Standard customer and `nS` is the number of Standard customers waiting. The report says this rule reproduces all 2,236 real dispatch decisions, and the only values that do are 5 and 0.5. Your document says "at least 5 minutes". The report gives no mechanism for the 0.5 × nS term, so this is an empirical rule.
- **Service times:** the exponential is replaced by a lognormal, fitted by maximum likelihood. I checked this against the 4,574 recorded service times. The lognormal fits well (KS p ≈ 0.97), and the gamma and exponential fit worse. Because the exponential's memorylessness no longer holds, the rule for a customer already in service now draws from the lognormal conditioned on the time already served.
- **Unchanged:** the arrival model (Poisson per type, rate per half-hour period), the output definitions, the window rules, and the order of events at equal times. The report found the arrival model and outputs correct.

**Files**
- `builder/CLAUDE.md`: only the System description section changed. I checked the other headings and text, and the CRLF line endings are preserved.
- `spec/round2.md`: the same description, with changes and open questions.
- `conversation.md` and `log.md`: the decisions, the report lines they rest on, and my confidence. The Premium and threshold changes go against your document, so I recorded them as taken under the standing note.

**Open for you when you're available**
1. Is there a real mechanism behind the `w + 0.5 × nS ≥ 5` rule? If so, it should replace the empirical fit.
2. Was the "called most recently" rule for Premium deliberate? The data show the longest-waiting Premium is served.
3. Lognormal is the best of the three families I tested. I did not test other families.

DESCRIPTION READY: round 2