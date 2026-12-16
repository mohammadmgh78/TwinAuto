"""Check, without agents, how strongly each planted error shows in the output tests for a given true patience shape.

  python -I experiments/method_p08/try_shapes.py 4 6        # -> C:/TwinAutoRuns/P08_try<shape>/reports/*
"""
import importlib.util
import json
import pickle
import runpy
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROB = HERE.parent.parent / 'problems' / 'P08_hangup'
sys.path.insert(0, str(HERE))
from export import export_data  # noqa: E402

SUITE = {'correct': {}, 'logic_only': {'fixed_cutoff': 5.0},
         'pooled_only': {'pooled_patience': True}, 'docs_pooled': {'fixed_cutoff': 5.0, 'pooled_patience': True},
         'expsvc_only': {'exp_service': True}, 'docs_expsvc': {'fixed_cutoff': 5.0, 'exp_service': True}}


def one(shape, mp=8.0, ms=6.0):
    folder = Path(f'C:/TwinAutoRuns/P08_try{shape:g}_{mp:g}_{ms:g}')
    shutil.rmtree(folder, ignore_errors=True)
    shutil.copytree('C:/TwinAutoRuns/P08_test', folder, ignore=shutil.ignore_patterns('reports', 'submissions', 'data'))
    (folder / 'data').mkdir()
    mh = runpy.run_path(str(PROB / 'make_history.py'))
    import math
    mh['SHAPE'] = shape
    g = mh['main'].__globals__
    g['SHAPE'] = shape
    g['TRUE']['pat_shape'] = {'P': shape, 'S': shape}
    g['TRUE']['pat_scale'] = {'P': mp / math.gamma(1 + 1 / shape), 'S': ms / math.gamma(1 + 1 / shape)}
    g['HERE'] = folder / 'gen'
    (folder / 'gen').mkdir()
    g['main']()
    shutil.copy(folder / 'gen' / 'data' / 'history.pkl', folder / 'data' / 'history.pkl')
    data = pickle.load(open(folder / 'data' / 'history.pkl', 'rb'))
    export_data(data['repair'], folder / 'tmp' / 'data', events=False)
    procs = []
    for name, cfg in SUITE.items():
        sim = folder / 'models' / name / 'sim'
        sim.mkdir(parents=True)
        shutil.copy(HERE / 'harness' / 'simulator.py', sim / 'simulator.py')
        shutil.copy(HERE / 'harness' / 'fit.py', sim / 'fit.py')
        (sim / 'config.json').write_text(json.dumps(cfg))
        spec = importlib.util.spec_from_file_location('f', sim / 'fit.py')
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        (sim / 'params.json').write_text(json.dumps(m.fit(folder / 'tmp' / 'data')))
        procs.append((name, subprocess.Popen([sys.executable, '-I', 'run_test.py', '--tag', name, '--model',
                                              str(folder / 'models' / name), '--R', '50', '--B', '50', '--overwrite'],
                                             cwd=folder, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True)))
    return folder, procs


if __name__ == '__main__':
    jobs = [one(*map(float, a.split(','))) for a in sys.argv[1:]]
    for folder, procs in jobs:
        for name, p in procs:
            err = p.communicate()[1]
            f = folder / 'reports' / name / 'report.json'
            if not f.exists():
                print(folder.name, name, 'FAILED', err[-500:])
                continue
            r = json.loads(f.read_text(encoding='utf8'))
            rows = r['subtrace']['rows']
            print(folder.name, name.ljust(14), 'mismatches', r['replay']['n_mismatch_steps'], 'rejected',
                  sum(x['p_holm'] < .05 for x in rows), 'of', len(rows),
                  {o: sum(x['p_holm'] < .05 for x in rows if x['output'] == o) for o in ('y1', 'y2', 'y3', 'y4')}, flush=True)
