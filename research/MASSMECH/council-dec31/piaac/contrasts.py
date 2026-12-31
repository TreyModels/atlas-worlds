"""Compare employees with the same attainment across job requirements."""
from gates import papers,weights,root,avg,estimates
from skills import controls,groups,estimate,prof,combine,summarize,out
import numpy as np
import pandas as pd

out.clear()
rates=[]
for sample in ['base','graduates','school','postsecondary']:
    a=[]
    for u in papers.values():
        scope=u.base&u.own.notna()
        if sample=='graduates':
            scope &= u.own.ge(7)
        elif sample=='school':
            scope &= u.own.eq(4)
        elif sample=='postsecondary':
            scope &= u.own.ge(5)&u.own.lt(7)
        a.append(u[scope].copy())
    for req in ['all','upper','degree']:
        v=[z if req=='all' else z[z.job.ge(7) if req=='degree' else z.job.eq(4)] for z in a]
        if min(map(len,v))<20:
            continue
        for metric in ['lower','no_training','degree','qualified_but_lower','experienced','higher']:
            if metric=='degree' and req!='all':
                continue
            values=[100*avg(u,metric) for u in v]
            rates.append(estimates('attainment',sample,metric,*values,list(map(len,v)),req))
    z=[u[u.job.eq(4)|u.job.ge(7)].dropna(subset=['wage','own','D_Q03','D_Q10_C','D_Q12C','two']) for u in a]
    # Restrict to occupations with employees on both sides of the contrast in both waves.
    cells=[g.groupby('two').degree.agg(['sum','size']) for g in z]
    c=[g[(g['sum']>=5)&(g['size']-g['sum']>=5)].index for g in cells]
    common=c[0].intersection(c[1])
    if len(common)<3:
        continue
    z=[u[u.two.isin(common)] for u in z]
    for model in ['work','skills','activities']:
        outputs=[]
        for u in z:
            frame=controls(u)
            fields=['constant','age','sex','public','nonprofit','supervise','hours','experience','degree','lower','higher']
            if sample=='base':
                fields+=['own_degree']
            x=pd.concat([frame[fields],groups(u,'two')],axis=1).to_numpy()
            w=u[weights].to_numpy()
            y=100*u.wage.to_numpy()
            vals=[]
            for k in range(1,2 if model=='work' else 11):
                design=x
                if model!='work':
                    design=np.column_stack([design,prof(u,k)])
                if model=='activities':
                    r=u[['READWORK','WRITWORK','NUMWORK','ICTWORK','LEARNATWORK']]
                    design=np.column_stack([design,r.fillna(0),r.isna().astype(float)])
                nz=np.std(design,axis=0)>1e-10
                nz[0]=True
                if not nz[8]:
                    raise ValueError('no degree contrast')
                vals.append(estimate(design[:,nz],y,w)[:,nz[:8].sum()])
            outputs.append(np.stack(vals))
        summarize('wage',sample+'_'+model,outputs,list(map(len,z)),'degree_vs_high_school')
        for row in out[-3:]:
            row['occupations']=len(common)
pd.DataFrame(rates).to_csv(root/'attainment.csv',index=False)
result=pd.DataFrame(out)
result.to_csv(root/'wage-contrasts.csv',index=False)
print(result[['model','period','n14','n17','occupations','estimate','lo','hi']].round(3).to_string(index=False))
