"""Rebuild locally without changing the release."""
from pathlib import Path
import tempfile,shutil,subprocess,sys,hashlib
D=Path(__file__).resolve().parent
with tempfile.TemporaryDirectory(prefix='stage-replay-') as t:
    w=Path(t)
    for f in D.iterdir():
        if f.is_file():shutil.copy2(f,w/f.name)
    shutil.copytree(D/'data',w/'data')
    (w/'results').mkdir()
    for cmd in ['score','summary','persistence','follow','audit','probe','separation','verify']:
        subprocess.run([sys.executable,'-B',cmd+'.py'],cwd=w,check=True)
    def hashes(p):return {f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in (p/'results').glob('*.csv')}
    a,b=hashes(D),hashes(w)
    changed=[k for k in set(a)|set(b) if a.get(k)!=b.get(k)]
    if changed:raise SystemExit('Check numerical libraries for differences in '+str(changed))
    print(len(a),'tables reproduced byte for byte')
