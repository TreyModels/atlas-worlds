"""Separate students, people outside school and all youth on the same survey histories."""
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import t

root=Path(__file__).resolve().parent
d=pd.read_csv(root/'rates.csv.gz')
index=['code','source','age','year']
fields=['u_TOTAL','u_NO','u_YES','student_lf_share','student_share','student_unemployed_share',
        'rate_difference','rate_gap','without_work_NO','without_work_YES','without_work_TOTAL',
        'active_NO','active_YES','active_TOTAL','employed_NO','employed_YES','employed_TOTAL']
levels=pd.read_csv(root.parent/'youth-global'/'panel.csv.gz',usecols=['code','income_group','region','year','gdp_log','upper_gross','tertiary_gross'])
d=d.merge(levels,on=['code','year'],how='left',validate='m:1')


def averages():
    rows=[]
    for label,s in [('all',d),('recent',d[d.year.ge(2019)]),('middle_and_low',d[d.income_group.ne('High income countries')&d.income_group.notna()])]:
        for age,x in s.groupby('age'):
            a=x.groupby('code')[fields].mean()
            n=len(a)
            q=a.rate_difference
            rows.append(dict(sample=label,age=age,countries=n,n=len(x),mean=q.mean(),median=q.median(),
                            low=q.mean()-t.ppf(.975,n-1)*q.std()/np.sqrt(n),
                            high=q.mean()+t.ppf(.975,n-1)*q.std()/np.sqrt(n),
                            lower_rate_after_exclusion=(q>0).sum(),higher_rate=(q<0).sum(),
                            diff_gt_one=(q.abs()>1).sum(),diff_gt_three=(q.abs()>3).sum(),
                            student_lf_share=a.student_lf_share.mean(),student_share=a.student_share.mean(),
                            student_unemployed_share=a.student_unemployed_share.mean(),
                            all_u=a.u_TOTAL.mean(),nonstudent_u=a.u_NO.mean(),student_u=a.u_YES.mean()))
    out=pd.DataFrame(rows)
    out.to_csv(root/'levels.csv',index=False,float_format='%.8g')
    print(out.query("sample=='all' or age=='15-24'").round(2).to_string(index=False))


def pairs(x,h):
    a=x.set_index(index)
    b=x.copy()
    b.year-=h
    g=a.join(b.set_index(index),lsuffix='_base',rsuffix='_end',how='inner').reset_index()
    for col in fields+['gdp_log','upper_gross','tertiary_gross']:
        g['d_'+col]=g[col+'_end']-g[col+'_base']
    g['part_student']=(g.d_u_YES)*(g.student_lf_share_base+g.student_lf_share_end)/200
    g['part_nonstudent']=(g.d_u_NO)*(1-(g.student_lf_share_base+g.student_lf_share_end)/200)
    g['mix']=g.d_student_lf_share*(g.rate_gap_base+g.rate_gap_end)/200
    assert (g.d_u_TOTAL-g.part_student-g.part_nonstudent-g.mix).abs().max()<.06
    return g


def changes():
    rows=[]
    for a,b in [(2019,2023),(2019,2024),(2020,2023),(None,None)]:
        x=pairs(d,3 if a is None else b-a)
        if a is not None:x=x[x.year.eq(a)]
        for key,z in x.groupby('age'):
            agg=z.groupby('code').mean(numeric_only=True)
            row=dict(age=key,start=a,end=b,countries=len(agg),windows=len(z))
            for col in ['d_u_TOTAL','d_u_NO','d_u_YES','d_student_share','d_student_lf_share','mix','part_student','part_nonstudent','d_rate_difference']:
                row[col]=agg[col].mean()
            row['different_sign']=np.sum(np.sign(agg.d_u_TOTAL)!=np.sign(agg.d_u_NO))
            row['corr']=agg.d_u_TOTAL.corr(agg.d_u_NO)
            row['absolute_diff']=agg.d_rate_difference.abs().mean()
            rows.append(row)
    out=pd.DataFrame(rows)
    out.to_csv(root/'changes.csv',index=False,float_format='%.8g')
    print(out.query("age=='15-24'").round(3).to_string(index=False))


def fit(x,predictor,outcome,controls):
    cols=[outcome,predictor]+controls
    z=x.dropna(subset=cols).copy()
    z=z[z.groupby('code').code.transform('size').ge(2)]
    if len(z)<40:return None
    w=1/z.groupby('code').code.transform('size').to_numpy()
    y=z[cols].to_numpy(float)
    clusters=pd.factorize(z.code)[0]
    years=pd.factorize(z.year)[0]
    for _ in range(250):
        prev=y.copy()
        for k in [clusters,years]:
            totals=np.zeros((k.max()+1,len(cols)))
            np.add.at(totals,k,y*w[:,None])
            y-=((totals/np.bincount(k,weights=w)[:,None])[k])
        if np.abs(y-prev).max()<1e-9:break
    y*=np.sqrt(w[:,None])
    A=y[:,1:]
    b=y[:,0]
    inv=np.linalg.pinv(A)
    coef=inv@b
    scores=np.bincount(clusters,weights=inv[0]*(b-A@coef))
    n=len(z)
    k=len(scores)
    df=n-k-len(np.unique(years))+1-A.shape[1]
    if df<=0 or k<15:return None
    se=np.sqrt(np.sum(scores**2)*k/(k-1)*(n-1)/df)
    crit=t.ppf(.975,k-1)
    return dict(countries=k,n=n,estimate=coef[0],low=coef[0]-crit*se,high=coef[0]+crit*se,
                p=t.sf(abs(coef[0]/se),k-1)*2)


def timing():
    rows=[]
    h=3
    for gap in [0,1]:
        early=pairs(d,h)
        later=pairs(d,h)
        later.year-=h+gap
        joined=early.merge(later[index+['d_student_share','d_upper_gross','d_tertiary_gross']],
                           on=index,suffixes=('','_next'),validate='1:1')
        for age,z in joined.groupby('age'):
            if age=='15-29':continue
            for outcome in ['student_share','upper_gross','tertiary_gross']:
                for signal in ['u_NO','u_YES','u_TOTAL','without_work_NO','employed_NO']:
                    frame=z.copy()
                    frame['exposure']=frame['d_'+signal]/5
                    response='d_'+outcome+'_next'
                    controls=[outcome+'_base',signal+'_base','gdp_log_base','d_gdp_log']
                    r=fit(frame,'exposure',response,controls)
                    if r:rows.append(dict(age=age,gap=gap,signal=signal,outcome=outcome,**r))
    a=pd.DataFrame(rows)
    a['holm']=np.nan
    ids=a.query("outcome=='student_share' and signal in ['u_NO','u_YES','u_TOTAL']").index
    ranks=a.loc[ids].sort_values('p')
    a.loc[ranks.index,'holm']=np.minimum(1,np.maximum.accumulate(ranks.p.to_numpy()*(len(ranks)-np.arange(len(ranks)))))
    a.to_csv(root/'timing.csv',index=False,float_format='%.8g')
    print(a.query("outcome=='student_share' and signal in ['u_NO','u_YES','u_TOTAL']").round(3).to_string(index=False))


if __name__=='__main__':
    averages()
    changes()
    timing()
