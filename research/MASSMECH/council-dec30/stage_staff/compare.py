"""Direction of staffing relative to enrolment and eligible population in opposing histories."""
import os
for k in ['OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS']:
    os.environ[k]='1'
from extract import teachers, pupils, ages, offsets, direction, shift, save, gate, root, verify
from decimal import Decimal
from collections import defaultdict
from statistics import mean
import csv, numpy as np

verify(root/'PLAN.md','536f0532ad2d3e0c1736bf0ae21b543d019182220de2995172d3a7f30155fba1')
with (root/'support.csv').open() as f:
    discord=[r for r in csv.DictReader(f) if r['comparison']=='opposite']
if not gate(discord): raise SystemExit('Insufficient support')
with (root/'opposing.csv').open() as f:
    records=list(csv.DictReader(f))
assert [{k:r[k] for k in discord[0]} for r in records]==discord

stages = {'prior':-4,'concurrent':0,'later':4}
histories=[]
for row in records:
    history={k:row[k] for k in ('code','region','t','source','age_flag')}
    for name,pair,start in [('pupil',pupils,0),('age',ages,0)]+[(k,teachers,i) for k,i in stages.items()]:
        lo,hi,lo2,hi2=[Decimal(row[f'{k}_{j}']) for j in (start,start+3) for k in pair]
        assert min(lo,hi,lo2,hi2)>0
        sign=shift(lo,hi,lo2,hi2)
        history[name+'_lower_change']=lo2-lo
        history[name+'_upper_change']=hi2-hi
        history[name+'_sign']=sign
        if name in stages:history[name+'_match']=sign*history['pupil_sign']
        else:assert sign==int(row[name+'_sign'])
    assert history['pupil_sign']*history['age_sign']==-1
    histories.append(history)
save('directions.csv',histories)

def by_system(group):
    blocks=defaultdict(list)
    for r in group:blocks[r['code']].append(r)
    out=[]
    for code,rows in sorted(blocks.items()):
        entry=dict(code=code,n=len(rows))
        for k in stages:entry[k]=mean(r[k+'_match'] for r in rows)
        entry['difference']=entry['later']-entry['prior']
        out.append(entry)
    return out

summaries=[]
def report(name,group):
    if not group: return
    systems=by_system(group)
    rec=dict(group=name,n=len(group),systems=len(systems))
    for k in stages:
        for score,d in [(1,'pupil'),(0,'tie'),(-1,'age')]:
            rec[k+'_'+d]=sum(r[k+'_match']==score for r in group)
        for s,d in [(1,'both_rise'),(-1,'both_fall')]:
            rec[k+'_'+d]=sum(r[k+'_lower_change']*s>0 and r[k+'_upper_change']*s>0 for r in group)
        rec[k+'_mean']=round(mean(r[k] for r in systems),10)
    rec['later_minus_prior']=round(mean(r['difference'] for r in systems),10)
    summaries.append(rec)
report('all',histories)
for label in ('source','region','pupil_sign'):
    for g in sorted({r[label] for r in histories}):
        report(f'{label} {g}',[r for r in histories if r[label]==g])
report('ending by 2019',[r for r in histories if int(r['t'])+7<=2019])
latest={}
selected=[]
for r in sorted(histories,key=lambda r:(r['code'],int(r['t']))):
    if int(r['t'])-latest.get(r['code'],0)>=12:
        selected.append(r)
        latest[r['code']]=int(r['t'])
report('disjoint',selected)
save('summaries.csv',summaries)
blocks=by_system(histories)
effects=np.array([r['difference'] for r in blocks])
for j,r in enumerate(blocks):r['without_system']=round(np.delete(effects,j).mean(),10)
save('systems.csv',blocks)
boot=np.random.default_rng(301704).choice(effects,size=(19999,len(blocks)),replace=True).mean(axis=1)
print('NumPy',np.__version__)
print('Main difference and 95%% system percentile limits: %.10f %.10f %.10f' %
      (effects.mean(),*np.percentile(boot,[2.5,97.5])))
print('Range omitting one system: %.10f %.10f' % (min(r['without_system'] for r in blocks),max(r['without_system'] for r in blocks)))
