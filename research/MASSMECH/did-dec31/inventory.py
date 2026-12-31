from pathlib import Path
import csv,subprocess,os,gzip
root=Path.home()/'code/atlas-wt-massmech-dec30/research'
old=Path.home()/'code/atlas-wt-mass-schooling-figures/research'
def files(path):
    return set(subprocess.check_output(['git','ls-files','--','MASSMECH','overnight-research-2026-12-23'],cwd=path,text=True).splitlines())
a,b=files(root),files(old)
def study(name):
    p=name.split('/')
    if len(p)<3:return p[0]
    if p[1] in ['council-dec30','eight-studies','four-tests','progression-dec30','injection-dec29','sustained-expansion','demand-recovery','diagnostics-dec29','mass-schooling-figures'] and len(p)>3:return '/'.join(p[:3])
    return '/'.join(p[:2])
def classify(path):
    x=path.lower()
    if 'guarantees' in x or 'stage-mechanisms' in x or 'implementation' in x:return 'duration reports'
    if 'primary_aid' in x:return 'primary aid'
    if 'different_cuts' in x or 'spending-offsets' in x:return 'funding contrasts'
    if 'trajectories' in x or 'joint_counts' in x or 'qualified_support' in x or 'stage_staff' in x:return 'school panel'
    if 'competition-dec30' in x or 'dhs-' in x or 'constant-odds' in x:return 'survey gaps'
    if 'progression-dec30' in x or 'ilo-matrix' in x:return 'cohorts or labour'
    if 'electricity' in x or 'sector_dates' in x:return 'infrastructure or sectors'
    if 'philipp' in x or 'vacancy' in x or 'subic' in x:return 'job records'
    if 'threshold' in x or 'trial' in x or 'admission' in x or 'apprenticeship' in x:return 'published designs'
    if 'simulation' in x or 'diagnostics' in x or 'recovery' in x:return 'model or diagnostic'
    return 'review source and assignment'
groups={}
with open('inventory.csv','w',newline='') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow(['path','study','source','bytes','field_names'])
    for name in sorted(a|b):
        path=(root if name in a else old)/name
        g=groups.setdefault(study(name),[0,0,0,0,0])
        g[0]+=1
        g[1]+=int(name not in a)
        header=''
        if not path.exists():g[4]+=1;continue
        if name.endswith(('.csv','.csv.gz','.tsv')):
            g[2]+=1
            if getattr(path.stat(),'st_flags',0)&0x40000000:g[4]+=1
            else:
                with (gzip.open if name.endswith('.gz') else open)(path,'rb') as stream:header=stream.readline(1200).decode(errors='replace').strip()
        if name.endswith(('.py','.R','.do')):g[3]+=1
        w.writerow([name,study(name),'progression' if name in a else 'figures only',path.stat().st_size,header])
with open('studies.csv','w',newline='') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow(['study','files','figures_only','tables','scripts','unavailable','topic','heading'])
    for name,g in sorted(groups.items()):
        h=''
        for r in [root,old]:
            p=r/name/'README.md'
            if p.is_file():
                h=p.open().readline().strip().lstrip('# ')
                break
        w.writerow([name,*g,classify(name),h])
print(len(groups),len(a|b),len(b-a),sum(x[2] for x in groups.values()),sum(x[4] for x in groups.values()))
