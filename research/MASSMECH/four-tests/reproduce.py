"""Recompute analyses, compare saved results and optionally typeset the papers.
Use a new output directory outside the repository. See README.md.
"""
from pathlib import Path
import argparse, hashlib, json, os, shutil, subprocess, sys
import pandas as pd
root = Path(__file__).resolve().parent
scripts = {'01':['analysis.py','run_new.py','audit.py','chart.py'],
           '03':['analysis.py','plots.py','run_new.py','verify.py'],
           '06':['analysis.py','run_new.py','plot_new.py','validation.py'],
           '08':['analysis.py','run_new.py']}
ap=argparse.ArgumentParser(description=__doc__)
ap.add_argument('output', type=Path)
ap.add_argument('--ids',nargs='+',choices=list(scripts),default=list(scripts))
ap.add_argument('--pdf',action='store_true',help='compile manuscripts with Tectonic')
ap.add_argument('--cached',action='store_true',help='tell Tectonic to use its local cache only')
args=ap.parse_args()
out=args.output.expanduser().resolve()
if out.exists() or root in out.parents:
    raise SystemExit('Use a new folder outside the source tree.')
out.mkdir(parents=True)
env=os.environ.copy()
for key in ('OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):
    env[key]='1'
env.update(MPLBACKEND='Agg', MPLCONFIGDIR=os.environ.get('MPLCONFIGDIR',str(out/'.mpl')),PYTHONHASHSEED='0')
env.pop('PYTHONOPTIMIZE',None)
def checksum(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
protocols={p['n']:p['sha256'] for p in json.loads((root/'freeze.json').read_text())}
tectonic=['tectonic']+(['--only-cached'] if args.cached else [])
supplement=json.loads((root/'validation_freeze.json').read_text())
assert checksum(root/supplement['n']/supplement['file'])==supplement['sha256']
results={}
for n in args.ids:
    src=root/n
    assert checksum(src/'PROTOCOL.md')==protocols[n]
    dst=out/n
    dst.mkdir()
    (dst/'figures').mkdir()
    for p in src.iterdir():
        if p.name in ('data','inputs'):
            shutil.copytree(p,dst/p.name)
        elif p.suffix in {'.py','.tex','.bib'} or p.name.endswith('PROTOCOL.md'):
            shutil.copy2(p,dst/p.name)
    if n=='01': (dst/'results').mkdir(exist_ok=True)
    for script in scripts[n]:
        print(n,script,flush=True)
        with (dst/(script+'.log')).open('w') as log:
            subprocess.run([sys.executable,'-B',script],env=env,cwd=dst,stdout=log,stderr=subprocess.STDOUT,check=True)
    checked=[]
    for p in sorted(src.rglob('*.csv')):
        key=p.relative_to(src)
        if key.parts[0] in ['inputs','data','plan']:continue
        q=dst/key
        if not q.is_file():
            raise RuntimeError(f'Missing output {n}/{key}')
        if checksum(p)==checksum(q): how='identical'
        else:
            a,b=pd.read_csv(p),pd.read_csv(q)
            pd.testing.assert_frame_equal(a,b,check_exact=False,check_dtype=False,rtol=1e-7,atol=1e-9)
            how='numeric'
        checked.append([str(key),how])
    results[n]={'protocol':protocols[n],'tables':checked,'figures':[x.name for x in sorted((dst/'figures').glob('*.pdf'))]}
    print(n,'matched:',len(checked),'tables; rebuilt:',len(results[n]['figures']),'plots',flush=True)
    if args.pdf:
        with (dst/'latex.log').open('w') as log:
            subprocess.run(tectonic+['main.tex'],cwd=dst,env=env,stdout=log,stderr=subprocess.STDOUT,check=True)
        results[n]['pdf_sha256']=checksum(dst/'main.pdf')
    (out/'results.json').write_text(json.dumps(results,indent=2)+'\n')
if set(args.ids)==set(scripts):
    with (out/'claims.json').open('w') as report:
        subprocess.run([sys.executable,'-B',str(root/'check_claims.py'),str(out)],stdout=report,env=env,check=True)
    print('Cross-study claim checks passed.',flush=True)
if args.pdf and set(args.ids)==set(scripts):
    shutil.copy2(root/'reader.py',out/'reader.py')
    subprocess.run([sys.executable,'-B','reader.py']+(['--cached'] if args.cached else []),cwd=out,env=env,check=True)
