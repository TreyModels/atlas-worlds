#!/bin/sh
set -eu
for stage in 1 2 3 4; do
  for econ in log_gdp complexity wage_share; do
    OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 "${PYTHON:-python3}" joint.py "$stage" "$econ"
  done
done
