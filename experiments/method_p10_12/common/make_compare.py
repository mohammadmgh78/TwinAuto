"""Instructions for the comparison of 2026-12-11: our two-stage procedure (arm 'twostage') against the LLM reviewer
with read access to the model's code (arm 'reviewc'), on the four-error problem versions (prompts/case4.md).

  problems/<p>/agents/collector_T.md        from collector_S.md: stage 1 unchanged (step replay, 95%, surrogates);
                                            stages 2 and 3 replaced by the joint output test of the two-stage procedure
  problems/<p>/agents/reviewer_code_CLAUDE.md  from reviewer_CLAUDE.md: also a read-only copy of the model's code;
                                            still Read, Grep, Glob, Write only (no code can be run), nothing of our test
  problems/<p>/agents/collector_Bc.md       from collector_B.md: the one sentence on what the reviewer used

    python -I common/make_compare.py
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROCS = {'p08b': 'arrivals (with the class) and service', 'p09u': 'arrivals and service', 'p10': 'arrivals (with the job types) and service',
         'p11': 'arrivals (with the urgency) and service (triage and consultations)',
         'p12': 'arrivals (with the order sizes), picking and packing'}


def sub(text, old, new):
    assert text.count(old) == 1, old[:80]
    return text.replace(old, new)


def collector_T(p):
    s = (ROOT / 'problems' / p / 'agents' / 'collector_S.md').read_text(encoding='utf8')
    i, j = s.index('**Stage 2. Input streams, checked directly.**'), s.index('## Using a validation report')
    s = s[:i] + (
        '**Stage 2. Input models in the whole model: joint output test.** The input processes '
        f'({PROCS[p]}) are each either fixed to their recorded values or simulated by the builder\'s fitted model; '
        'every combination with at least one process simulated is a **configuration**. In each configuration the '
        'model is run many times per period, from the recorded state at the start of the period, and the four '
        'recorded outputs of the period are placed among the runs jointly (a multivariate PIT value). If the model is '
        'right, these values are uniform. The report gives, for each configuration, W (distance from uniform), the '
        'value W stays below 95% of the time if the model is right, and a Holm-adjusted p-value; the importance shares '
        'of the input processes and of the logic in explaining the distances; and, for each configuration and output, '
        'the mean PIT of that output alone (above 0.5: the model underpredicts it; below 0.5: it overpredicts it). '
        '**Stage 2 passes when no configuration is rejected.**\n\n') + s[j:]
    s = sub(s, 'The model is checked in three stages', 'The model is checked in two stages')
    s = sub(s, 'timing (when service ends), and state bookkeeping;', 'timing (when service ends), and state bookkeeping (which jobs are where, and when each waiting job arrived and joined its queue);')
    s = sub(s, '- **Stage 2, a rejected stream:** change that input model as the table shows (for example separate '
               'parameters where the recorded streams differ, or a different arrival process where the gaps differ). '
               'A stream that passes stays as it is.\n'
               '- **Stage 3, a rejected test:** use the configurations and the mean PIT to find the input model or rule '
               'that is wrong.\n',
            '- **Stage 2, a rejected configuration:** the importance shares name the input process that explains most '
            'of the distance, and the configurations in which only that process is simulated show it on its own. '
            'Change that input model: use its recorded data to work out what is wrong with the fitted model (for '
            'example parameters that differ by a group in the data, or by period, or another distribution family), '
            'and the mean PIT for the direction. An input model the report does not point to stays as it is.\n')
    s = sub(s, 'If a report shows that all three stages pass', 'If a report shows that both stages pass')
    s = sub(s, 'If no surrogate reaches 95%, the run stops there.', 'If no surrogate reaches 95%, the run stops there. '
            'No surrogate is fitted while state bookkeeping or timing is below 95% (or a step ends in an error): a '
            'wrong state makes the decisions that follow it look wrong, so the report then asks you to correct the '
            'state first.')
    assert 'Stage 3' not in s and 'stage 3' not in s, p
    return s


def reviewer_code(p):
    s = (ROOT / 'problems' / p / 'agents' / 'reviewer_CLAUDE.md').read_text(encoding='utf8')
    s = sub(s, "- You do not get the model's code. Judge from the logs and outputs.",
            "- You also get the model's code, a read-only copy in `model/sim/`. You can read it, but you cannot run it.")
    s = sub(s, "- Never change anything in `documents/`, `data/` or `model_results/`.",
            "- Never change anything in `documents/`, `data/`, `model/` or `model_results/`.")
    k = s.index('- `model_results/round<k>/`')
    s = s[:k] + ("- `model/sim/`: the code of the current model (`simulator.py`, `fit.py` and the files they use, with the "
                 "fitted parameters), replaced by the new model's code every round.\n") + s[k:]
    s = sub(s, 'Check whether the model reproduces the real system:', 'Check whether the model reproduces the real '
                                                                      'system, from its code and its results:')
    return s


def collector_Bc(p):
    s = (ROOT / 'problems' / p / 'agents' / 'collector_B.md').read_text(encoding='utf8')
    return sub(s, "and the results of the builder's model when it runs on its own (its event logs and outputs)",
               "the code of the builder's model, and the results of the model when it runs on its own (its event logs "
               "and outputs)")


if __name__ == '__main__':
    for p in PROCS:
        ag = ROOT / 'problems' / p / 'agents'
        for name, f in (('collector_T.md', collector_T), ('reviewer_code_CLAUDE.md', reviewer_code),
                        ('collector_Bc.md', collector_Bc)):
            (ag / name).write_text(f(p), encoding='utf8')
        print(p, 'written')
