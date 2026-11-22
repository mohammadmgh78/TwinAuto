"""Discrete-event simulator of one 30-minute period of the call center."""
import json, os, math
import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
try:
    _PARAMS = json.load(open(os.path.join(_HERE, 'params.json')))
except Exception:  # pragma: no cover
    _PARAMS = None

T_END = 30.0
NSRV = 3


def _ln_sample(rng, mu, sigma):
    return float(math.exp(mu + sigma * rng.standard_normal()))


def _ln_remaining(rng, mu, sigma, elapsed):
    """Remaining service time of a lognormal service given it already lasted `elapsed`."""
    if elapsed <= 0:
        return _ln_sample(rng, mu, sigma)
    from scipy.stats import norm
    z0 = (math.log(elapsed) - mu) / sigma
    p0 = norm.cdf(z0)
    if p0 > 1 - 1e-12:
        return 1e-3
    u = p0 + (1 - p0) * rng.random()
    u = min(u, 1 - 1e-15)
    s = math.exp(mu + sigma * norm.ppf(u))
    return max(s - elapsed, 1e-9)


def _poisson_times(rng, lam):
    n = rng.poisson(lam * T_END)
    return sorted((rng.random(n) * T_END).tolist())


def simulate_period(state, period, fixed, rng, params=None):
    P = params if params is not None else _PARAMS
    mu, sigma = P['svc_mu'], P['svc_sigma']
    reserved = int(period) in set(P.get('reserved_periods', []))
    q3 = P.get('agent3_q', 1.0)
    r_rand = P.get('s_random', 0.0)
    cuts = P.get('cutoffs', [3.0])
    c = float(cuts[int(rng.integers(len(cuts)))])

    fixed = fixed or {}
    aP = fixed.get('arrivals_premium')
    aS = fixed.get('arrivals_standard')
    if aP is None:
        aP = _poisson_times(rng, P['lamP'][period])
    if aS is None:
        aS = _poisson_times(rng, P['lamS'][period])
    svc_fixed = list(fixed.get('service') or [])
    svc_i = [0]

    def next_service():
        if svc_i[0] < len(svc_fixed):
            v = svc_fixed[svc_i[0]]; svc_i[0] += 1
            return float(v)
        return _ln_sample(rng, mu, sigma)

    # servers: busy-until time or None
    busy = [None] * NSRV
    for i, s in enumerate(state.get('servers', [None] * NSRV)):
        if s is None:
            continue
        if s.get('total') is not None:
            rem = float(s['total']) - float(s['elapsed'])
            busy[i] = max(rem, 0.0)
        else:
            busy[i] = _ln_remaining(rng, mu, sigma, float(s['elapsed']))
    queue = [dict(arr=float(x['arr']), cls=x['cls']) for x in state.get('queue', [])]
    arrivals = sorted([(float(a), 'P') for a in aP] + [(float(a), 'S') for a in aS])

    waits = {'P': [], 'S': []}

    def start(srv, cust, t):
        waits[cust['cls']].append(t - cust['arr'])
        busy[srv] = t + next_service()

    def choose(srv, t):
        """Customer the freed agent `srv` (0-based) takes from the queue, or None (stays idle)."""
        S = [x for x in queue if x['cls'] == 'S']
        Pq = [x for x in queue if x['cls'] == 'P']
        if S and t - S[0]['arr'] >= c:
            cls = 'S'
        elif Pq:
            cls = 'P'
        elif S:
            cls = 'S'
        else:
            return None
        if cls == 'S' and srv == 2 and reserved and rng.random() >= q3:
            return Pq[0] if Pq else None
        if cls == 'P':
            return Pq[0]
        if len(S) > 1 and rng.random() < r_rand:
            return S[int(rng.integers(len(S)))]
        return S[0]

    ai = 0
    while True:
        t_arr = arrivals[ai][0] if ai < len(arrivals) else math.inf
        cand = [(b, i) for i, b in enumerate(busy) if b is not None]
        t_dep, srv = min(cand) if cand else (math.inf, -1)
        t = min(t_arr, t_dep)
        if t >= T_END:
            break
        if t_dep <= t_arr:
            busy[srv] = None
            ch = choose(srv, t)
            if ch is not None:
                queue.remove(ch)
                start(srv, ch, t)
        else:
            a, cls = arrivals[ai]; ai += 1
            cust = dict(arr=a, cls=cls)
            free = [i for i in range(NSRV) if busy[i] is None]
            placed = False
            if free:
                srv = free[0]
                if not (cls == 'S' and srv == 2 and reserved and rng.random() >= q3):
                    start(srv, cust, t); placed = True
            if not placed:
                queue.append(cust)

    y1 = float(np.mean(waits['P'])) if waits['P'] else float('nan')
    y2 = float(np.mean(waits['S'])) if waits['S'] else float('nan')
    return {'y': (y1, y2)}
