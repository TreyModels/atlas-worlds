"""Independent verification using public aggregate tables. See QC.md."""
import math, gzip, csv, hashlib, sys
from statistics import mean, stdev, median
from pathlib import Path
from collections import defaultdict,Counter
from scipy.stats import t as dist
D=Path(__file__).resolve().parents[1]
A=D/'accounts'
STAGES=['primary','secondary','tertiary']

def csvread(p):
    with (gzip.open if p.suffix=='.gz' else open)(p,'rt',encoding='utf-8-sig',newline='')as f:
        return list(csv.DictReader(f))

def key(r):return r['code'],r['stage'],int(r['year'])
def kw(r):return r['code'],r['stage'],int(r['start'])
def pos(n):return float(n or 0)>0
def eq(a,b):
    if a is None:assert not b,(a,b)
    elif not math.isclose(float(a),float(b),rel_tol=1e-7,abs_tol=1.e-7):raise ValueError((a,b))
def verify(p,expected):
    assert hashlib.sha256(p.read_bytes()).hexdigest()==expected,p.name
    return p

def inputs(previous):
    gh={}
    for name,path,h in [('g','government/spending.csv','fb09dbb4b5d7c50108ecfb6ddb0d6fb85b95337cefa3fcc9f8326c3fea4cecdc'),
                        ('h','household.csv','a370fbc9888b598819490bcc45f95c77c60ef6ede50abea1d75afa54354c99e9')]:
        r=csvread(verify(previous/path,h))
        gh[name]={key(row):row for row in r if pos(row['population'])and pos(row['real_total'])}
        if name=='g':
            pop={key(row):row['population']for row in r if row['population']}
            for o in csvread(A/'oecd_input.csv'):
                eq(pop.get(key(o)),o['population'])
    joint=set(gh['g'])&set(gh['h'])
    z=csvread(D/'matched.csv');assert len(z)==len(joint)
    for r in z:
        k=key(r)
        for j in ['g','h']:
            eq(gh[j][k]['population'],r['population'])
            eq(gh[j][k]['real_total'],r['real_total_'+j])
    earlier=csvread(verify(previous/'main_cases.csv','4135dd0682d6730aa2025528eaf240ef6e0ef3e09f6dc55c25b18f4c0fae087b'))
    k=lambda row:(row['code'],row['stage'],row['t'],row['id'])
    assert set(map(k,earlier))==set(map(k,csvread(D/'episodes.csv')))==set(map(k,csvread(A/'dates.csv')))
    print('Confirmed',len(joint),'paired years and all 54 exposure dates against the earlier release.')

def directional():
    paired={}
    for row in csvread(D/'matched.csv'):
        p=float(row['population'])
        paired[key(row)]=tuple(float(row['real_total_'+k])/p for k in 'gh')
    def changes(c,s,t,n=3):
        if (c,s,t)in paired and(c,s,t+n)in paired:
            return tuple(100*(y/x-1)for x,y in zip(paired[c,s,t],paired[c,s,t+n]))
    w={k:changes(*k)for k in paired if changes(*k)}
    def compare(r,p):
        g,h=p
        eq(g,r['government']);eq(h,r['household'])
        if g<0<h:
            eq(-g/h,r['ratio_needed']);eq(-g/(h-g),r['share_needed'])
        else:assert not r['ratio_needed'] and not r['share_needed']
    rows=csvread(D/'windows.csv')
    assert len(rows)==len(w) and set(w)==set(map(kw,rows))
    for r in rows:
        c,s,t=kw(r)
        assert int(r['end'])==t+3
        compare(r,w[c,s,t])
        assert str(all((c,stage,t)in w for stage in STAGES))==r['balanced']
    slots=set();original=set()
    for r in csvread(D/'availability.csv'):
        c,s,t=r['code'],r['stage'],int(r['t'])
        a,b={'during':(0,3),'after':(3,6),'net':(0,6),'separated':(4,7)}[r['interval']]
        assert int(r['start'])==t+a and int(r['end'])==t+b
        ch=changes(c,s,t+a,b-a)
        if ch:compare(r,ch)
        else:assert not r['government']and not r['household']
        if ch and a==3:original.add((c,s,t+3))
        slots.add((c,s,r['interval']))
    assert len(slots)==216 and len(original)==14 and original==set(map(kw,csvread(D/'original.csv')))
    balanced={(c,s,t)for c,_,t in original if all((c,f,t)in w for f in STAGES)for s in STAGES}
    assert balanced==set(map(kw,csvread(D/'original_dates_three_stages.csv')))
    stats={}
    for s in STAGES:
        for label in ['simultaneous','forward','reverse']:
            groups=defaultdict(list)
            for (c,stage,t),pair in w.items():
                if stage!=s:continue
                other=pair if label=='simultaneous'else w.get((c,stage,t+4))
                if not other:continue
                if label=='reverse':pair,other=other,pair
                groups[c].append((pair[0]<0,int(other[1]>0)))
            y=[];n=0
            for data in groups.values():
                cuts=[r for cut,r in data if cut]
                others=[r for cut,r in data if not cut]
                if cuts and others:
                    y.append(100*(mean(cuts)-mean(others)));n+=len(data)
            beta=mean(y);se=stdev(y)/math.sqrt(len(y))
            tcrit=dist.isf(.025,len(y)-1)
            stats[s,label]=dict(n=len(y),windows=n,diff_pp=beta,se=se,lo95=beta-tcrit*se,hi95=beta+tcrit*se,
                p=2*dist.sf(abs(beta/se),len(y)-1))
    previous=0.
    for i,z in enumerate(sorted(stats.values(),key=lambda a:a['p'])):
        previous=max(previous,min(1.,(9-i)*z['p']));z['holm']=previous
    for r in csvread(D/'tests.csv'):
        for k,v in stats[r['stage'],r['timing']].items():eq(v,r[k])
    print('Verified',len(w),'expenditure windows, 216 fixed-date slots, 14 paired cases,',len(balanced)//3,'all-level dates, all nine estimates and Holm.')

if __name__=='__main__':
    if len(sys.argv)>1:inputs(Path(sys.argv[1]))
    directional()
