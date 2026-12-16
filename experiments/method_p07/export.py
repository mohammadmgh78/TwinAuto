"""Write P07 history records in the format the agents see (history.jsonl + events.csv)."""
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
                                'arrivals_premium': r['arrivals_premium'],
                                'arrivals_standard': r['arrivals_standard'], 'service': r['service'],
                                'y1': _num(r['y'][0]), 'y2': _num(r['y'][1])}) + '\n')
    if not events:
        return
    with open(out / 'events.csv', 'w', newline='', encoding='utf8') as f:
        w = csv.writer(f)
        w.writerow(['day', 'period', 'time', 'event', 'customer', 'type', 'agent'])
        for r in records:
            for t, kind, cid, srv, cls in r['log']:
                w.writerow([r['day'] + 1, r['period'], round(t, 6), kind, cid, cls, '' if srv is None else srv + 1])
