"""Compare how the UIS duration reports changed. Inputs are national aggregates."""
import csv
import math
import statistics
from collections import Counter,defaultdict
from pathlib import Path
from hashlib import sha256

for fn,h in [('reports.csv','ef61b02337068299dafcb7a949540e320edbd7dbddca4ce767e5f3d41a8de1a4'),
             ('systems.txt','a2c83b20004ecd3910d238247137705d15fa59af5adc072bd2cf4c3fb1f94718')]:
    if sha256(Path(fn).read_bytes()).hexdigest()!=h:
        raise ValueError('Wrong snapshot '+fn)
systems=Path('systems.txt').read_text().splitlines()
records={}
with open('reports.csv',newline='') as f:
    for r in csv.DictReader(f):
        var=r['id'].split('.')
        k=(r['edition'],r['code'],int(r['year']),var[-1],var[-2] if len(var)>1 else 'age')
        assert k not in records
        records[k]=r

def read(version,c,y,level,v):
    row=records.get((version,c,y,level,v))
    if row is None: return 'absent',None
    mag=row['magnitude']
    if row['qualifier']: return 'qualified',None
    if mag not in ('','NIL'):return 'magnitude_'+mag,None
    if row['value']=='': return 'missing',None
    val=float(row['value'])
    if not math.isfinite(val) or val<0 or (mag=='NIL' and val!=0):
        return 'inconsistent',None
    if row['source'] in ('','NA','conflict'):return 'source_unknown',None
    return '',(val,row['source'],mag)

def entrance(c,t):
    age=[]
    for y in range(t-1,t+2):
        r=records.get(('age',c,y,'299905','age'))
        if r is None or r['magnitude'] or r['qualifier'] or not r['value']:return 'unavailable'
        age.append(float(r['value']))
    if min(age)<=0:return 'unavailable'
    return 'stable' if len(set(age))==1 else 'changed'

def get(version,c,t,level,vars_):
    triples={}
    sources=set()
    nil=False
    for v in vars_:
        values=[]
        for y in range(t-1,t+2):
            err,item=read(version,c,y,level,v)
            if err:return err,None
            value,source,mag=item
            sources.add(source)
            nil=nil or mag=='NIL'
            values.append(value)
        triples[v]=values
    if len(sources)!=1:return 'source_break',None
    return '',(triples,sources,nil)

def status(x):
    if x[1]>x[0]:return 'increase' if x[2]>=x[1] else 'temporary'
    if x[1]<x[0]:return 'shorter_retained' if x[2]<=x[1] else 'shorter_other'
    return 'same'

def rel(x,target):
    return 'shorter' if x<target else ('equal' if x==target else 'longer')

def event(c,t,level,v,vals,age):
    other='COMP' if v=='FREE' else 'FREE'
    x,y=vals[0][v], vals[0][other]
    a,b,d=[rel(q,x[1]) for q in y]
    first=next((k for k,q in zip(('before','same_report','next_report'),y) if q>=x[1]),'not_reached')
    return dict(level=level,code=c,t=t,extension=v,old=x[0],new=x[1],following=x[2],
                other_old=y[0],other_now=y[1],other_following=y[2],
                prior=a,at_change=b,after=d,first=first,other_move=rel(y[1],y[0]),
                nil=int(vals[2]),entrance_age=age)

def save(name,rows):
    with open(name+'.csv','w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)

def nsys(g):
    return len(set(r['code'] for r in g))

def describe(g):
    result=dict(extensions=len(g),systems=nsys(g))
    for label,col,value in [
        ('before','first','before'),('same_report','first','same_report'),
        ('next_report','first','next_report'),('not_reached','first','not_reached'),
        ('short_at_change','at_change','shorter'),('short_after','after','shorter'),
        ('other_rose','other_move','longer'),('other_same','other_move','equal'),
        ('other_fell','other_move','shorter')]:
        subset=[r for r in g if r[col]==value]
        result[label]=len(subset)
        result[label+'_systems']=nsys(subset)
        if label in ('before','short_at_change'):
            by=defaultdict(list)
            for r in g:by[r['code']].append(r[col]==value)
            result[label+'_share']=len(subset)/len(g) if len(by)>=10 else ''
            result[label+'_eq_weight']=statistics.mean(statistics.mean(v) for v in by.values()) if len(by)>=10 else ''
    assert sum(result[k] for k in ['before','same_report','next_report','not_reached'])==len(g)
    return result

windows,events,coverage,summaries,bounds,movements,positions,joint=[],[],[],[],[],[],[],[]
for level in ['1T3','02']:
    pair=('COMP','FREE')
    obs=defaultdict(list)
    changes=defaultdict(Counter)
    for c in systems:
        for t in range(2001,2025):
            age=entrance(c,t)
            f_err,f=get('feb',c,t,level,pair)
            n_err,n=get('nov',c,t,level,pair)
            reason=('nov_'+n_err if n_err else 'feb_'+f_err if f_err else
                    'revised_source' if n[1]!=f[1] else 'revised_value' if n[0]!=f[0] else '')
            audit=dict(level=level,code=c,t=t,nov=n_err or 'ok',feb=f_err or 'ok',common=reason or 'ok')
            for v in pair:
                err,focus=get('nov',c,t,level,[v])
                audit['nov_'+v]=err or status(focus[0][v])
                if not err and status(focus[0][v])=='increase':
                    coverage.append(dict(level=level,code=c,t=t,extension=v,common=reason or 'ok'))
                for label,vals in [('feb',f),('nov',n),('main',n if not reason else None)]:
                    if vals is None:continue
                    st=status(vals[0][v])
                    changes[label,v][st]+=1
                    if st=='increase':
                        record=event(c,t,level,v,vals,age)
                        obs[label,v].append(record)
                        events.append(dict(sample=label,**record))
            windows.append(audit)
    for v in pair:
        g=obs['main',v]
        for label in ['main','nov','feb']:
            a=changes[label,v]
            movements.append(dict(level=level,focus=v,sample=label,windows=sum(a.values()),
                                  **{k:a[k] for k in ['increase','temporary','same','shorter_retained','shorter_other']}))
        seen=set()
        first=[]
        for r in g:
            if r['code'] not in seen:first.append(r)
            seen.add(r['code'])
        for label,sample in [('main',g),('nov',obs['nov',v]),('feb',obs['feb',v]),
                             ('no_NIL',[r for r in g if not r['nil']]),
                             ('age_stable',[r for r in g if r['entrance_age']=='stable']),
                             ('first',first)]:
            s=describe(sample)
            summaries.append(dict(level=level,focus=v,sample=label,**s))
            if label=='main':
                print(level,v, {k:s[k] for k in ('extensions','systems','before','same_report','next_report','not_reached','short_at_change','other_rose')})
                base=[r for r in coverage if r['extension']==v and r['level']==level]
                assert sum(r['common']=='ok' for r in base)==len(g)
                un=len(base)-len(g)
                bounds.append(dict(level=level,focus=v,nov_extensions=len(base),unresolved=un,
                                   prior_low=s['before'],prior_high=s['before']+un,
                                   short_low=s['short_at_change'],short_high=s['short_at_change']+un))
        for when in ['prior','at_change','after']:
            for value in ['shorter','equal','longer']:
                sub=[r for r in g if r[when]==value]
                positions.append(dict(level=level,focus=v,when=when,relation=value,n=len(sub),systems=nsys(sub)))
        for change in ['shorter','equal','longer']:
            for length in ['shorter','equal','longer']:
                sub=[r for r in g if r['other_move']==change and r['at_change']==length]
                joint.append(dict(level=level,focus=v,other_move=change,other_length=length,n=len(sub),systems=nsys(sub)))
for name,rows in [('windows',windows),('events',events),('focal',coverage),('summary',summaries),
                  ('bounds',bounds),('movements',movements),('position',positions),('joint',joint)]:
    save(name,rows)
