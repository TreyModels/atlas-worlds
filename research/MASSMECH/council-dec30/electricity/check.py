"""Independent descriptive audit. Run python3 -B check.py >check.txt."""
from collections import Counter
from csv import DictReader
from decimal import Decimal as D
from hashlib import sha256
from itertools import combinations, product
from pathlib import Path

root = Path(__file__).resolve().parent
def load(name, digest):
    p = root / name
    assert sha256(p.read_bytes()).hexdigest() == digest
    with p.open(encoding='utf8', newline='') as f:
        return list(DictReader(f))

panel = load('panel.csv','a5f7b69faa947b4fb7320cba3c1d69a527989c46fdb63096f627b92a5653adc8')
nation = load('national.csv','83057a653563da009d48f9205028c59a462952447195bb544b14f264b5e37660')
school = {(r['stage'],r['code'],int(r['year'])):r for r in panel}
national = {(r['code'],int(r['year'])):r for r in nation}
assert len(school)==len(panel) and len(national)==len(nation)
codes = set((root/'systems.txt').read_text().split())
assert len(codes)==217
assert all(c in codes and 0<=D(r['pct'])<=100 and r['source']=='World Bank'
           and r['nature'] in {'C','E','M'} for (c,t),r in national.items())
assert all(c in codes and g in '123' and (not r['population'] or 0<=D(r['population'])<=100)
           for (g,c,t),r in school.items())
print('UN EG_ACS_ELEC national rows by Nature and source',Counter((r['nature'],r['source']) for r in nation))
print('Roster systems lacking UN rows', sorted(codes-{c for c,t in national}))
print('UIS school rows by source label count, magnitude, qualifier',Counter((r['n_sources'],r['magnitude'],r['qualifier']) for r in panel))
print('All UIS rows with empty WDI, entry, duration fields',*[sum(not r[k] for r in panel) for k in ('population','entry','duration')])

def sign(x):
    return '+' if x>0 else '-' if x<0 else '0'
def matrix(rows,field):
    complete=[r for r in rows if r[field] is not None]
    cells=Counter(sign(r[field])+sign(r['s']) for r in complete)
    opposite=[r for r in complete if r[field]*r['s']<0]
    assert sum(cells.values())==len(complete)
    return (len(complete),len({r['c'] for r in complete}),
            *(cells[a+b] for a,b in product('-0+',repeat=2)),
            len(opposite),len({r['c'] for r in opposite}),
            sum(min(abs(r[field]),abs(r['s']))>=1 for r in opposite),
            *(sum(cells[a+b] for b in '-0+') for a in '-0+'),
            *(sum(cells[a+b] for a in '-0+') for b in '-0+'))
def report(name,rows,detail=False):
    print(name,'UN',*matrix(rows,'u'))
    print(name,'WDI',*matrix(rows,'w'),'missing',sum(r['w'] is None for r in rows),
          'opposite in both',sum(r['u']*r['s']<0 and r['w'] is not None and r['w']*r['s']<0 for r in rows))
    if detail:
        earliest={}
        for r in sorted(rows,key=lambda x:x['t']):
            earliest.setdefault(r['c'],r)
        report(name+'.first',list(earliest.values()))
        for a,b in product([0,1],repeat=2):
            group=[r for r in rows if (r['u0']==100)==a and (r['s0']==100)==b]
            print(name+'.start100(UN,school)='+str(a)+str(b),'UN',*matrix(group,'u'))

print('Rows show N systems -- -0 -+ 0- 00 0+ +- +0 ++ opposite systemsWithOpposite oppositeBothAtLeast1pp national(- 0 +) school(- 0 +)')
print('First sign is population. WDI rows use the same UN-selected dates where available. Nature applies only to UN.')
main={}
for g in '123':
    kept=[]
    counts=Counter()
    for c,t in product(sorted(codes),range(2000,2020)):
        years=(t,t+5)
        a,b=[school.get((g,c,y)) for y in years]
        u,v=[national.get((c,y)) for y in years]
        if not a or not b: reason='missing UIS endpoint'
        elif a['magnitude'] or b['magnitude'] or not all(r['school'] and 0<=D(r['school'])<=100 for r in [a,b]): reason='invalid or magnitude'
        elif any(r['n_sources']!='1' or not r['source'].strip() for r in [a,b]): reason='absent or multiple sources'
        elif a['source']!=b['source']: reason='changed source'
        elif a['qualifier']!=b['qualifier'] or a['qualifier'] not in ('','NAT_EST','UIS_EST'): reason='qualifier'
        elif any(not r[k] for r in [a,b] for k in ('entry','duration')): reason='missing structure'
        elif any(a[k]!=b[k] for k in ('entry','duration')): reason='changed structure'
        elif not u or not v: reason='missing UN'
        else:
            reason=a['qualifier'] or 'eligible'
            kept.append(dict(c=c,t=t,q=a['qualifier'],src=a['source'],flags=u['nature']+v['nature'],
                u0=D(u['pct']),s0=D(a['school']),s=D(b['school'])-D(a['school']),u=D(v['pct'])-D(u['pct']),
                w=D(b['population'])-D(a['population']) if a['population'] and b['population'] else None))
        counts[reason]+=1
    assert sum(counts.values())==4340
    print('\nStage',g,'first applicable reason',counts)
    raw=[r for r in kept if not r['q']]
    cc=[r for r in raw if r['flags']=='CC']
    main[g]={(r['c'],r['t']):r for r in cc}
    report('CC',cc,True)
    report('All',raw,True)
    for x,y in product('CEM',repeat=2):
        report('UN-date-group.'+x+y,[r for r in raw if r['flags']==x+y])
    for q in ['UIS_EST','NAT_EST']:
        rows=[r for r in kept if r['q']==q]
        print(q,'UN endpoint types',Counter(r['flags'] for r in rows))
        report(q,rows)

common=set.intersection(*(set(d) for d in main.values()))
aligned={k:tuple(main[g][k]['s'] for g in '123') for k in sorted(common) if len({main[g][k]['src'] for g in '123'})==1}
print('\nShared CC dates before source check',len(common),'after',len(aligned),'systems',len({c for c,t in aligned}))
def category(ds):
    if min(ds)>0:return 'all up'
    if max(ds)<0:return 'all down'
    if all(d==0 for d in ds):return 'all tied'
    if min(ds)<0<max(ds):return 'strict conflict'
    return 'ties plus one direction'
print('Stage alignment',Counter(map(category,aligned.values())))
print('Signs by primary, lower secondary, upper secondary',sorted(Counter(''.join(map(sign,ds)) for ds in aligned.values()).items()))
for i,j in combinations(range(3),2):
    print('Opposite stages',i+1,j+1,sum(ds[i]*ds[j]<0 for ds in aligned.values()))
print('Systems with any strict conflict',len({c for (c,t),ds in aligned.items() if category(ds)=='strict conflict'}))
