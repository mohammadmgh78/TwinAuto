import json, numpy as np
from pathlib import Path
def fit(data_dir):
    recs = [json.loads(l) for l in open(Path(data_dir) / 'history.jsonl')]
    rp = [float(np.mean([len(r['arrivals_premium']) for r in recs if r['period'] == p])) / 30 for p in range(16)]
    rs = [float(np.mean([len(r['arrivals_standard']) for r in recs if r['period'] == p])) / 30 for p in range(16)]
    lg = np.log(np.concatenate([r['service'] for r in recs]))
    return {'rates_p': rp, 'rates_s': rs, 'mu': float(lg.mean()), 'sigma': float(lg.std())}
