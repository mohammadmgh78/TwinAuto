# Changes to the test engine



- 2026-11-21 (set-up, before any agent run): step replay now checks that the departures at an instant match before comparing decisions, so a timing fault is no longer reported as a Server 1 or Server 2 decision mismatch.
- 2026-11-23: step replay sends a remaining service time within 1e-9 of zero as exactly zero (elapsed = total). Before, floating-point rounding could send elapsed slightly above total at a departure, which a strict simulator rejects with an error. Results with earlier simulators are unchanged.
