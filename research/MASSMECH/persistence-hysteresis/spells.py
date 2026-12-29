"""Define premium spells and matched histories without any spending outcomes."""
from pathlib import Path
import numpy as np
import pandas as pd

HERE=Path(__file__).resolve().parent
RULES=['main','sharp','weak','stable','recovered']
STAGES=['primary','secondary','tertiary']
IDS=['code','stage','definition','source','notes']
FIRST=['code','definition','rule']
def write(a,name):
    pd.DataFrame(a).to_csv(HERE/(name+'.csv'),index=False,float_format='%.11g')

def build(pay):
    w=[];events=[]
    for key,g in pay.groupby(IDS,sort=True):
        z=dict(zip(IDS,key))
        m=dict(zip(g.year,g.premium))
        assert len(m)==len(g)
        for t in sorted(m):
            if not all(j in m for j in range(t-1,t+4)):continue
            b=(m[t]+m[t-1])/2
            post=np.array([m[t+j] for j in [1,2,3]])
            r=[k for k,s in [('main',5),('sharp',10),('weak',2)] if
                b>=s and m[t]>0 and m[t+1]<=m[t]-s and np.all(post<=b-s)]
            if b>=5 and m[t]>0:
                if m[t+1]<=min(m[t],b)-5 and m[t+3]>=b-2:r.append('recovered')
                if np.max(abs(post-b))<=2:r.append('stable')
            later=np.array([m[t+j] for j in [4,5,6] if t+j in m])
            back=all(t+j in m for j in [-3,-2])
            record=dict(**z,t=t,baseline=b,first_drop=m[t]-m[t+1],max_after=max(post),
                abs10=bool(np.all(post<=100*np.log(1.10))),parity=m[t+3]<=0,
                absolute_ratio=np.exp(m[t+3]/100),later_n=len(later),
                still_low=len(later)==3 and bool(np.all(later<=b-5)),
                known_above_cut=bool(np.any(later>b-5)),known_recovered=bool(np.any(later>=b-2)),
                prior_full=back,prior_rise=back and m[t]-m[t-3]>=5,
                roundtrip=back and m[t]-m[t-3]>=5 and abs(m[t+3]-m[t-3])<=5)
            record.update({('m' if h<0 else 'p')+str(abs(h)):m.get(t+h,np.nan) for h in range(-3,7)})
            w.append(dict(**record,rules=' '.join(r)))
            for rule in r:events.append(dict(**record,rule=rule))
    e=pd.DataFrame(events).sort_values(FIRST+['t','source','notes']).reset_index(drop=True)
    e['first']=~e.duplicated(FIRST)
    e['first2000']=(e.t>=2000)&~e[e.t>=2000].duplicated(FIRST).reindex(e.index,fill_value=True)
    e['annual']=~e.duplicated(FIRST+['t'])
    e['id']=['E%04d'%i for i in range(len(e))]
    coverage=[]
    q=pd.DataFrame(w)
    for k,z in pay.groupby('definition'):
        u=q[q.definition==k]
        f=e[(e.definition==k)&e['first']]
        d=dict(definition=k,stage=z.stage.iloc[0],paired_years=len(z),pay_countries=z.code.nunique(),
            continuous_windows=len(u),continuous_countries=u.code.nunique())
        for label in RULES:d[label]=int(sum(f.rule==label))
        for col in ['abs10','parity','still_low','known_above_cut','known_recovered','roundtrip']:
            d[col]=int(f.loc[f.rule=='main',col].sum())
        coverage.append(d)
    return q,e,pd.DataFrame(coverage)

def histories(e):
    pairs=[]
    for row in e[(e.rule=='main')&e['first']].itertuples():
        candidates=e[(e.code==row.code)&(e.definition==row.definition)&(e.source==row.source)&(e.notes==row.notes)]
        for other in ['stable','recovered']:
            v=candidates[candidates.rule==other].copy()
            v['dt']=abs(v.t-row.t);v['dp']=abs(v.p3-row.p3)
            v=v[v.dt.between(5,10)&v.dp.le(5)].sort_values(['dp','dt','t'])
            result=dict(code=row.code,stage=row.stage,definition=row.definition,id=row.id,t=row.t,p3=row.p3,
                comparator=other,eligible=len(v),match_id='',other_t=np.nan,other_p3=np.nan)
            if len(v):
                h=v.iloc[0]
                result.update(match_id=h.id,other_t=h.t,other_p3=h.p3)
            pairs.append(result)
    return pd.DataFrame(pairs)

if __name__=='__main__':
    q,e,c=build(pd.read_csv(HERE/'premiums.csv'))
    write(q,'eligible');write(e,'events');write(c,'coverage');write(histories(e),'matches')
    print(len(e),'events including sensitivities')
    print(c.to_string(index=False))
