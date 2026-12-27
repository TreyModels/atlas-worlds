"""Extend both empirical matrices; execute consecutively with single-thread numerical libraries."""
import os
from pathlib import Path
import subprocess
import sys

here=Path(__file__).resolve().parent
fig=here.parents[1]/'overnight-research-2026-12-23/mass-schooling-figures'
macro=fig/'overnight-matrices/luna-macro'
extended=fig/'outcome-matrix'
env=os.environ.copy()
for key in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS'):
    env[key]='1'
for name,source,option in [('macro',macro,[]),('extended',extended,['--extended',str(extended)])]:
    dest=here/f'{name}_with_productivity.csv'
    tmp=dest.with_suffix('.partial.csv')
    subprocess.run([sys.executable,str(macro/'matrix.py'),*option,'--append-productivity',str(tmp)],env=env,check=True)
    import pandas as pd
    old=pd.read_csv(source/'matrix.csv')
    new=pd.read_csv(tmp)
    assert len(new)==len(old)+(55 if name=='macro' else 77)
    pd.testing.assert_frame_equal(old.drop(columns='holm'),new.iloc[:len(old)].drop(columns='holm'),check_dtype=False)
    tmp.replace(dest)
    print(name, len(new), 'planned comparisons,',new.r.count(),'estimable',flush=True)
