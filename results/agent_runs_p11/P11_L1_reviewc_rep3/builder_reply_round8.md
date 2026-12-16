The day-factor code already matches the change, so I made no edits.

`sim/simulator.py` `_day_factor()` (lines 160-170) computes `m = (A + 20) / (E + 20)`, with `E = 30 × (λ_0 + … + λ_(p−1)) + t_start × λ_p` and `A = len(today['arrivals'])`. It returns 1 when `E + 20` is 0. `_make_arrivals()` (line 180) uses `lam = λ_p × m`, so the factor is a multiplier, not a divisor, and `A` and `E` are defined as the spec requires.

I did not re-run `sim/fit.py` or `simulate_period`. The rebuild rule only requires those runs after a change, and I changed nothing. `sim/params.json` is unchanged.

Files read since my last message:
- `C:\TwinAutoRuns\P11_L1_reviewc_rep3\builder\CLAUDE.md`
- `C:\TwinAutoRuns\P11_L1_reviewc_rep3\builder\sim\simulator.py`
- `C:\TwinAutoRuns\P11_L1_reviewc_rep3\builder\sim\fit.py`
- Glob listing of `sim/` (the Glob call only lists file names)

Changes from the previous version: none. The subsection's only item (input model 1, day factor) is already implemented as stated.

READY FOR REVIEW