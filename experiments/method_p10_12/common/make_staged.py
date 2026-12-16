"""Write the instructions of the staged arm ('staged', approach A with stages and surrogate rules) for every problem.

  python -I common/make_staged.py
  -> problems/<p>/agents/collector_S.md       collector_A.md with the report and correction sections for the stages
     problems/<p>/agents/builder_S_CLAUDE.md  builder_CLAUDE.md with a section on surrogate rules

Everything else (rules, data, outputs, interface, the decision maker, what to write) is taken word for word from the
arm-A files, so the arms differ only in what these sections say. See STAGED.md.
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'common'))
from texts import INFO  # noqa: E402

PROBLEMS = ('p08b', 'p09u', 'p10', 'p11', 'p12')
THRESHOLD = '95%'

READ = """## Reading a validation report

The model is checked in three stages, in this order. A stage is checked only when the stages before it pass, and every report checks again the stages passed before, so a change that breaks an earlier stage shows at once. The report says which stages were checked and which pass.

**Stage 1. Logic: step replay.** For every recorded event, the builder's simulator was started in the recorded state just before it, with the recorded inputs, and run to the next recorded event. What it did was compared with what happened. The report gives:
{mismatch_line}
- for each part, the number of cases checked, the mismatches and the **match rate**;
{example_line}
{error_line}

A mismatch is exact evidence: in that recorded state, the model did something the real system did not. **Stage 1 passes when every part matches in at least {thr} of the cases checked and no step ends in an error.**

**Surrogate rules.** When C1 (start or wait) or C2 (which {job} is taken; in this system, which class) matches in fewer than {thr} of the cases, the validation team does not ask you to find the rule. It fits a **surrogate**: a function of the state (quantities such as the number of waiting {jobs} and their longest wait, the free servers, and the times since recent events), fitted to the recorded decisions, and puts it in the builder's folder, in `surrogates/`. The report names the decision it covers (`c1`: start or wait; `c2`: which class) and how often it agrees with the real decisions on recorded days not used to fit it. If no surrogate reaches {thr}, the run stops there.

**Stage 2. Input streams, checked directly.** {stage2} **Stage 2 passes when no stream is rejected.**

**Stage 3. Input models in the whole model: subtrace-conditional tests.** {stage3} **Stage 3 passes when no test is rejected.**

"""

USE = """## Using a validation report: directed correction

The builder never sees the reports, so **you are the only one who can act on them**. Work on the **first stage that does not pass**, and correct everything that stage flags **in one round**:

- **Stage 1, C1 or C2 below {thr}, with a surrogate provided:** do not look for the rule in the data. Write in the System description that this decision is given by the surrogate in `surrogates/`, naming it (`c1`, start or wait; or `c2`, which class), in place of the rule you had for it. Keep every other rule, including which {job} of the chosen class is taken. The builder's instructions say how to use a surrogate; do not describe its contents.
- **Stage 1, C1 or C2 still below {thr} while the description already names its surrogate:** the builder has not applied it as its instructions say. Use the examples to see at which instants the model differs, and state in the description exactly what the simulator must do there (for example the order in which the events at one instant are processed).
- **Stage 1, any other part below {thr}, or an error:** use the examples: look the cases up in `events.csv` and `history.jsonl` and state the rule as the data show it. An error when the simulator runs: the builder cannot see the message. Work out what the simulator must accept or do so that the error does not happen, and state it in the description as a rule, in words.
- **Stage 2, a rejected stream:** change that input model as the table shows (for example separate parameters where the recorded streams differ, or a different arrival process where the gaps differ). A stream that passes stays as it is.
- **Stage 3, a rejected test:** use the configurations and the mean PIT to find the input model or rule that is wrong.

Be direct. Do not explore the data beyond what the report points to, do not re-derive what the report already shows, and do not look for problems the report does not raise. Use at most three short scripts in a round. The same problem in two reports in a row means that your last description did not fix it: state the rule differently or more exactly. Record each change in `log.md` with the lines of the report it rests on.

"""

NOCHANGE = ("If a report shows that all three stages pass, and nothing new has come in, leave the description as it is, "
            "tell the decision maker, and end with `NO CHANGE`. Otherwise, do not end with `NO CHANGE`: change the "
            "description as explained under *Using a validation report*.")

BUILDER = """## Surrogate rules

The System description may say that a decision is given by a **surrogate**: a function of the state, fitted by the validation team to the recorded decisions. It is in `surrogates/` in this folder (`surrogate.py` and `surrogate.json`). When the description names one:

- Copy `surrogates/` into `sim/surrogates/` as it is (replace an older copy; never edit either file), and import it in `sim/simulator.py`:
  ```python
  sys.path.insert(0, str(Path(__file__).resolve().parent))
  from surrogates import surrogate as sg      # loads sim/surrogates/surrogate.json once, at import
  ```
- In `simulate_period`, keep a record of the day: `day = sg.Day(state['today'])` at the start (it makes its own copy; `today` stays unchanged), and at every event you process call {day_calls}, with `t` the event time{attr_note}, `wait` the time since the {job} joined that queue and `service` its service time.
- The functions take `queues`, `{{queue key: [waiting {job}, ...]}}` for every queue in the state format, and `servers`, a list of the {n} servers with `None` for a free server (any other value for a busy one), at time `t` (minutes from the period start).
- **`c1`, start or wait:** at every instant, after every other event at that instant (completions{ab_word}, arrivals) has been processed, take the free servers in order 1 to {n}. A free server with {a_job} it can serve waiting starts one if and only if `sg.start_now(queues, servers, day, t, j)` is `True` (`j` = 1 to {n}); apply each start, and record it in `day`, before you take the next server. Then, for each server still free with {a_job} it can serve waiting, `d = sg.next_start(queues, servers, day, t, j)`: if `d` is not `None`, schedule a check at `t + d`. A check is not an event and is not recorded: at a check, take the free servers again in the same way. Any event before the check makes you take them again anyway.
- **`c2`, which class:** when server `j` starts a {job}, the class of the {job} it takes is `sg.which_class(queues, servers, day, t, j)`; which {job} of that class it takes is as the description says.
- A surrogate replaces the description's rule for that decision and nothing else.

"""


def day_calls(d):
    a = 'cls' if d.get('ATTR') == 'cls' else (d.get('ATTR') or None)
    arr = f"`day.arrive(t, id, {a})`" if a and d.get('CLASSES') else "`day.arrive(t, id)`"
    calls = [arr, '`day.start(t, server, id, wait)`', '`day.complete(t, server, id, service)`']
    if d.get('ABANDON'):
        calls.append(f"`day.abandon(t, id, {a})`" if a else '`day.abandon(t, id)`')
    if d.get('BALK'):          # a balk is recorded as an arrival and an abandonment at the same time (2026-12-11)
        calls.append(f"for a {d['JOB']} who balks, `day.arrive(t, id, {a})` then `day.abandon(t, id, {a})`")
    return ', '.join(calls[:-1]) + ' and ' + calls[-1]


def collector(p):
    d = INFO[p]
    text = (ROOT / 'problems' / p / 'agents' / 'collector_A.md').read_text(encoding='utf8')
    a, b = text.index('## Reading a validation report'), text.index('## Talking with the decision maker')
    old = text[a:b]
    line = lambda pat: re.search(pat, old, re.M).group(0)  # noqa: E731
    mism = line(r'^- mismatches per part of the logic: .*$').rstrip(';').rstrip() + ';'
    mism = mism.replace('mismatches per part of the logic', 'the parts of the logic')
    ex = line(r'^- example mismatches .*$')
    err = line(r'^- if there are any, the steps in which the simulator stopped .*$')
    st3 = line(r'^\*\*Part 3\. Input streams, checked directly\.\*\* .*$').split('** ', 1)[1]
    st3 = st3.replace(' The logic does not enter this part: a rejected stream is a wrong input model even when Part 1 '
                      'shows mismatches.', ' The logic does not enter this stage.')
    st2 = line(r'^\*\*Part 2\. Input models: subtrace-conditional tests\.\*\* .*$').split('** ', 1)[1]
    new = READ.format(mismatch_line=mism, example_line=ex, error_line=err, thr=THRESHOLD, job=d['JOB'],
                      jobs=d['JOBS'], stage2=st3, stage3=st2) + USE.format(thr=THRESHOLD, job=d['JOB'])
    if not d.get('CLASSES'):
        new = new.replace(f"C2 (which {d['JOB']} is taken; in this system, which class)", f"C2 (which {d['JOB']} is "
                          'taken)').replace(' (`c1`: start or wait; `c2`: which class)', ' (`c1`: start or wait)')
        new = new.replace('naming it (`c1`, start or wait; or `c2`, which class)', 'naming it (`c1`, start or wait)')
        new = new.replace(', including which {} of the chosen class is taken'.format(d['JOB']), '')
    text = text[:a] + new + text[b:]
    i = text.index('If a report shows no mismatch, no error')
    text = text[:i] + NOCHANGE + '\n'
    return text


def builder(p):
    d = INFO[p]
    text = (ROOT / 'problems' / p / 'agents' / 'builder_CLAUDE.md').read_text(encoding='utf8')
    i = text.index('## Interface (required)')
    sys.path.insert(0, str(ROOT / 'problems' / p))
    sys.modules.pop('problem', None)
    import problem as P
    sys.path.pop(0)
    a_job = ('an ' if d['JOB'][0] in 'aeiou' else 'a ') + d['JOB']
    at = d.get('ATTR') if d.get('CLASSES') else None
    note = f", `{at}` the {d['JOB']}'s `{at}` value" if at else ''
    sec = BUILDER.format(day_calls=day_calls(d), job=d['JOB'], a_job=a_job, n=P.N, attr_note=note,
                         ab_word=', hang-ups' if d.get('ABANDON') else '')
    if not d.get('CLASSES'):
        sec = re.sub(r"^- \*\*`c2`, which class:\*\*.*\n", '', sec, flags=re.M)
    return text[:i] + sec + text[i:]


def main():
    for p in PROBLEMS:
        out = ROOT / 'problems' / p / 'agents'
        (out / 'collector_S.md').write_text(collector(p), encoding='utf8', newline='\n')
        (out / 'builder_S_CLAUDE.md').write_text(builder(p), encoding='utf8', newline='\n')
        print('written', out)


if __name__ == '__main__':
    main()
