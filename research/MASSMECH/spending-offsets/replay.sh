#!/bin/sh
# Run from this directory. Supply an optional prior release location as argument 1.
set -eu
export OPENBLAS_NUM_THREADS=1
export PYTHONDONTWRITEBYTECODE=1
shasum -a 256 -c protocol.sha256 calendar_plan.sha256 timing_plan.sha256
if [ "$#" -eq 1 ]; then
    python3 prepare.py "$1"
fi
python3 offsets.py
python3 calendar_check.py
(
  cd accounts
  python3 compare.py
  python3 summaries.py
  python3 simultaneous.py
)
python3 timing_accounts.py
python3 linkage.py
python3 cases.py
python3 plot.py
python3 qc/replay.py "$@"
python3 qc/detail.py
python3 qc/balance.py
python3 qc/units.py
