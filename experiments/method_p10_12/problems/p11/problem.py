"""P11 problem definition shared by the test, the history generator and the reviewer data."""
import math

NAME, SEED = 'P11', 1111
N = 3
STATIONS = ('triage_queue', 'doctor_queue')
STATION_OF = (0, 1, 1)
NEXT = {0: 1, 1: None}
ATTR, ATTR_VALUES = 'cls', ('U', 'R')
JOB, JOBS, SERVER = 'patient', 'patients', 'server'
SERVER_NAMES = {1: 'the nurse', 2: 'doctor 2', 3: 'doctor 3'}
OUT_NAMES = ('y1', 'y2', 'y3', 'y4')


def _ln(m, cv):
    s = math.sqrt(math.log(1 + cv * cv))
    return [math.log(m) - s * s / 2, s]


VISITS = [0.06, 0.08, 0.10, 0.12, 0.125, 0.115, 0.095, 0.08, 0.08, 0.10, 0.12, 0.125, 0.115, 0.095, 0.075, 0.06]
TRUE_PARAMS = {'visit_rates': VISITS, 'rates': [1.4 * v for v in VISITS], 'p_pair': 0.4, 'pair_gap': 1.0,
               'p_urgent': 0.3, 'nurse': _ln(3, .4), 'doctor': {'U': _ln(14, .5), 'R': _ln(9, .5)}}


def eligible(j, job):
    return True


def service_group(j, attr):
    return 'all' if j == 1 else ('urgent' if attr == 'U' else 'routine')
