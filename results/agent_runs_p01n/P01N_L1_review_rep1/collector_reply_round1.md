Round 1 is written and the builder's System description is in place. No validation report exists yet, so there was nothing to change against; I wrote the description from the documents and the recorded inputs, following your standing note not to wait for answers.

**What the description says**

- **Logic (from your document):** 8-customer capacity with balking; FCFS queue; non-preemptive service; Server 1 takes the front customer whenever it is free; Server 2 starts only when at least 5 are waiting, checked when it frees up and when a customer joins.
- **Added where the document is silent:**
  - Processing order at one instant: departures (Server 1 first), then arrivals, then the Server 1 start, then the Server 2 start.
  - The initial-state rules, customer id rules, and the definitions of `y1`, `y2` and `n_balk`.
- **Arrivals:** Poisson with one rate per 30-minute period, fitted as all arrivals including balkers divided by days × 30 minutes. The documents name no family.
- **Service:** lognormal, shared by both servers and all periods, fitted by maximum likelihood. A lognormal fit is clearly better than exponential, gamma or Weibull on the 4,471 recorded service starts (KS p≈0.27 for lognormal). The log-moments are stable across periods, so I did not vary the parameters by period.
- **Remaining service of a customer already in service at `t_start`:** a lognormal draw conditioned on exceeding its elapsed time.

**Decisions I took under your note, which you may want to confirm:**
- The Server 2 check at an instant uses the waiting count after Server 1 has taken its customer. I believe this rarely matters, because a queue of 5 with Server 2 idle cannot persist without a join, which already triggers the check.
- Departures are processed before arrivals at the same instant. Ties are measure-zero for continuous data.

**Caveat:** per-period arrival counts have a dispersion index up to about 1.5 in some periods (e.g. period 14), slightly above Poisson. This may be day-level rate variation. I did not change anything for it, since the documents don't say and no report flags it. The validation team will judge it.

**Files**
- `C:\TwinAutoRuns\P01N_L1_review_rep1\builder\CLAUDE.md`: only the System description body changed. The headings are intact, and the section matches `spec/round1.md` line for line.
- `spec/round1.md`: the description, changes from the previous round, and open questions.
- `log.md`: each decision with its source and confidence.
- `conversation.md`: the decisions taken under your note.
- `tmp/`: the two input analysis scripts, which use only arrival and service inputs.

The spec file changed on disk after I wrote it. I read it back, and the content matches what I intended, so I left it as is.

DESCRIPTION READY: round 1