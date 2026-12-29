"""Run in a fresh directory, using only the included public aggregates by default."""
import os, sys, tempfile, shutil, subprocess, hashlib, gzip
from pathlib import Path
root=Path(__file__).resolve().parent
if not __debug__:raise RuntimeError("Verification requires Python assertions enabled")
def digest(path):
    data=path.read_bytes()
    if path.suffix=='.gz':data=gzip.decompress(data)
    return hashlib.sha256(data).hexdigest()
def run(script,*args):
    subprocess.run([sys.executable,'-B',str(temp/script),*args],cwd=temp,check=True)
inputs=['countries/input.csv.gz','history/series.csv.gz','history/survey_changes.csv']
os.environ.update({k:'1' for k in ['OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS']})
with tempfile.TemporaryDirectory() as folder:
    temp=Path(folder)
    for f in root.rglob('*'):
        if not f.is_file():continue
        key=f.relative_to(root)
        if f.suffix in {'.py','.md','.sha256','.txt'} or (len(sys.argv)==1 and str(key) in inputs):
            (temp/key).parent.mkdir(parents=True,exist_ok=True)
            shutil.copy2(f,temp/key)
    os.environ.setdefault('MPLCONFIGDIR',str(temp/'plot-cache'))
    if len(sys.argv)>1:
        for d in ('countries','history'):
            run(d+'/extract.py',str(Path(sys.argv[1]).resolve()))
    for name in ['simulation/experiment','simulation/diagnostics','simulation/audit',
        'countries/forecast','countries/score','countries/stress','countries/verify',
        'history/episodes','history/followup','history/replacement','verify','figure']:
        run(name+'.py')
    files=[f.relative_to(root) for f in root.rglob('*') if f.suffix in {'.csv','.gz'}]
    print('Recomputed',len(files),'tables. Checking identical CSV payloads.')
    failures=[str(fn) for fn in files if digest(temp/fn)!=digest(root/fn)]
    if failures: raise AssertionError('Check platform, software versions and numerical precision for '+str(failures))
    for fn in ['after-funding.pdf','after-funding.png']:
        assert (temp/fn).stat().st_size>10000
    print('Verified all tables, simulation checks, country forecasts and chart exports.')
