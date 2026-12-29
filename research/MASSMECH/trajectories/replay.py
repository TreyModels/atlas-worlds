"""Run all analyses in a temporary directory and check each archived table."""
from pathlib import Path
import hashlib, shutil, subprocess, sys, tempfile, os
d=Path(__file__).resolve().parent
def hashes(w):
    return {f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in (w/'results').glob('*.csv')}
with tempfile.TemporaryDirectory(prefix='trajectory-replay-') as tmp:
    w=Path(tmp)
    for p in d.iterdir():
        if p.is_file():shutil.copy2(p,w/p.name)
    shutil.copytree(d/'data',w/'data')
    (w/'results').mkdir()
    for s in ['common','match','life','signals','followup','continuity','forecast','score','figure']:
        subprocess.run([sys.executable,'-B',s+'.py'],cwd=w,check=True,env=dict(os.environ,MPLCONFIGDIR=str(w/'mpl')))
    subprocess.run([sys.executable,'-B','figure.py','--matched'],cwd=w,check=True,env=dict(os.environ,MPLCONFIGDIR=str(w/'mpl')))
    a,b=hashes(d),hashes(w)
    changed=[k for k in set(a)|set(b) if a.get(k)!=b.get(k)]
    if changed:raise SystemExit('Check numerical libraries and input files for differences: '+str(changed))
    print(len(a),'CSV files matched byte for byte. Both figures rebuilt.')
