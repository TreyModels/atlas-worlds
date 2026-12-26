"""Run the project's original estimators in the disposable tree made by materialize.py."""
import concurrent.futures
import os
from pathlib import Path
import subprocess
import sys

base=Path(sys.argv[1]).resolve()
study=base/'study'
raw=base/'raw'
log=base/'logs'
log.mkdir(exist_ok=True)
env={**os.environ,'OPENBLAS_NUM_THREADS':'1','OMP_NUM_THREADS':'1','VECLIB_MAXIMUM_THREADS':'1'}
def run(item):
    path,args=item
    result=subprocess.run([sys.executable,str(study/path),*map(str,args)],env=env,text=True,
                          stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
    (log/(path.replace('/','_')+'.txt')).write_text(result.stdout)
    print(path,result.returncode,result.stdout[-220:] if result.returncode else '',flush=True)
    return result.returncode
# The source's full seven-country subset cannot be present after removing filled endpoints.
seven=study/'seven-systems-dec26/compare.py'
seven.write_text(seven.read_text().replace('panel.loc[CASES]', 'panel.loc[panel.index.intersection(CASES)]'))
from concurrent.futures import ThreadPoolExecutor
with ThreadPoolExecutor(3) as pool:
    codes=list(pool.map(run,[('cross-level-dec26/prepare.py',[raw]),('spending-growth-dec26/prepare.py',[raw]),('seven-systems-dec26/compare.py',[raw])]))
if any(codes):sys.exit(1)
with ThreadPoolExecutor(3) as pool:
    codes=list(pool.map(run,[('cross-level-dec26/analyze.py',[]),('spending-growth-dec26/compare.py',[]),('surplus-actors-dec26/modern.py',[raw])]))
if any(codes):sys.exit(1)
