"""Run locally in an empty results directory. Keep all published files intact."""
import os,sys,shutil,tempfile,subprocess,hashlib
from pathlib import Path
D=Path(__file__).resolve().parent
steps=['compare.py recover','joint.py recover','compare.py evaluate','joint.py evaluate','endpoints.py','checks.py','benchmark.py','denominators.py','verify.py']
with tempfile.TemporaryDirectory(prefix='massmech-repeat-') as tmp:
    w=Path(tmp)
    for folder in ['data','design']:shutil.copytree(D/folder,w/folder)
    for f in D.glob('*.py'):shutil.copy2(f,w/f.name)
    (w/'results').mkdir()
    for cmd in steps:
        print(cmd,flush=True)
        subprocess.run([sys.executable,'-B',*cmd.split()],cwd=w,check=True)
    def digest(p):return {f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in (p/'results').glob('*')}
    original,rebuild=digest(D),digest(w)
    different=sorted(f for f in set(original)|set(rebuild) if original.get(f)!=rebuild.get(f))
    if different:raise SystemExit('Check numeric libraries and reported precision. Changed files: '+str(different))
    print('All',len(original),'result files reproduced byte for byte.')
