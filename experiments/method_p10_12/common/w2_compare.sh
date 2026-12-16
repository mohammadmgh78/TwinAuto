#!/bin/sh
# Distance to the true model: the shared first model and the final model of each run (w2_truth.py).
#   sh common/w2_compare.sh p08b p09u p10 p11 p12        -> results/compare_2026-12-12/w2_<p>.json
# Each candidate's generator seed is fixed by its name (w2_truth.SEED_OF), not by its position.
cd "$(dirname "$0")/.."
RES="C:/A&M/ICML/TwinAuto/results"
OUTD="${W2_OUT:-compare_2026-12-12}"
ARMS="${W2_ARMS:-reviewc twofix}"
mkdir -p "$RES/$OUTD"
for p in "$@"; do
  P=$(echo $p | tr a-z A-Z)
  args="first=$RES/agent_runs_$p/${P}_L1_shared_rep0/round1"
  for arm in $ARMS; do for k in 1 2 3; do
    d="$RES/agent_runs_$p/${P}_L1_${arm}_rep$k"
    last=$(python -I -c "import json;print(json.load(open('$d/rounds.json'))[-1]['round'])")
    args="$args ${arm}_rep$k=$d/round$last"
  done; done
  python -I common/w2_truth.py $p "$RES/$OUTD/w2_$p.json" $args
done
