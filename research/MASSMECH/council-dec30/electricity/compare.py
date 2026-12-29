"""Compare published national and school electricity changes. Run in this folder."""
from decimal import Decimal as D
from collections import Counter
from itertools import product
from hashlib import sha256
from pathlib import Path
import csv
def read(name,sha):
    f=Path(name)
    assert sha256(f.read_bytes()).hexdigest()==sha
    with f.open(newline='') as h:return list(csv.DictReader(h))
def write(name,rows):
    with open(name+'.csv','w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
data=read('panel.csv','a5f7b69faa947b4fb7320cba3c1d69a527989c46fdb63096f627b92a5653adc8')
un=read('national.csv','83057a653563da009d48f9205028c59a462952447195bb544b14f264b5e37660')
roster=Path('systems.txt').read_text().split()
p={(int(r['stage']),r['code'],int(r['year'])):r for r in data}
n={(r['code'],int(r['year'])):r for r in un}
assert len(n)==len(un) and len(p)==len(data) and len(set(roster))==217
def sig(d):
    return 'U' if d>0 else 'D' if d<0 else 'F'
def valid(x):
    return x and 0<=D(x)<=100

def exclusion(a,b,i,j):
    if not a or not b:return 'absent_school'
    if any(t['magnitude'] or not valid(t['school']) for t in [a,b]):return 'magnitude_or_invalid'
    if a['n_sources']!='1' or b['n_sources']!='1' or not a['source'] or a['source']!=b['source']:return 'source'
    if a['qualifier']!=b['qualifier'] or a['qualifier'] not in ('','NAT_EST','UIS_EST'):return 'qualifier'
    if any(not a[k] or not b[k] or D(a[k])!=D(b[k]) for k in ['entry','duration']):return 'structure'
    if not i or not j:return 'no_national'
    return a['qualifier'] or 'unflagged'
pairs=[]
loss=Counter()
for g,c,t in product(range(1,4),sorted(roster),range(2000,2020)):
    a,b=p.get((g,c,t)),p.get((g,c,t+5))
    i,j=n.get((c,t)),n.get((c,t+5))
    reason=exclusion(a,b,i,j)
    loss[g,reason]+=1
    if reason not in ('unflagged','NAT_EST','UIS_EST'):continue
    s0,s1,n0,n1=map(D,[a['school'],b['school'],i['pct'],j['pct']])
    ds=s1-s0
    dn=n1-n0
    ok=valid(a['population']) and valid(b['population'])
    dw=D(b['population'])-D(a['population']) if ok else None
    nature=i['nature']+j['nature']
    ceiling=('N' if n0==100 else '')+('S' if s0==100 else '') or 'neither'
    pairs.append(dict(stage=g,code=c,year=t,end=t+5,nature=nature,school_flag=reason,
                      ceiling=ceiling,n0=n0,n1=n1,s0=s0,s1=s1,dn=dn,ds=ds,sign=sig(dn)+sig(ds),
                      opposite=int(dn*ds<0),strong=int(dn*ds<0 and min(abs(dn),abs(ds))>=1),
                      dw=dw,wdi_sign=(sig(dw)+sig(ds) if ok else ''),source=a['source']))
write('pairs',pairs)
write('exclusions',[dict(stage=g,reason=k,n=v) for (g,k),v in sorted(loss.items())])
assert sum(loss.values())==3*217*20
summ=[]
def tab(g,title,d,wdi=False):
    sk='wdi_sign' if wdi else 'sign'
    rows=[r for r in d if r[sk]]
    signs=Counter(r[sk] for r in rows)
    opp=[r for r in rows if r[sk] in ('UD','DU')]
    strong=[r for r in opp if min(abs(r['dw' if wdi else 'dn']),abs(r['ds']))>=1]
    result=dict(stage=g,view=title,n=len(rows),systems=len({r['code'] for r in rows}),
                **{s:signs[s] for s in ('UU','UF','UD','FU','FF','FD','DU','DF','DD')},
                opposite=len(opp),sys_opp=len({r['code'] for r in opp}),strong=len(strong),
                sys_strong=len({r['code'] for r in strong}),missing_wdi=sum(not r['wdi_sign'] for r in d),
                both_opposite=sum(r['opposite'] and r['wdi_sign'] in ('UD','DU') for r in d))
    summ.append(result)
    if title in ('CC','all','CC-early','CC-open'):
        print(g,title,*(result[k] for k in ('n','systems','UU','UF','UD','FU','FF','FD','DU','DF','DD','opposite','sys_opp','strong','both_opposite')))
cc={}
for g in range(1,4):
    stage=[r for r in pairs if r['stage']==g]
    base=[r for r in stage if r['school_flag']=='unflagged']
    for q in ('UIS_EST','NAT_EST'):
        tab(g,q,[r for r in stage if r['school_flag']==q])
    for key in ['all']+[''.join(t) for t in product('CEM',repeat=2)]:
        sub=[r for r in base if key=='all' or key==r['nature']]
        tab(g,key,sub)
        if key=='CC':
            cc[g]={(r['code'],r['year']):r for r in sub}
        tab(g,key+'-WDI',[r for r in sub],True)
        tab(g,key+'-UNwithWDI',[r for r in sub if r['wdi_sign']])
        if key not in ('all','CC'):continue
        earliest={}
        for r in sub:earliest.setdefault(r['code'],r)
        tab(g,key+'-early',list(earliest.values()))
        for k in ('neither','N','S','NS'):
            tab(g,key+'-'+('open' if k=='neither' else k),[r for r in sub if r['ceiling']==k])
write('counts',summ)
tri=[]
for k in sorted(set(cc[1])&set(cc[2])&set(cc[3])):
    joint=[cc[g][k] for g in (1,2,3)]
    assert len({r['dn'] for r in joint})==1
    s=''.join(sig(r['ds']) for r in joint)
    status='source_differs' if len({r['source'] for r in joint})>1 else (
           'all_flat' if s=='FFF' else 'all_up' if s=='UUU' else 'all_down' if s=='DDD'
           else 'opposing' if 'D' in s and 'U' in s else 'some_flat')
    tri.append(dict(code=k[0],year=k[1],signs=s,status=status,dn=joint[0]['dn'],
                    primary=joint[0]['ds'],lower=joint[1]['ds'],upper=joint[2]['ds']))
write('three_levels',tri)
print('Joint',len(tri),Counter(r['status'] for r in tri),len({r['code'] for r in tri if r['status']!='source_differs'}))
