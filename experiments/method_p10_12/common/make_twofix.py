"""Instructions of arm 'twofix' (2026-12-12): the two-stage procedure with a logic fixer.

Who corrects what:
  - the logic fixer (a separate agent with the model's code, the step replay as a tool, and Bash) corrects every logic
    problem: stage 1 not passing (decisions, timing, state bookkeeping, errors), and stage 2 rejecting the model with
    the largest importance share on the logic (then the stage-1 mismatches that remain below the threshold);
  - the collector corrects the input models only (stage 2 rejecting with the largest share on an input process);
  - every stage-2 rejection that puts the largest share on the logic raises the stage-1 threshold by one point,
    from 95% up to 99% (2026-12-15); surrogates are still fitted only below 95%.
  - the fixer keeps the logic rules of the System description in line with the code (2026-12-15): it rewrites every
    rule it changes in description.md, which the harness puts back into the builder's System description.

Writes, for every problem, agents/collector_F.md (collector_T.md with the directed-correction rules for stage 1
replaced) and agents/fixer_CLAUDE.md (a new header and the data, outputs, surrogate and interface sections of
builder_S_CLAUDE.md, so that the fixer reads the same definitions as the builder).

  python -I common/make_twofix.py
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROBS = ('p08b', 'p09u', 'p10', 'p11', 'p12')
SYSTEMS = {'p08b': 'call centre', 'p09u': 'help desk', 'p10': 'repair shop', 'p11': 'clinic', 'p12': 'warehouse'}

COLLECTOR_RULES = """The builder never sees the reports, so **you are the only one who can act on the input models**. The logic is not your job: a separate **logic fixer** works directly on the builder's code and corrects every problem the step replay (stage 1) shows, and every rejection in stage 2 whose largest importance share is the logic. You get a round to act in only when **stage 2 rejects the model and an input process has the largest importance share**; the reports of the other rounds are in `from_test/` as well, for your information. The logic fixer also rewrites the rules it changes in the System description, so that the description says what the code does: keep those rules as they are.

- **Stage 2, a rejected configuration:** the importance shares name the input process that explains most of the distance, and the configurations in which only that process is simulated show it on its own. Change that input model: use its recorded data to work out what is wrong with the fitted model (for example parameters that differ by a group in the data, or by period, or another distribution family), and the mean PIT for the direction. An input model the report does not point to stays as it is. Do not change the logic in the System description.
"""

FIXER_HEAD = """# Task: correct the logic of a simulation model of a {system}

You correct the code of a discrete-event simulation model of a {system}, in `sim/`, so that its **logic** agrees with the recorded events. The model was built by a separate builder from a System description, which is in `description.md`. The validation team checked the model by a step replay of the recorded events; its report is in `report.md`.

## Rules

- Work **only inside this folder**: `{folder}`. Do not open, list, search or run anything outside it, for any reason. This includes the parent folder and any sibling folders. The only exception is what `check_logic.py` runs for you.
- Put scratch files and scripts in `tmp/`. Use Python with the standard library, numpy, scipy and pandas. Do not install packages.
- In every message you send, list the files you read since your previous message.
- **Change the logic only**, in `sim/simulator.py` (and in files it imports from `sim/`): the events and their order, the state and its bookkeeping, the timing of events, which {job} is started when and by which server, and how the outputs `y1` to `y4` are computed. **Do not change the input models**: `sim/fit.py`, `sim/params.json` and the distributions the simulator draws its random inputs from stay as they are.
- `description.md` says what the logic was meant to be. Where the step replay shows the code doing something else, either the code does not do what the description says (correct the code), or the description's rule disagrees with what happened (follow the recorded events: the step replay compares the model with what really happened).
- **Keep `description.md` in line with the code.** When you change a rule (not only a bug in how the code follows it), rewrite that rule in `description.md` so it says what the code now does, in the same plain words. Change nothing else in it: not the input models, not the headings, not the subsection "Changes from the previous version". Your `description.md` replaces the System description that the builder and the collector read.

## The step replay

For every instant with a recorded event (days 1–15), the simulator was started in the recorded state just before it, with the recorded inputs (arrival times and service requirements), and run to the next recorded event. What it did was compared with what happened:
- **C1** (whether a free server starts one of the {jobs} it can serve), **C2** (which {job} is taken), **C3** (which server takes it);
- **timing** (when service ends) and **state bookkeeping** (which {jobs} are where, and when each waiting {job} arrived and joined its queue), checked in the steps where every decision matched;
- **errors** (the simulator failed).

With the recorded inputs fixed, a correct simulator reproduces timing and state bookkeeping **exactly**, and makes no error. A mismatch there is always a fault in the logic. Decisions follow rules; where a rule is not known, the validation team may provide a **surrogate** (see *Surrogate rules*).

`python check_logic.py` runs the same step replay on your current `sim/` (about a minute) and writes `check/report.md` (counts, examples, and tables of the decisions against the state) and `check/mismatches.csv` (every step with a mismatch: `day, period, time, real_starts, model_starts, blame, detail`). The recorded data are in `data/` (format below): look the mismatching steps up in `data/events.csv` and `data/history.jsonl`.

## Your job

1. Read `report.md`. If it starts with a note that stage 2 points to the logic, the mismatches that remain in stage 1 (even when every part is above its threshold) are what to correct. Each such rejection raises the stage-1 threshold by one point (95%, then 96%, ..., at most 99%), so stage 1 passes again only when more of the remaining mismatches are gone.
2. If the report says a surrogate is provided for `c1` or `c2` in `surrogates/`, apply it as *Surrogate rules* says, in place of the rule for that decision.
3. For the other mismatches: take the examples, find the code responsible, and correct it. Run a mismatching step yourself if it helps.
4. Run `python check_logic.py` after each correction. Go on until timing, state bookkeeping and errors have no mismatch, and no decision mismatch is left that you can remove. Run it at most 10 times.
5. Update `description.md` for every rule you changed (see Rules).
6. Append to `log.md` what was wrong, what you changed (in the code and in `description.md`), and the counts of your last check. End your message with the same summary.

Be direct: correct what the step replay shows, and nothing else.

"""


def section(text, start, stop=None):
    i = text.index(start)
    j = text.index(stop, i) if stop else len(text)
    return text[i:j]


def main():
    for p in PROBS:
        ag = ROOT / 'problems' / p / 'agents'
        col = (ag / 'collector_T.md').read_text(encoding='utf8')
        a = col.index('The builder never sees the reports, so')
        b = col.index('- **Stage 2, a rejected configuration:**')
        b = col.index('\n', b) + 1
        new = col[:a] + COLLECTOR_RULES + col[b:]
        assert new.count('logic fixer') >= 1
        (ag / 'collector_F.md').write_text(new, encoding='utf8')

        bt = (ag / 'builder_S_CLAUDE.md').read_text(encoding='utf8')
        prob = (ROOT / 'problems' / p / 'problem.py').read_text(encoding='utf8')
        m = re.search(r"^JOB, JOBS, SERVER = '([^']+)', '([^']+)'", prob, re.M)
        job, jobs = m[1], m[2]
        head = FIXER_HEAD.replace('{system}', SYSTEMS[p]).replace('{jobs}', jobs).replace('{job}', job)
        rest = section(bt, '## Data (days 1–15)', '## How you will work').rstrip() + '\n'
        rest = rest.replace('It is in `surrogates/` in this folder', 'It is in `surrogates/` in this folder')
        (ag / 'fixer_CLAUDE.md').write_text(head + rest, encoding='utf8')
        print(p, 'collector_F.md', len(new), 'fixer_CLAUDE.md', len(head + rest), job, jobs)


if __name__ == '__main__':
    main()
