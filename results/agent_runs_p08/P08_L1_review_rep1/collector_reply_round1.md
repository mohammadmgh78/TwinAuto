Round 1 is written. The System description in `builder/CLAUDE.md` copies the decision maker's logic and families, with a few gaps filled in where the document is silent. I did not open `data/` or `from_test/`, as round 1 requires.

**What I wrote**
- **Logic:** calls, patience and hang-up; start of service on a call (lowest-numbered free agent); service; the agent-takes rule (Standard waited ≥ 5 min, then Premium, then Standard); outputs y1–y4.
- **Input models:** Poisson calls with a rate per type and per 30-minute period; one Weibull patience for both types; one lognormal service time for all types and agents.
- **Edit check:** only the System description body changed. The rest of the builder file is byte-identical and its CRLF line endings are intact. The text matches `spec/round1.md`.

**Additions beyond the document** (listed in `spec/round1.md` and `log.md`)
- **Order of simultaneous events:** completions first (agent order), then hang-ups, then calls (Premium before Standard). The document is silent here. A customer whose patience ends at the instant an agent frees is served, not hung up. This is my choice and is the most important open point.
- **Patience boundary:** a customer hangs up when its wait reaches its patience.
- **Customers already in the system** at a mid-period start: patience drawn conditional on the wait so far, and service time drawn conditional on the elapsed service. The document doesn't say how to simulate these.
- **Constancy:** patience and service do not vary by period, since the document gives per-period rates only for calls.
- **Parameter names:** shape and scale for Weibull; log-mean and log-sd for lognormal. The families are unchanged.

**Open questions** (the decision maker was unavailable, so I did not ask live; recorded in `conversation.md`)
1. The processing order at the same instant, as above.
2. Whether patience and service distributions are constant over the day.

I have not run anything against the data; the description is the round-1 copy plus the additions above.

DESCRIPTION READY: round 1