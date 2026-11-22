"""Write history records in the file format agents see (data/history.jsonl + data/events.csv).

Used both to build the agent folders and to build day-bootstrap resamples for refitting the
agents' own input models, so the two always share one format.
"""
import csv
import json
import math
from pathlib import Path

FIELDS = {
    'P01': ('arrivals', 'service'),
    'P02': ('arrivals_premium', 'arrivals_standard', 'service'),
    'P03': ('arrivals_premium', 'arrivals_standard', 'service'),
    'P03b': ('arrivals_premium', 'arrivals_standard', 'service'),
    'P03c': ('arrivals_premium', 'arrivals_standard', 'service'),
    'P04': ('arrivals_premium', 'arrivals_standard', 'service'),
    'P05': ('arrivals_premium', 'arrivals_standard', 'service'),
}
NO_EVENT_LOG = {'P05'}  # agents get per-period records only


def _num(x):
    return None if isinstance(x, float) and math.isnan(x) else x


def export_data(problem, records, out):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    with open(out / 'history.jsonl', 'w', encoding='utf8') as f:
        for r in records:
            row = {'day': r['day'] + 1, 'period': r['period'], 'state': r['state']}
            row.update({k: r[k] for k in FIELDS[problem]})
            row.update({'y1': _num(r['y'][0]), 'y2': _num(r['y'][1])})
            if problem == 'P01':
                row['n_balk'] = r['n_balk']
            f.write(json.dumps(row) + '\n')
    if problem in NO_EVENT_LOG:
        return
    with open(out / 'events.csv', 'w', newline='', encoding='utf8') as f:
        w = csv.writer(f)
        head = ['day', 'period', 'time', 'event', 'customer', 'server'] + (['class'] if problem in ('P02', 'P03', 'P03b', 'P03c', 'P04') else [])
        w.writerow(head)
        for r in records:
            for ev in r['log']:
                t, kind, cid, srv = ev[:4]
                row = [r['day'] + 1, r['period'], round(t, 6), kind, cid, '' if srv is None else srv + 1]
                if problem in ('P02', 'P03', 'P03b', 'P03c', 'P04'):
                    row.append(ev[4])
                w.writerow(row)
