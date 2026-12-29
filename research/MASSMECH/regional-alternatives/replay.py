"""Reproduce in a new temporary directory without changing the published files."""
from pathlib import Path
import sys,subprocess,shutil,tempfile,hashlib
source=Path(__file__).resolve().parent
with tempfile.TemporaryDirectory() as t:
    w=Path(t)
    for item in source.iterdir():
        if item.is_file():shutil.copy2(item,w/item.name)
    shutil.copytree(source/'data',w/'data')
    (w/'results').mkdir()
    for step in ['policy','forecast','robustness','lag_check','verify']:
        subprocess.run([sys.executable,'-B',step+'.py'],cwd=w,check=True)
    def digest(p):return {q.name:hashlib.sha256(q.read_bytes()).hexdigest() for q in (p/'results').glob('*.csv')}
    a,b=digest(source),digest(w)
    diff=[k for k in set(a)|set(b) if a.get(k)!=b.get(k)]
    if diff:raise SystemExit('Different results. Check library versions and numerical precision. '+str(diff))
    print(len(a),'tables match byte for byte.')
