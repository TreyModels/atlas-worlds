"""Estimate education spending per dependent child in Eurostat household-type cells."""
import argparse
import hashlib
import json
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import t
from private_public import euro, ISO, OUT


def build(raw):
    folder=raw/'public-private'
    files=[folder/f for f in ['shares.json','hh-totals.json','characteristics.json']]
    source=[euro(f) for f in files]
    tags=['geo','hhcomp','time']
    def named(d,name):
        return d.set_index(tags)[['value','flag']].rename(columns={'value':name,'flag':name+'_flag'})
    d=named(source[0],'permille').join(named(source[1].query('unit=="PPS_HH"'),'budget'),how='inner')
    d=d.join(named(source[2].query('hhcaract=="PER"'),'persons'),how='inner').reset_index()
    d=d[d.hhcomp.isin(['A2_DCH','A1_DCH'])].copy()
    d['code']=d.geo.map(ISO)
    d['children']=d.persons-d.hhcomp.map({'A2_DCH':2,'A1_DCH':1})
    d['year']=d.time.astype(int)
    d['education']=d.budget*d.permille/1000
    d['per_child']=d.education/d.children.where(d.children>0)
    d.dropna(subset=['code']).to_csv(OUT/'family_budget_inputs.csv',index=False,float_format='%.12g')
    (OUT/'family_budget_hashes.json').write_text(json.dumps({p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files},indent=2)+'\n')


def fit(d,control):
    f=d.copy()
    wave=pd.get_dummies(f.year,drop_first=True,dtype=float)
    X=np.column_stack([np.ones(len(f)),f.x,*([f.budget_change] if control else []),wave])
    inv=np.linalg.pinv(X)
    y=f.y.to_numpy()
    b=inv@y
    resid=y-X@b
    scores=pd.Series(inv[1]*resid).groupby(f.code.to_numpy()).sum()
    n,g=len(f),f.code.nunique()
    se=np.linalg.norm(scores)*np.sqrt(g/(g-1)*(n-1)/(n-np.linalg.matrix_rank(X)))
    half=t.ppf(.975,g-1)*se
    return dict(countries=g,intervals=n,elasticity=b[1],low=b[1]-half,high=b[1]+half,
                p_fixed_budget=2*t.sf(abs((b[1]+1)/se),g-1),p_constant_per_child=2*t.sf(abs(b[1]/se),g-1))


def analyze():
    inputs=pd.read_csv(OUT/'family_budget_inputs.csv',keep_default_na=False)
    results=[];ledger=[]
    for group,g in inputs.groupby('hhcomp'):
        for spec in ['main','pre2020','unflagged','earliest_to_latest','omit_each']:
            data=g[g.year.ge(2005)&g.children.ge(1)&g.per_child.gt(0)].copy()
            data=data[~(data.permille_flag+data.budget_flag+data.persons_flag).str.contains('u')]
            if spec=='unflagged': data=data[(data.permille_flag+data.budget_flag+data.persons_flag).eq('')]
            if spec=='pre2020': data=data[data.year.lt(2020)]
            data=data.sort_values(['code','year'])
            if spec=='earliest_to_latest':
                data=pd.concat([data.groupby('code').head(1),data.groupby('code').tail(1)]).drop_duplicates().sort_values(['code','year'])
            cols=['year','children','budget','per_child','education','permille']
            last=data.groupby('code')[cols].shift()
            d=data.assign(start=last.year,x=np.log(data.children/last.children),
                          budget_change=np.log(data.budget/last.budget),y=np.log(data.per_child/last.per_child),
                          edu_change=np.log(data.education/last.education),share_change=np.log(data.permille/last.permille)).dropna(subset=['x','y']).copy()
            if spec!='earliest_to_latest': d=d[d.year.sub(d.start).eq(5)]
            assert np.allclose(d.y,d.edu_change-d.x)
            if spec!='omit_each': ledger.append(d.assign(spec=spec))
            if d.code.nunique()<10: continue
            for code in sorted(d.code.unique()) if spec=='omit_each' else ['']:
                q=d[d.code.ne(code)]
                for control in [False,True]:
                    results.append(dict(household=group,spec=spec,omitted=code,adjust_budget=control,**fit(q,control)))
    pd.DataFrame(results).to_csv(OUT/'family_budget_estimates.csv',index=False,float_format='%.10g')
    pd.concat(ledger).to_csv(OUT/'family_budget_intervals.csv',index=False,float_format='%.10g')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--raw',type=Path,default=Path.home()/'overnight-research-local')
    p.add_argument('--from-archive',action='store_true')
    args=p.parse_args()
    if not args.from_archive: build(args.raw)
    analyze()
