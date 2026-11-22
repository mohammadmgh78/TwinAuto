"""Problem registry: what the engine needs to know about each test problem."""
import itertools
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

PROBLEMS = {
    'P01': {
        'data': ROOT / 'problems' / 'P01_helpdesk' / 'data' / 'history.pkl',
        'inputs': ('arrivals', 'service'),
        'labels': ('arrivals', 'service'),
        'factors': ['Arrivals', 'Service', 'Logic'],
    },
    'P02': {
        'data': ROOT / 'problems' / 'P02_callcenter' / 'data' / 'history.pkl',
        'inputs': ('arrivals_premium', 'arrivals_standard', 'service'),
        'labels': ('Premium arrivals', 'Standard arrivals', 'service'),
        'factors': ['Arrivals P', 'Arrivals S', 'Service', 'Logic'],
    },
    'P03': {
        'data': ROOT / 'problems' / 'P03_callcenter' / 'data' / 'history.pkl',
        'inputs': ('arrivals_premium', 'arrivals_standard', 'service'),
        'labels': ('Premium arrivals', 'Standard arrivals', 'service'),
        'factors': ['Arrivals P', 'Arrivals S', 'Service', 'Logic'],
    },
    'P03b': {
        'data': ROOT / 'problems' / 'P03b_callcenter' / 'data' / 'history.pkl',
        'inputs': ('arrivals_premium', 'arrivals_standard', 'service'),
        'labels': ('Premium arrivals', 'Standard arrivals', 'service'),
        'factors': ['Arrivals P', 'Arrivals S', 'Service', 'Logic'],
    },
    'P03c': {
        'data': ROOT / 'problems' / 'P03c_callcenter' / 'data' / 'history.pkl',
        'inputs': ('arrivals_premium', 'arrivals_standard', 'service'),
        'labels': ('Premium arrivals', 'Standard arrivals', 'service'),
        'factors': ['Arrivals P', 'Arrivals S', 'Service', 'Logic'],
    },
    'P04': {
        'data': ROOT / 'problems' / 'P04_callcenter' / 'data' / 'history.pkl',
        'inputs': ('arrivals_premium', 'arrivals_standard', 'service'),
        'labels': ('Premium arrivals', 'Standard arrivals', 'service'),
        'factors': ['Arrivals P', 'Arrivals S', 'Service', 'Logic'],
    },
    'P05': {
        'data': ROOT / 'problems' / 'P05_callcenter' / 'data' / 'history.pkl',
        'inputs': ('arrivals_premium', 'arrivals_standard', 'service'),
        'labels': ('Premium arrivals', 'Standard arrivals', 'service'),
        'factors': ['Arrivals P', 'Arrivals S', 'Service', 'Logic'],
    },
}


def configs(problem):
    return list(itertools.product([0, 1], repeat=len(PROBLEMS[problem]['inputs'])))


def config_name(problem, bits):
    if all(bits):
        return 'full replay'
    if not any(bits):
        return 'all simulated'
    labels = PROBLEMS[problem]['labels']
    return ', '.join(f"{l} {'hist' if b else 'sim'}" for l, b in zip(labels, bits))
