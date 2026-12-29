"""Replay all eight studies from an Atlas checkout into a new directory."""
from pathlib import Path
import hashlib,json,os,sys,shutil,subprocess,argparse
ap=argparse.ArgumentParser()
ap.add_argument('output',type=Path, help='new path outside the source tree')
ap.add_argument('--repo',type=Path,help='Atlas working tree if using a standalone copy')
ap.add_argument('--checks-only',action='store_true',help='verify archived headline estimates without refitting')
args=ap.parse_args()
base='7c92d0a0216df06b1f2afafe6dcbd512f8dc682e'
root=Path(__file__).resolve().parent
repo=args.repo or root.parents[2]
dest=args.output.resolve()
if dest.is_relative_to(root) or dest.exists():sys.exit('Choose a new output path outside this directory.')
shutil.copytree(root,dest)
for name,(origin,expected) in json.loads((root/'inputs.json').read_text()).items():
    path=dest/name
    if not path.resolve().is_relative_to(dest):raise ValueError(name)
    p=repo/origin
    if p.is_file() and hashlib.sha256(p.read_bytes()).hexdigest()==expected:data=p.read_bytes()
    else:data=subprocess.check_output(['git','-C',str(repo),'show',base+':'+origin])
    if hashlib.sha256(data).hexdigest()!=expected:raise ValueError(origin)
    path.parent.mkdir(exist_ok=True,parents=True);path.write_bytes(data)
os.environ.update(MPLBACKEND='Agg',OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',VECLIB_MAXIMUM_THREADS='1',MKL_NUM_THREADS='1')
if not args.checks_only:
    for i in range(1,9):
        d=dest/f'{i:02d}'
        (d/'figures').mkdir(exist_ok=True)
        with (d/'replay.log').open('w') as log:
            for file in ['analysis.py','plots.py','verify_fiscal.py']:
                if (d/file).is_file():
                    print(d.name,file,flush=True)
                    subprocess.run([sys.executable,'-B',file],cwd=d,check=True,stdout=log)
    subprocess.run([sys.executable,'evidence.py'],cwd=dest,check=True)
subprocess.run([sys.executable,'check_results.py'],cwd=dest,check=True)
