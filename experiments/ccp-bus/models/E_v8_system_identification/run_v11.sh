#!/bin/bash
# v9 toy: sweep 8 rules x 1000 draws, then ABC on all statistics and on the comparably-measured ones.
set -e
cd "$(dirname "$0")"
nice -n 5 python3 -I sweep_v11.py --draws 2000 --seeds 1 --workers 5 --tag v11toy
python3 -I abc_v11.py --tag v11toy --accept 0.01 --pseudo 400 > results/sweep_v11toy/abc_stdout.txt
python3 -I abc_v11.py --tag v11toy --accept 0.01 --pseudo 400 --drop neigh_ratio,rank_gradient,phd_ratio > results/sweep_v11toy/abc_comparable_stdout.txt
echo "v11 done"
