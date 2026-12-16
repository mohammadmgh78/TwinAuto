"""Write P09 history records in the format the agents see (history.jsonl + events.csv)."""
import csv
import json
import math
from pathlib import Path


def _num(x):
    return None if isinstance(x, float) and math.isnan(x) else x


def agent_state(st):
    return {'queue': [{'arr': c['arr']} for c in st['queue']], 'servers': st['servers'], 'today': st['today']}


def export_data(records, out, events=True):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    with open(out / 'history.jsonl', 'w', encoding='utf8') as f:
        for r in records:
            f.write(json.dumps({'day': r['day'] + 1, 'period': r['period'], 'state': agent_state(r['state']),
                                'arrivals': r['arrivals'], 'service': r['service'], 'starts': r['starts'],
                                **{f'y{k + 1}': _num(v) for k, v in enumerate(r['y'])}}) + '\n')
    if not events:
        return
    with open(out / 'events.csv', 'w', newline='', encoding='utf8') as f:
        w = csv.writer(f)
        w.writerow(['day', 'period', 'time', 'event', 'customer', 'agent'])
        for r in records:
            for t, kind, cid, srv in r['log']:
                w.writerow([r['day'] + 1, r['period'], round(t, 6), kind, cid, '' if srv is None else srv])
