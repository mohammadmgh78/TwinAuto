"""Write P01 history records in the format the builder sees (history.jsonl + events.csv).

Used to build day-bootstrap resamples for rerunning the builder's own fit(), so the format
always matches the builder's data/ folder.
"""
import csv
import json
import math
from pathlib import Path


def _num(x):
    return None if isinstance(x, float) and math.isnan(x) else x


def export_data(records, out, events=True):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    with open(out / 'history.jsonl', 'w', encoding='utf8') as f:
        for r in records:
            f.write(json.dumps({'day': r['day'] + 1, 'period': r['period'], 'state': r['state'],
                                'arrivals': r['arrivals'], 'service': r['service'],
                                'y1': _num(r['y'][0]), 'y2': _num(r['y'][1]), 'n_balk': r['n_balk']}) + '\n')
    if not events:
        return
    with open(out / 'events.csv', 'w', newline='', encoding='utf8') as f:
        w = csv.writer(f)
        w.writerow(['day', 'period', 'time', 'event', 'customer', 'server'])
        for r in records:
            for t, kind, cid, srv in (ev[:4] for ev in r['log']):
                w.writerow([r['day'] + 1, r['period'], round(t, 6), kind, cid, '' if srv is None else srv + 1])
