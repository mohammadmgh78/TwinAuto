import json, math, sys, os
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from simulator import simulate_period
H=[json.loads(l) for l in open(os.path.join(os.path.dirname(__file__),'..','data','history.jsonl'))]
rng=np.random.default_rng(0); bad=0; maxd=0
for h in H:
    fx={'arrivals_premium':h['arrivals_premium'],'arrivals_standard':h['arrivals_standard'],'service':h['service']}
    y=simulate_period(h['state'],h['period'],fx,rng)['y']
    for a,b in zip(y,(h['y1'],h['y2'])):
        a=float('nan') if a is None else a; b=float('nan') if b is None else b
        if math.isnan(a)!=math.isnan(b) or (not math.isnan(a) and abs(a-b)>1e-6):
            bad+=1; print(h['day'],h['period'],y,h['y1'],h['y2']); break
        if not math.isnan(a): maxd=max(maxd,abs(a-b))
print('mismatched periods',bad,'of',len(H),'maxdiff',maxd)
