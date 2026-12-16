The rebuild is done. The only change was the triage-end logic in `sim/simulator.py`, and `sim/fit.py` needed no change.

**What changed**
- `sim/simulator.py`, triage-end branch: the patient now joins the doctor queue at the triage-end time, with `q` reset to that time and `arr` kept. Before this edit, a patient whose triage ended freed server 1 but was never added to the doctor queue. The doctor queue was therefore never fed by triage.
- `sim/fit.py`: unchanged. Nothing in it concerns patient times or the doctor queue, so the subsection does not apply to it. I re-ran it, which regenerated `sim/params.json`.

**Checks run (only what CLAUDE.md asks for)**
- `python sim/fit.py` on `data/`: saved `sim/params.json`.
- `simulate_period` once on the first recorded state, with `record=True`, fixed arrivals and service set to `None`, and `numpy.random.default_rng(1)`. It returned `y` = (0.0, 0.0, 0.0, 0.0), 10 events, and `state`, `inputs` in the required format. The state has no `today` key, as specified. The first event after arrival is the triage start. The patient then ends triage and starts a consultation at the same time, so its wait is 0. That is why y1 is 0.0 and y4 is 0.0 for that run. I have not checked this against the recorded outputs.

**Files read in this message:** `CLAUDE.md`, `sim/simulator.py`, `sim/fit.py`, and `data/history.jsonl` (first line only, for the test state). I also listed the contents of `sim/`.

READY FOR REVIEW