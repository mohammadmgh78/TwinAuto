"""P2 (internal name p09u): help desk where a back-office agent helps on the phones. Ported from P09 to the shared
engine; same system, same two planted errors."""
import math

NAME, SEED = 'P09U', 2041
N = 3
STATIONS = ('queue',)
STATION_OF = (0, 0, 0)
NEXT = {0: None}
ATTR, ATTR_VALUES = None, None
JOB, JOBS, SERVER = 'caller', 'callers', 'agent'
SERVER_NAMES = {1: 'agent 1', 2: 'agent 2', 3: 'agent 3'}
OUT_NAMES = ('y1', 'y2', 'y3', 'y4')

RATES = [0.30, 0.40, 0.55, 0.70, 0.75, 0.65, 0.50, 0.40, 0.40, 0.55, 0.70, 0.75, 0.70, 0.55, 0.40, 0.30]
SIGMA = math.sqrt(math.log(1 + 0.5 ** 2))
TRUE_PARAMS = {'rates': RATES,
               'svc': {'1': [math.log(3.0) - SIGMA ** 2 / 2, SIGMA], '2': [math.log(3.0) - SIGMA ** 2 / 2, SIGMA],
                       '3': [math.log(6.0) - SIGMA ** 2 / 2, SIGMA]},
               'svc_pooled': [math.log(4.0) - SIGMA ** 2 / 2, SIGMA]}


def eligible(j, job):
    return True


def service_group(j, attr):
    return 'all'
