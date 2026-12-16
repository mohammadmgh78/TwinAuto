"""P10 problem definition shared by the test, the history generator and the reviewer data."""
import math

NAME, SEED = 'P10', 1010
N = 3
STATIONS = ('queue',)
STATION_OF = (0, 0, 0)
NEXT = {0: None}
ATTR, ATTR_VALUES = 'type', ('A', 'B', 'C')
JOB, JOBS, SERVER = 'job', 'jobs', 'technician'
SERVER_NAMES = {1: 'technician 1', 2: 'technician 2', 3: 'technician 3'}
OUT_NAMES = ('y1', 'y2', 'y3', 'y4')
ELIG = {1: 'AC', 2: 'BC', 3: 'ABC'}


def _ln(m, cv):
    s = math.sqrt(math.log(1 + cv * cv))
    return [math.log(m) - s * s / 2, s]


RATES = [0.10, 0.14, 0.18, 0.22, 0.24, 0.22, 0.18, 0.15, 0.14, 0.18, 0.22, 0.24, 0.22, 0.18, 0.14, 0.11]
TRUE_PARAMS = {'rates': RATES, 'p_type': {'A': 0.4, 'B': 0.4, 'C': 0.2},
               'svc': {'1': {'A': _ln(8, .5), 'B': _ln(12, .5), 'C': _ln(6, .5)},
                       '2': {'A': _ln(8, .5), 'B': _ln(12, .5), 'C': _ln(6, .5)},
                       '3': {'A': _ln(8, .5), 'B': _ln(20, 1.0), 'C': _ln(6, .5)}},
               'svc_type': {'A': _ln(8, .5), 'B': _ln(13.5, .6), 'C': _ln(6, .5)}}


def eligible(j, job):
    return job['type'] in ELIG[j]


def service_group(j, attr):
    return f'type {attr}'
