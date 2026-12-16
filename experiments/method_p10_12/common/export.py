"""Write history records in the format the agents see (history.jsonl + events.csv)."""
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
            row = {'day': r['day'] + 1, 'period': r['period'], 'state': r['state'],
                   'arrivals': r['arrivals'], 'service': r['service'], 'starts': r['starts']}
            if 'hangups' in r:
                row['hangups'] = r['hangups']
            row.update({f'y{k + 1}': _num(v) for k, v in enumerate(r['y'])})
            f.write(json.dumps(row) + '\n')
    if not events:
        return
    with open(out / 'events.csv', 'w', newline='', encoding='utf8') as f:
        w = csv.writer(f)
        w.writerow(['day', 'period', 'time', 'event', 'id', 'server'])
        for r in records:
            for t, kind, cid, srv in r['log']:
                w.writerow([r['day'] + 1, r['period'], round(t, 6), kind, cid, '' if srv is None else srv])
