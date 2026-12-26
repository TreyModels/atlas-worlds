"""Re-run follow-ups using the filtered copies after the core panels are rebuilt."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import os,sys,subprocess,json
base=Path(sys.argv[1]).resolve()
study=base/'study'; raw=base/'raw'; prefix='mass-schooling-figures/'
mirror=Path.home()/'atlas-work-2026-11-23/lead_verify/mirror/data/data'
def run_chain(chain):
    for file,args in chain:
        path=study/file
        proc=subprocess.run([sys.executable,str(path),*map(str,args)],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,
                            env={**os.environ,'OPENBLAS_NUM_THREADS':'1','VECLIB_MAXIMUM_THREADS':'1','MKL_NUM_THREADS':'1'})
        (base/'logs'/(file.replace('/','_')+'.txt')).write_text(proc.stdout)
        print(file,proc.returncode,proc.stdout[-130:] if proc.returncode else '',flush=True)
        if proc.returncode:raise RuntimeError(file)
def seq(scripts):return [(prefix+file+'.py',args) for file,args in scripts]
arg=['--raw',raw]
chains=[seq([('private_public',arg),('sector_signals',[]),('endpoint_tests',[])]),
        seq([('youth_response',arg),('youth_checks',[]),('youth_opportunity',[])]),
        seq([('feedback',arg)]),
        seq([('fertility_schooling',arg)]),seq([('markets',arg+['--mirror',mirror])]),
        seq([('jobs_order',arg)]),seq([('teacher_cycle',arg)]),seq([('credential_depth',arg)]),
        [('global-goals-dec26/analysis.py',[raw])]]
with ThreadPoolExecutor(3) as pool:list(pool.map(run_chain,chains))
