"""P12 problem definition shared by the test, the history generator and the reviewer data."""
import math

NAME, SEED = 'P12', 1212
N = 3
STATIONS = ('queue', 'pack_queue')
STATION_OF = (0, 0, 1)
NEXT = {0: 1, 1: None}
ATTR, ATTR_VALUES = 'size', None
JOB, JOBS, SERVER = 'order', 'orders', 'server'
SERVER_NAMES = {1: 'picker 1', 2: 'picker 2', 3: 'the packer'}
OUT_NAMES = ('y1', 'y2', 'y3', 'y4')


def _ln(m, cv):
    s = math.sqrt(math.log(1 + cv * cv))
    return [math.log(m) - s * s / 2, s]


RATES = [0.14, 0.18, 0.22, 0.26, 0.28, 0.26, 0.22, 0.18, 0.18, 0.22, 0.26, 0.28, 0.26, 0.22, 0.18, 0.14]
TRUE_PARAMS = {'rates': RATES, 'size_mean': 4.0, 'pick_a': 1.0, 'pick_b': 0.9,
               'pick_sigma': math.sqrt(math.log(1 + 0.09)), 'pick_pooled': _ln(4.6, .45), 'pack': _ln(2.5, .4)}


def eligible(j, job):
    return True


def service_group(j, attr):
    if j == 3:
        return 'all'
    return 'size 1-2' if attr <= 2 else 'size 3-5' if attr <= 5 else 'size 6+'
