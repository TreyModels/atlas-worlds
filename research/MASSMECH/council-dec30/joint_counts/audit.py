"""Follow fixed matches from the earlier trajectories study. National aggregates only."""
from pathlib import Path
from hashlib import sha256
from collections import defaultdict,Counter
from fractions import Fraction as Q
import csv,sys,gzip
D=Path(__file__).resolve().parent
T=Path(sys.argv[1]) if len(sys.argv)>1 else D.parent.parent/'trajectories'
def check(path,h):
    assert sha256(path.read_bytes()).hexdigest()==h,path
check(D/'PLAN.md','d80924dbf4e0448db841756bfeb85f260edfcb596347e04547352dec59190200')
check(D/'INPUTS.sha256','871d960dbcabcd7b5cb261e7c12863e3ebb1851f0dd0385618d843f17f8a0233')
for line in (D/'INPUTS.sha256').read_text().splitlines():
    h,p=line.split()
    check(T/p,h)
def read(path):
    with (gzip.open if path.endswith('.gz') else open)(T/path,'rt',newline='') as f:
        yield from csv.DictReader(f)
def dump(name,rows):
    with (D/name).open('w',newline='') as f:
        w=csv.DictWriter(f,rows[0].keys(),lineterminator='\n')
        w.writeheader()
        for r in rows:
            w.writerow({k:format(float(x),'.13g') if isinstance(x,(float,Q)) else x for k,x in r.items()})
def key(r,who='code'):return r['stage'],r[who],int(r['year'])
def sign(x):return (x>0)-(x<0)
def pos(s):return Q(s) if s and Q(s)>0 else None
stages=['primary','lower','upper','tertiary']
data={key(r):r for r in read('data/panel.csv.gz')}
grade={key(r):(pos(r['duration']),pos(r['entry'])) for r in read('data/school_structure.csv.gz')}
matches=[r for r in read('results/pairs.csv') if r['kind'] in ['main','tight','region']]
indices=[key(r,s) for r in matches if r['kind']=='main' for s in ('left','right')]
members=set(indices)
assert len(members)==len(indices)==5402
rows={}
for v in read('results/transition_cases.csv'):
    st,c,t=k=key(v)
    assert k not in rows
    a,b=data[k],data[st,c,t+3]
    z=dict(stage=st,code=c,year=t,prior=v['prior'],state=v['outcome'],matched=int(k in members))
    for measure in ['roll','age','staff']:
        x,y=pos(a[measure]),pos(b[measure])
        z[measure+'0'],z[measure+'1']=a[measure],b[measure]
        z[measure+'_flag0'],z[measure+'_flag1']=a[measure+'_flag'],b[measure+'_flag']
        z[measure+'_pct']=100*(y/x-1) if x and y else None
        assert measure=='staff' or z[measure+'_pct'] is not None
    q0=100*Q(a['roll'])/Q(a['age'])
    q1=100*Q(b['roll'])/Q(b['age'])
    ch=q1-q0
    assert abs(float(ch)-float(v['change']))<1e-6
    assert z['state']==('up' if ch>=3 else 'down' if ch<=-3 else 'flat')
    age_level='upper' if st=='tertiary' else st
    years={grade.get((age_level,c,u),(None,None)) for u in range(t,t+4)}
    stable=len(years)==1 and None not in next(iter(years))
    present=z['staff_pct'] is not None
    clean=all(not val for h,val in z.items() if '_flag' in h)
    z.update(ratio0=q0,ratio1=q1,change_pp=ch,age_sign=sign(z['age_pct']),staff_present=int(present),
             structure_level=age_level,stable=int(stable),unflagged=int(clean),strict=int(clean and present and stable))
    rows[k]=z
assert len(rows)==8184 and members<=set(rows)
dump('periods.csv',list(rows.values()))
def outcome(z,cut,d):
    def ok(x):return int(d*x>=cut if cut else d*x>0)
    return ok(z['roll_pct']),ok(z['staff_pct']) if z['staff_present'] else None
def bounds(group,cut,d):
    hist=Counter(); per=defaultdict(list)
    for z in group:
        a,b=outcome(z,cut,d)
        hist[(a,b)]+=1
        per[z['code']].append((int(a and b==1),int(a and b!=0)))
    def weight(j):
        if not per:return None
        return sum(sum(q[j] for q in w)/len(w) for w in per.values())/len(per)
    low=hist[1,1]; high=low+hist[1,None]
    assert sum(hist.values())==len(group)
    return dict(n=len(group),systems=len(per),both=low,pupils_only=hist[1,0],staff_only=hist[0,1],neither=hist[0,0],
                missing_staff=hist[1,None]+hist[0,None],possible=high,low=low/len(group) if group else None,
                high=high/len(group) if group else None,system_low=weight(0),system_high=weight(1))
periods=[]
for stage in stages:
    cells=defaultdict(list)
    for z in rows.values():
        if z['stage']!=stage:continue
        groups=['all','matched' if z['matched'] else 'unmatched']
        if z['strict']:groups.append('strict')
        if z['year']<=2016:groups.append('through2019')
        levels=['any',z['state'],'nonpositive' if z['change_pp']<=0 else 'positive']
        if z['change_pp']<0:levels.append('negative')
        if z['change_pp']==0:levels.append('zero')
        for group in groups:
            for state in levels:
                for age in ['any',str(z['age_sign'])]:
                    cells[group,state,age].append(z)
    for (group,state,age),g in sorted(cells.items()):
        for cut in (2,0):
            for d in (1,-1):
                ans=dict(stage=stage,sample=group,state=state,age_sign=age,threshold=cut,direction=d,**bounds(g,cut,d))
                periods.append(ans)
                if group=='all' and state in ('nonpositive','flat','up','down') and age=='any' and cut==2:
                    print(stage,state,d,*[ans[k] for k in ('n','systems','both','possible','missing_staff')])
dump('summary.csv',periods)
pairs=[]
for v in matches:
    x,y=[rows[key(v,s)] for s in ['left','right']]
    assert x['prior']==y['prior']==v['prior']
    assert x['state']==v['left_outcome'] and y['state']==v['right_outcome']
    if x['change_pp']<y['change_pp']:x,y=y,x
    record=dict(kind=v['kind'],stage=x['stage'],year=x['year'],prior=x['prior'],discordant=int(x['state']!=y['state']),
                strict=int(x['strict'] and y['strict']),tie=int(x['change_pp']==y['change_pp']))
    for pref,z in [('higher',x),('lower',y)]:
        for k in ['code','state','change_pp','roll_pct','age_pct','staff_pct','staff_present']:
            record[pref+'_'+k]=z[k]
    for k in ('roll_pct','staff_pct','age_pct'):
        record[k+'_lead']=sign(x[k]-y[k]) if x[k]!=None and y[k]!=None else None
    pairs.append(record)
dump('paired.csv',pairs)
def rank(g):
    a=Counter();pos=0; rn=0;decline=0
    ids=set()
    for z in g:
        ids.update((z['higher_code'],z['lower_code']))
        if z['tie']:continue
        r,s=z['roll_pct_lead'],z['staff_pct_lead']
        a[r,s]+=1
        if r==s==1:
            pos+=int(min(z['higher_roll_pct'],z['higher_staff_pct'])>=2)
            rn+=int(min(z['higher_roll_pct'],z['higher_staff_pct'])>0)
            decline+=int(max(z['higher_roll_pct'],z['higher_staff_pct'])<0)
    n=sum(a.values()); missing=sum(a[i,None] for i in (-1,0,1))
    p=sum(a[1,j] for j in (0,-1));s=sum(a[j,1] for j in (0,-1))
    l=a[1,1];h=l+a[1,None]
    return dict(total=len(g),systems=len(ids),tie_ratio=len(g)-n,n=n,missing_staff=missing,both=l,pupils_only=p,
                staff_only=s,neither=n-missing-l-p-s,pupil_ties=sum(a[0,j] for j in [-1,0,1,None]),
                staff_ties=sum(a[j,0] for j in [-1,0,1]),possible=h,lower_both=a[-1,-1],lower_possible=a[-1,-1]+a[-1,None],
                both_and_rise2=pos,both_and_rise=rn,both_and_both_fall=decline,
                low=l/n if n else None,high=h/n if n else None,
                verdict='majority' if 2*l>n else 'below' if 2*h<n else 'open')
tabs=[];leave=[]
for stage in stages:
    for kind in ['main','tight','region']:
        target=[z for z in pairs if z['stage']==stage and z['kind']==kind]
        for label,pred in [('all',lambda z:True),('strict',lambda z:z['strict']),('through2019',lambda z:z['year']<=2016)]:
            for subset in ['all','different']:
                g=[z for z in target if pred(z) and (subset=='all' or z['discordant'])]
                des=dict(stage=stage,kind=kind,sample=label,subset=subset)
                res=rank(g)
                tabs.append(dict(**des,**res))
                if label=='all' and kind=='main':
                    print(stage,subset,*[res[k] for k in ['total','n','systems','missing_staff','both','possible','lower_both','both_and_rise2','verdict']])
                    for code in sorted({z[k+'_code'] for z in g for k in ['higher','lower']}):
                        leave.append(dict(**des,omitted=code,**rank([z for z in g if code not in (z['higher_code'],z['lower_code'])])))
assert sum(r['total'] for r in tabs if r['kind']=='main' and r['sample']==r['subset']=='all')==2701
assert sum(r['total'] for r in tabs if r['kind']=='main' and r['sample']=='all' and r['subset']=='different')==1336
dump('comparisons.csv',tabs)
dump('leave.csv',leave)
