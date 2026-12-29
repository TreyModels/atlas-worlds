"""Frozen primary-school counts and ratio identities. No household or student records."""
from eligibility import D,Path,save,support,observed,structure,defaultdict,Counter,argparse
from fractions import Fraction
import math
import numpy as np

def direction(v):return 'increase' if v>0 else 'decrease' if v<0 else 'unchanged'
def state(v):return 'rise' if v>=3 else 'fall' if v<=-3 else 'pause'
def number(v):return float(v) if isinstance(v,Fraction) else v
def calculate(z,r):
    c=r['code'];t=r['origin'];a=z[c,t];b=z[c,t+3]
    out={k:r[k] for k in ('code','region','origin','end','eligible','with_estimates')}
    out['entry']=a['entry'];out['duration']=a['duration']
    for k in ('T','R','A'):
        out[k+'0']=a[k];out[k+'3']=b[k];out['d'+k]=b[k]-a[k]
    out['N0']=a['T']-a['R'];out['N3']=b['T']-b['R'];out['dN']=out['N3']-out['N0']
    dt=out['dT'];dr=out['dR'];dn=out['dN']
    assert dt==dr+dn and min(out['N0'],out['N3'])>=0
    out['roll']=direction(dt)
    sign=1 if dt>0 else -1
    out['component']=('unchanged total' if dt==0 else 'opposite or zero' if sign*dr<=0 else 'partial' if abs(dr)<abs(dt) else 'full or more')
    out['nonrepeater_direction']=direction(dn)
    for k in ['T','R','N']:
        q0=100*Fraction(out[k+'0'])/Fraction(a['A'])
        q3=100*Fraction(out[k+'3'])/Fraction(b['A'])
        out['ratio_'+k+'0']=q0;out['ratio_'+k+'3']=q3
        out['delta_ratio_'+k]=q3-q0
    dp=out['delta_ratio_T']
    assert dp==out['delta_ratio_N']+out['delta_ratio_R']
    out['ratio_state']=state(dp);out['ratio_sign']=direction(dp)
    out['different_sign']=int(direction(dp)!=direction(dt))
    out['opposite_sign']=int(dp*Fraction(dt)<0)
    inv0=1/Fraction(a['A']);inv3=1/Fraction(b['A'])
    out['R_count_pp']=50*Fraction(dr)*(inv0+inv3)
    out['N_count_pp']=50*Fraction(dn)*(inv0+inv3)
    out['age_pp']=50*Fraction(a['T']+b['T'])*(inv3-inv0)
    assert dp==out['R_count_pp']+out['N_count_pp']+out['age_pp']
    out['staff0']=out['staff3']=out['dStaff']=out['staff_log_growth']=''
    if all(observed(y,'staff') and y['staff']>0 for y in [a,b]):
        out.update(staff0=a['staff'],staff3=b['staff'],dStaff=b['staff']-a['staff'],staff_log_growth=100*math.log(b['staff']/a['staff']))
    p=z[c,t-4];q=z[c,t-1]
    out['prior_state']='unknown';out['prior_pp']=''
    if (all(observed(y,k) and y[k]>0 for y in [p,q] for k in ['T','A'])
        and structure([z[c,j] for j in range(t-4,t+4)])):
        prior=100*(Fraction(q['T'])/Fraction(q['A'])-Fraction(p['T'])/Fraction(p['A']))
        out['prior_pp']=prior;out['prior_state']=state(prior)
    out['spaced']=int(r['eligible'] and (t-2002)%3==0)
    out['before2020']=int(r['eligible'] and t+3<2020)
    out['below90']=int(r['eligible'] and out['ratio_T0']<90)
    out['bounded']=int(r['eligible'] and abs(dp)<=20 and max(out['ratio_T0'],out['ratio_T3'])<=130)
    return {k:number(v) for k,v in out.items()}

def country_means(rows,field):
    vals=defaultdict(list)
    for r in rows:
        if r[field]!='':vals[r['code']].append(r[field])
    return [math.fsum(v)/len(v) for key,v in sorted(vals.items())]
def stats(rows):
    by=Counter(r['code'] for r in rows)
    return dict(periods=len(rows),systems=len(by))
def share(sample,scope,direction,group,base,events):
    d=Counter(v['code'] for v in base)
    n=Counter(v['code'] for v in events)
    x=np.array([100*n[c]/d[c] for c in sorted(d)])
    lo=hi=''
    if len(x)>=12:
        rng=np.random.default_rng(301230)
        v=x[rng.integers(0,len(x),size=(10000,len(x)))].mean(axis=1)
        lo,hi=np.quantile(v,[.025,.975])
    return dict(sample=sample,scope=scope,direction=direction,category=group,periods=len(base),systems=len(d),
                events=len(events),event_systems=len(n),period_pct=100*len(events)/len(base) if base else '',
                equal_system_pct=x.mean() if len(x) else '',low=lo,high=hi)
def summarize(rows,out):
    shares=[];components=[];cross=[];transitions=[];systems=[];samples=[]
    for name in ['eligible','spaced','before2020','below90','with_estimates','bounded']:
        b=[r for r in rows if r[name]]
        samples.append(dict(sample=name,**stats(b),regions=len(set(r['region'] for r in b)),
                            staff=sum(r['dStaff']!='' for r in b),prior=sum(r['prior_state']!='unknown' for r in b)))
        groups=[('all',b)]
        if name=='eligible':
            groups.extend((reg,[r for r in b if r['region']==reg]) for reg in sorted(set(r['region'] for r in b)))
        for scope,h in groups:
            for d in ['increase','decrease','unchanged']:
                x=[r for r in h if r['roll']==d]
                shares.append(share(name,scope,'all',d,h,x))
                bins=['opposite or zero','partial','full or more'] if d!='unchanged' else ['unchanged total']
                for k in bins:
                    v=[r for r in x if r['component']==k]
                    shares.append(share(name,scope,d,k,x,v))
                    if name=='eligible' and scope=='all':
                        for code in sorted(set(r['code'] for r in x)):
                            sys=[r for r in x if r['code']==code]
                            hits=sum(r['component']==k for r in sys)
                            systems.append(dict(code=code,region=sys[0]['region'],direction=d,category=k,periods=len(sys),events=hits,percent=100*hits/len(sys)))
        shares.append(share(name,'all','all','different signs',b,[r for r in b if r['different_sign']]))
        shares.append(share(name,'all','all','strictly opposite signs',b,[r for r in b if r['opposite_sign']]))
        for d in ['increase','decrease','unchanged']:
            x=[r for r in b if r['roll']==d]
            for sign in ['increase','decrease','unchanged']:
                v=[r for r in x if r['ratio_sign']==sign]
                cross.append(dict(sample=name,roll=d,ratio_sign=sign,**stats(v)))
        for prior in ['rise','pause','fall','unknown']:
            x=[r for r in b if r['prior_state']==prior]
            for dest in ['rise','pause','fall']:
                v=[r for r in x if r['ratio_state']==dest]
                transitions.append(share(name,'all',prior,dest,x,v))
        for field,bins in [('ratio_state',['rise','pause','fall']),('roll',['increase','decrease','unchanged']),('all',['total'])]:
            for cat in bins:
                x=b if field=='all' else [r for r in b if r[field]==cat]
                record=dict(sample=name,by=field,category=cat,**stats(x))
                st=[r for r in x if r['dStaff']!='']
                record.update(staff_periods=len(st),staff_systems=len(set(r['code'] for r in st)))
                for var in ['delta_ratio_T','delta_ratio_R','delta_ratio_N','R_count_pp','N_count_pp','age_pp','dT','dR','dN','dA','dStaff','staff_log_growth']:
                    means=country_means(x,var)
                    record[var]=math.fsum(means)/len(means) if means else ''
                components.append(record)
    save(out,'samples',samples);save(out,'shares',shares);save(out,'ratio_terms',components)
    save(out,'signs',cross);save(out,'transitions',transitions);save(out,'systems',systems)
    for r in shares:
        if r['category']=='full or more' and r['direction']=='increase' and r['scope']=='all':print(r,flush=True)
def run(out):
    z,origins=support(out)
    rows=[calculate(z,r) for r in origins if r['with_estimates']]
    save(out,'periods',rows);summarize(rows,out)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--out',type=Path,default=D/'results')
    run(p.parse_args().out)
