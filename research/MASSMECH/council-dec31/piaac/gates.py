"""Survey-weighted US PIAAC estimates. Output aggregate tables only."""
from pathlib import Path
import pandas as pd
import numpy as np
from scipy.stats import norm,t
from extract import read
root=Path(__file__).resolve().parent
waves=['14','17']
papers={y:read(y) for y in waves}
weights=['SPFWT'+str(j) for j in range(46)]
for y,a in papers.items():
    assert a[['SPFWT'+str(k) for k in range(46,81)]].sub(a.SPFWT0,axis=0).abs().max().max()<1e-6
    a['age']=a.AGEG5LFSEXT
    a['job']=a.D_Q12A_ISCED11
    a['own']=a.B_Q01A_ISCED11.where(a.B_Q01A_ISCED11.between(1,9))
    a['need']=a.D_Q12B
    a['same']=a.need.eq(1)
    a['lower']=a.need.eq(2)
    a['higher']=a.need.eq(3)
    a['working']=a.D_Q04.eq(1)
    a['elig']=a.working&a.job.between(1,9)
    a['good']=a.elig&(a.need.between(1,3)|a.job.eq(1))
    a['base']=a.good&a.age.between(3,8)
    a['old']=a.good&a.age.between(3,10)
    a['all']=a.good&a.age.between(1,10)
    a['new']=a.base&a.D_Q05A2US_C.eq(4)
    a['earlier']=a.base&a.D_Q05A2US_C.between(1,3)
    a['private']=a.base&a.D_Q03.eq(1)
    a['public']=a.base&a.D_Q03.eq(2)
    a['nonprofit']=a.base&a.D_Q03.eq(3)
    a['never']=a.base&a.job.eq(1)
    a['bachelor']=a.base&a.job.ge(7)
    a['some']=a.base&a.job.between(5,6)
    a['school']=a.base&a.job.eq(4)
    a['below']=a.base&a.own.lt(a.job)
    a['at']=a.base&a.own.eq(a.job)
    a['above']=a.base&a.own.gt(a.job)
    a['no_training']=a.F_Q07B.eq(2)
    a['harder']=a.F_Q07A.eq(1)
    a['experienced']=a.D_Q12C.ge(5)
    a['age_group']=a.age.map(lambda k:str(int((k-3)//2)) if k in range(3,9) else 'other')
    a['isco']=a.ISCO2C.where(a.ISCO2C.str.match(r'^\d{1,2}$'))
    a['two']=a.isco
    a['one']=a.ISCO1C.where(a.ISCO1C.str.match(r'^\d$'))
    a['three']=a.ISCO08_CUS_C.where(a.ISCO08_CUS_C.str.match(r'^\d{1,3}$'))
    a['sector']=a.D_Q03.astype(str)
    a['industry']=a.isco+'-'+a.sector
    a['age_sex']=a.age_group+'-'+a.GENDER_R.astype(str)
    a['job_class']=np.select([a.job.ge(7),a.job.ge(5),a.job.ge(4)],['degree','post','school'],default='lower')
    a['at_least']=a.base&a.own.ge(a.job)
    a['wage']=np.log(a.EARNHRUS_C.where(a.EARNHRUS_C>0))
    a['own_degree']=a.own.ge(7).where(a.own.notna())
    a['qualification_gap']=a.job.gt(a.own).where(a.own.notna())
    for grade,cut in [('upper',4),('tertiary',6),('degree',7)]:
        a[grade]=a.job.ge(cut)
        a[grade+'_lower']=a[grade]&a.lower
        a[grade+'_higher']=a[grade]&a.higher
        a[grade+'_necessary']=a[grade]&a.same
        a[grade+'_min']=a[grade+'_necessary']|a[grade+'_higher']
        a[grade+'_max']=a[grade]|(a.job.lt(cut)&a.higher)
    a['qualified_but_lower']=a.job.ge(7)&a.own.lt(7)&a.lower
    a['less_and_capable']=a.qualification_gap.eq(True)&a.lower&a.no_training
    a['less_and_capable_harder']=a.less_and_capable&a.harder
    a['less_and_need']=a.qualification_gap.eq(True)&~a.no_training
    a['possible_gap']=a.lower&a.no_training
    a['higher_needed']=a.higher
    a['none']=a.job.eq(1)
    a['supervisor']=a.D_Q08A.eq(1)
    a['other_skills']=a.own.lt(7)&a.job.ge(7)
    a['long_hours']=a.D_Q10_C.ge(35)
def variance(x):
    return np.sum((x[1:]-x[0])**2)
def avg(frame,metric):
    t=frame.dropna(subset=[metric])
    w=t[weights].to_numpy()
    value=t[metric].to_numpy(dtype=float)
    return (w.T@value)/w.sum(axis=0)
def joint_weights(x,y):
    return x[0],y[0],x[1:],y[1:]
def estimates(model,sample,metric,first,second,counts,group='all',support=None):
    cent=second[0]-first[0]
    a,b=variance(first),variance(second)
    se=np.sqrt(a+b)
    df=(a+b)**2/((a*a+b*b)/45) if se else 90
    half=t.ppf(.975,df)*se
    prob=2*t.sf(abs(cent/se),df) if se else np.nan
    paired=np.sqrt(np.sum((second[1:]-second[0]-first[1:]+first[0])**2))
    return dict(model=model,sample=sample,metric=metric,group=group,n14=counts[0],n17=counts[1],
                first=first[0],second=second[0],change=cent,se=se,lo=cent-half,hi=cent+half,p=prob,
                se14=np.sqrt(a),se17=np.sqrt(b),paired_se=paired,df=df,support=support)
def matrix_estimates(parts,metric,guide):
    # Common occupational weights recomputed separately for each survey replicate.
    a,b=parts
    z=[v.dropna(subset=[guide,metric]) for v in [a,b]]
    cells=[u.groupby(guide).size() for u in z]
    k=cells[0].index.intersection(cells[1].index)
    k=k[(cells[0].loc[k]>=20)&(cells[1].loc[k]>=20)]
    if len(k)<2:
        return None
    totals,means,coverage,n=[],[],[],[]
    for q in z:
        g=q[q[guide].isin(k)]
        n.append(len(g))
        bygroup=g.groupby(guide)[weights].sum().loc[k].to_numpy().T
        m=g[weights].mul(g[metric].astype(float),axis=0).groupby(g[guide]).sum().loc[k].to_numpy().T/bygroup
        totals.append(bygroup/bygroup.sum(axis=1,keepdims=True))
        means.append(m)
        coverage.append(g.SPFWT0.sum()/q.SPFWT0.sum())
    a,b=totals
    x,y=means
    # The first and second replicate arrays yield separate perturbations.
    def combine(A,B,X,Y):
        w=(A+B)/2
        u=(w*X).sum(axis=1)
        v=(w*Y).sum(axis=1)
        fixed=v-u
        change=((B-A)*(Y+X)/2).sum(axis=1)
        actual=(B*Y-A*X).sum(axis=1)
        assert np.allclose(fixed+change,actual)
        return u,v,fixed,change,actual
    r0=combine(a,b[:1],x,y[:1])
    r1=combine(a[:1],b,x[:1],y)
    results=[]
    for label,i in [('within',2),('composition',3),('observed',4)]:
        base=r0[i][0]
        diff=np.r_[r0[i][1:]-base,r1[i][1:]-base]
        se=np.linalg.norm(diff)
        half=t.ppf(.975,45)*se
        p=2*t.sf(abs(base/se),45) if se else np.nan
        results.append(dict(model=guide,sample='common',metric=metric,group=label,n14=n[0],n17=n[1],
                            first=r0[0][0] if i==2 else np.nan,second=r1[1][0] if i==2 else np.nan,
                            change=base,se=se,lo=base-half,hi=base+half,p=p,df=45,support=len(k),
                            cover14=coverage[0],cover17=coverage[1]))
    return results
def main():
    rows=[]
    metrics=['degree','tertiary','upper','degree_lower','tertiary_lower','upper_lower','degree_max','degree_min',
             'degree_necessary','degree_higher','own_degree','qualification_gap','lower','higher','none','possible_gap',
             'less_and_capable','less_and_capable_harder','qualified_but_lower','no_training','harder','experienced',
             'supervisor','long_hours','READWORK','WRITWORK','NUMWORK','ICTWORK','LEARNATWORK']
    for sample in ['base','old','all','new','earlier','private','public','nonprofit','bachelor','some','school','below','at','above','at_least']:
        parts=[a[a[sample]] for a in papers.values()]
        for metric in metrics:
            if metric not in ['lower','higher','no_training','harder','experienced','qualification_gap','possible_gap','less_and_capable','less_and_capable_harder','degree','degree_lower','degree_min','degree_max','own_degree'] and sample!='base':
                continue
            if sample in ['bachelor','some','school'] and metric in ['degree','degree_lower','degree_min']:
                continue
            if sample in ['below','at','above','at_least'] and metric in ['qualification_gap','less_and_capable','less_and_capable_harder']:
                continue
            factor=1 if metric.endswith('WORK') else 100
            z=[u.dropna(subset=[metric]) for u in parts]
            if min(map(len,z))<20:
                continue
            v=[factor*avg(u,metric) for u in z]
            rows.append(estimates('raw',sample,metric,*v,[len(u) for u in z]))
    for guide in ['one','two','three','industry','age_sex']:
        parts=[a[a.base] for a in papers.values()]
        for metric in metrics:
            result=matrix_estimates(parts,metric,guide)
            if result:
                for row in result:
                    if not metric.endswith('WORK'):
                        for k in ['first','second','change','lo','hi','se']:
                            row[k]*=100
                    rows.append(row)
    df=pd.DataFrame(rows)
    df.to_csv(root/'rates.csv',index=False)
    print(df.query("model=='raw' and sample=='base' and metric in ['degree','degree_lower','own_degree','qualification_gap','lower','no_training','less_and_capable']").round(3).to_string(index=False))
    print(df.query("model=='two' and metric in ['degree','degree_lower','own_degree','qualification_gap','lower'] and group=='within'").round(3).to_string(index=False))
if __name__=='__main__':
    main()
