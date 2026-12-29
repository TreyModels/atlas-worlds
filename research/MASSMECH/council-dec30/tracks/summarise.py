"""Use measure.py results. Count fixed periods and give each contributing system one vote."""
import csv
from pathlib import Path
from statistics import mean
from itertools import product
from collections import defaultdict,Counter
from decimal import Decimal as D
root=Path(__file__).resolve().parent
def read(name):
    with (root/name).open() as f:return list(csv.DictReader(f))
def save(name,rows):
    with (root/name).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0].keys(),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
p=read('periods.csv')
frame=read('coverage.csv')
labels=['all']+sorted({x['region'] for x in frame})
dates=['all','2015','2018','2021']
def count(group):
    return dict(periods=len(group),systems=len(set(x['code'] for x in group)))
def subset(data,g,y):
    return [x for x in data if g in ('all',x['region']) and y in ('all',x['start'])]
def average(group,key):
    c=defaultdict(list)
    for x in group:c[x['code']].append(int(key(x)))
    weights=[mean(l) for l in c.values()]
    if not weights:return ['','','']
    theta=mean(weights)
    leave=[(sum(weights)-x)/(len(weights)-1) for x in (max(weights),min(weights))] if len(weights)>1 else []
    return [round(x,8) for x in [theta]+leave]+([] if leave else ['',''])
def indicators(group):
    return dict(total_up=sum(x['total']=='+' for x in group),
                total_down=sum(x['total']=='-' for x in group),
                total_uncertain=sum(x['total']=='?' for x in group),
                both_up=sum(x['g']==x['v']=='+' for x in group),
                both_down=sum(x['g']==x['v']=='-' for x in group))
samples={'all':p,'balanced':[x for x in p if x['balanced']=='1'],
         'annual':[x for x in p if x['annual']=='ok'],'common':[x for x in p if x['common']=='1']}
cover=[];tabs=[];detail=[];context=[];trans=[];named=[];ratios=[]
for g,y in product(labels,dates):
    base=subset(frame,g,y)
    cover.append(dict(region=g,start=y,candidates=len(base),
               **{k+'_'+b:v for k,l in samples.items() for b,v in count(subset(l,g,y)).items()}))
for sample,group in samples.items():
    for g,y in product(labels,dates):
        data=subset(group,g,y)
        meta=dict(sample=sample,region=g,start=y)
        for kind in ('bounded','printed'):
            suffix='' if kind=='bounded' else '_raw'
            signs=sorted(set(tuple(r[k+suffix] for k in ['v','g','total']) for r in data))
            for s in signs:
                a=[x for x in data if tuple(x[k+suffix] for k in ['v','g','total'])==s]
                detail.append(dict(**meta,direction=kind,v=s[0],g=s[1],total=s[2],**count(a)))
        for route,cut in product(['v','g'],['any','large']):
            other={'g':'v','v':'g'}[route]
            a=[x for x in data if x[route]=='+' and (cut=='any' or x[route+'_large']=='1')]
            d=dict(**meta,route=route,cut=cut,**count(a),**indicators(a),
                   partial=sum(x[other]=='-' and x['total']=='+' for x in a),
                   other_unclear=sum(x[other]=='?' for x in a))
            for k,fn in [('up',lambda r:r['total']=='+'),('down',lambda r:r['total']=='-'),
                         ('both',lambda r:r[other]=='+'),('partial',lambda r:r[other]=='-' and r['total']=='+'),
                         ('unclear',lambda r:r['total']=='?')]:
                d[k+'_mean'],d[k+'_loo_min'],d[k+'_loo_max']=average(a,fn)
            tabs.append(d)
            if sample=='common':
                for side in ('all','+','-','?'):
                    b=[x for x in a if side in ('all',x['total'])]
                    row=dict(**meta,route=route,cut=cut,total=side,**count(b))
                    row.update(staff_up=sum(x['teachers']=='+' for x in b),
                       staff_down=sum(x['teachers']=='-' for x in b),
                       staff_tie=sum(x['teachers']=='0' for x in b),
                       per_age_up=sum(x['per_age']=='+' for x in b),
                       per_age_down=sum(x['per_age']=='-' for x in b),
                       per_age_unclear=sum(x['per_age']=='?' for x in b))
                    context.append(row)
    by={(x['code'],int(x['start'])):x for x in group}
    for (c,t),x in sorted(by.items()):
        if not (b:=by.get((c,t+3))):continue
        for key in ['v','g','total']:
            named.append(dict(sample=sample,code=c,region=x['region'],start=t,series=key,
                           before=x[key],after=b[key],reversal=int({x[key],b[key]}=={'+','-'})))
    for t,k in product([2015,2018],['v','g','total']):
        a=[r for r in named if r['sample']==sample and r['start']==t and r['series']==k]
        freq=Counter((r['before'],r['after']) for r in a)
        for pair in product('+-?',repeat=2):
            trans.append(dict(sample=sample,start=t,series=k,before=pair[0],after=pair[1],
                            systems=freq[pair],of=len(a),reversal=int(set(pair)=={'+','-'})))
for x in samples['common']:
    ratios.append(dict(code=x['code'],start=x['start'],end=x['end'],
        **{k:x[k] for k in ('v','g','total','teachers','per_age','staff_a','staff_b','age_a','age_b')},
        **{'gross_'+j:round(100*D(x['total_'+j])/D(x['age_'+j]),8) for j in ('a','b')}))
save('support.csv',cover)
save('directions.csv',detail)
save('conditional.csv',tabs)
save('age_staff.csv',context)
save('ratios.csv',ratios)
save('reversals.csv',trans)
save('adjacent.csv',named)
print('Vocational, general, total',Counter((r['v'],r['g'],r['total']) for r in p))
print('Max absolute residual in change',max(abs(D(x['remainder'])) for x in p))
for a in tabs:
    if a['region']==a['start']=='all' and (a['cut']=='any' or a['sample']=='all'):
        print(*[a[x] for x in ('sample','cut','route','periods','systems','total_up','total_down','total_uncertain','both_up','partial','other_unclear','down_mean','down_loo_min','down_loo_max')])
for a in trans:
    if a['sample']=='all' and a['reversal']:print(*a.values())
