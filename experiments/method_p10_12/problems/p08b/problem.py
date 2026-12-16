"""P1, balking version (internal name p08b, 2026-12-09): call centre with Premium and Standard callers who balk.

Replaces patience (hang-ups) by balking: an arriving caller leaves at once when the queue is too long. Two logic
errors and two input-model errors are planted in the first model (see harness/simulator.py)."""
import math

NAME, SEED = 'P08B', 2032
N = 3
STATIONS = ('queue',)
STATION_OF = (0, 0, 0)
NEXT = {0: None}
ATTR, ATTR_VALUES = 'cls', ('P', 'S')
CLASS_NAMES = {'P': 'Premium', 'S': 'Standard'}
JOB, JOBS, SERVER = 'caller', 'callers', 'agent'
SERVER_NAMES = {1: 'agent 1', 2: 'agent 2', 3: 'agent 3'}
OUT_NAMES = ('y1', 'y2', 'y3', 'y4')
ABANDON = False                     # no patience
BALK = True                         # arrivals may balk (event 'balk'); balks are kept in today['abandonments']

SCALE = 0.95
RATES_P = [SCALE * r for r in (0.15, 0.20, 0.30, 0.40, 0.45, 0.40, 0.25, 0.20, 0.20, 0.30, 0.40, 0.45, 0.40, 0.30, 0.20,
                               0.15)]
RATES_S = [SCALE * r for r in (0.25, 0.35, 0.50, 0.60, 0.65, 0.55, 0.40, 0.30, 0.35, 0.50, 0.60, 0.65, 0.55, 0.45, 0.35,
                               0.25)]
SIGMA = math.sqrt(math.log(1 + 0.5 ** 2))
MEAN_SVC = {'P': 4.0, 'S': 2.5}
TRUE_PARAMS = {'rates_p': RATES_P, 'rates_s': RATES_S,
               'svc_cls': {c: [math.log(m) - SIGMA ** 2 / 2, SIGMA] for c, m in MEAN_SVC.items()}}


def eligible(j, job):
    return True


def service_group(j, attr):
    return attr
