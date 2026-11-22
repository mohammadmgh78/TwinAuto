"""Snapshot an agent's sim/ folder and run the cheap probes for one round (no held-out validation).

Usage: python -I engine/round_snapshot.py --problem P02 --folder C:/TwinAutoRuns/P02_... --round 1
"""
import argparse
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from engine.env_evaluate import probes_p01, probes_p02, probes_p03, probes_p03b  # noqa: E402
from engine.env_validate import OUT_ROOT, load_agent_sim  # noqa: E402


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    ap = argparse.ArgumentParser()
    ap.add_argument('--problem', default='P02')
    ap.add_argument('--folder', required=True)
    ap.add_argument('--round', type=int, required=True)
    a = ap.parse_args()
    out = OUT_ROOT / Path(a.folder).name
    out.mkdir(parents=True, exist_ok=True)
    snap = out / f'round{a.round}_sim'
    if snap.exists():
        shutil.rmtree(snap)
    shutil.copytree(Path(a.folder) / 'sim', snap, ignore=shutil.ignore_patterns('__pycache__'))
    try:
        cand = load_agent_sim(a.folder)
        probes = {'P01': probes_p01, 'P02': probes_p02, 'P03': probes_p03, 'P03b': probes_p03b, 'P03c': probes_p03b, 'P04': lambda c: {}, 'P05': lambda c: {}}[a.problem](cand)
    except Exception as e:  # noqa: BLE001
        probes = {'error': repr(e)[:300]}
    (out / f'round{a.round}_probes.json').write_text(json.dumps(probes, indent=1), encoding='utf8')
    print(json.dumps(probes))


if __name__ == '__main__':
    main()
