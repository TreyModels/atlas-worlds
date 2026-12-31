"""Identify feasible allocations of high-skill jobs to education groups."""
import pandas as pd
import numpy as np
from pathlib import Path
from scipy.optimize import linprog
root=Path(__file__).resolve().parent
keys=['code','year','source']
def tables():
    w=pd.read_csv(root.parent/'youth-entry'/'occupation_counts.csv.gz').set_index(keys)
    o=pd.read_csv(root.parent/'youth-entry'/'age_occupation.csv.gz').set_index(keys)
    y=pd.read_csv(root.parent/'youth-level'/'observed.csv.gz')
    y=y[y.clean&y.age.isin(['20-24','25-29'])&y.education.isin(['intermediate','advanced'])&y.type.eq('e_count')]
    y['band']=y.education.str[0]+y.age.str[:2]
    y=y.pivot(index=keys,columns='band',values='value')
    p=pd.read_csv(root.parent/'youth-graduates'/'attainment.csv.gz')
    p=p[p.age.eq('25-29')&p.edu.isin(['INT','ADV','TOTAL'])].pivot(index=keys,columns='edu',values='POP_3WAP')
    q=w.join(o).join(y).join(p.add_prefix('population_'))
    q=q[q.index.get_level_values('code')!='USA']
    for k in ['ADV','INT','TOTAL','20','25']:
        q=q[q['L34_'+k].between(0,q['TOTAL_'+k])&q['TOTAL_'+k].gt(0)&q['X_'+k].fillna(0).le(.05*q['TOTAL_'+k])]
    q=q.dropna(subset=['a20','i20','a25','i25','population_ADV','population_INT','population_TOTAL'])
    q=q[(q.i25>0)&(q.a25>0)&(q.i25<=q.population_INT*1.001)&(q.a25<=q.population_ADV*1.001)]
    q=q[(q.population_ADV+q.population_INT<=q.population_TOTAL*1.001)]
    q=q[(q.i20+q.a20<=q.TOTAL_20*1.001)&(q.i25+q.a25<=q.TOTAL_25*1.001)]
    return q.reset_index()

def allocate(r):
    # Education groups: intermediate, tertiary, all other. Age bands: 20–24, 25–29, rest.
    n=np.array([[r.i20,r.a20,r.TOTAL_20-r.i20-r.a20],
                [r.i25,r.a25,r.TOTAL_25-r.i25-r.a25],
                [r.TOTAL_INT-r.i20-r.i25,r.TOTAL_ADV-r.a20-r.a25,0.]])
    n[2,2]=r.TOTAL_TOTAL-n.sum()
    if n.min() < -.01:return None
    n=np.maximum(n,0)
    rows=[r.L34_20,r.L34_25,r.L34_TOTAL-r.L34_20-r.L34_25]
    cols=[r.L34_INT,r.L34_ADV,r.L34_TOTAL-r.L34_INT-r.L34_ADV]
    if min(rows+cols)<-.01:return None
    A=np.vstack([np.kron(np.eye(3),np.ones((1,3))),np.tile(np.eye(3),3)])
    objective=np.zeros(9)
    objective[3]=1
    sol=[]
    for sign in [1,-1]:
        result=linprog(sign*objective,A_eq=A,b_eq=rows+cols,bounds=list(zip(np.zeros(9),n.ravel())),method='highs')
        if not result.success:return None
        sol.append(result.x[3])
    lo,hi=sol
    return dict(code=r.code,year=r.year,source=r.source,grad_share=100*r.population_ADV/r.population_TOTAL,
                grad_worker_share=100*r.a25/r.TOTAL_25,intermediate_share=100*r.i25/r.TOTAL_25,
                high_share=100*r.L34_25/r.TOTAL_25,high_intermediate_all=100*r.L34_INT/r.TOTAL_INT,
                high_grad_all=100*r.L34_ADV/r.TOTAL_ADV,employment=100*r.i25/r.population_INT,
                lo=100*lo/r.i25,hi=100*hi/r.i25,pop_lo=100*lo/r.population_INT,pop_hi=100*hi/r.population_INT,
                loose_lo=100*max(0,r.L34_25+r.i25-r.TOTAL_25)/r.i25,loose_hi=100*min(r.L34_25,r.i25)/r.i25)

def run():
    q=tables()
    print('joined',len(q),q.code.nunique())
    rows=[allocate(r) for r in q.itertuples()]
    d=pd.DataFrame([r for r in rows if r is not None])
    print('feasible',len(d),d.code.nunique())
    print(d[d.code.eq('CHN')].round(2).to_string(index=False))
    print(d[['lo','hi','loose_lo','loose_hi','pop_hi']].describe().round(2))
    d.to_csv(root/'bounds.csv',index=False,float_format='%.9g')
    parts=[]
    for h in [3,5]:
        later=d.copy()
        later.year-=h
        z=d.merge(later,on=keys,suffixes=('_a','_b'))
        z['h']=h
        for name in ['grad_share','grad_worker_share','high_share','employment','high_intermediate_all','high_grad_all']:
            z[name+'_change']=z[name+'_b']-z[name+'_a']
        for pref in ['','pop_']:
            z[pref+'change_min']=z[pref+'lo_b']-z[pref+'hi_a']
            z[pref+'change_max']=z[pref+'hi_b']-z[pref+'lo_a']
        parts.append(z)
        a=z[z.grad_share_change>0]
        print(h,len(z),z.code.nunique(),len(a),a.code.nunique(),(a.change_max<0).sum(),(a.change_min>0).sum())
        print(a.groupby('code')[['change_min','change_max','pop_change_min','pop_change_max','grad_share_change','high_share_change','employment_change','high_intermediate_all_change']].mean().mean().round(2))
    pd.concat(parts).to_csv(root/'windows.csv',index=False,float_format='%.9g')
if __name__=='__main__':run()
