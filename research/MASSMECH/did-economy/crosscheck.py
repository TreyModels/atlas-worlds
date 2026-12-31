from econ import *
from pair import compare
from pathlib import Path
case=pd.read_csv('persistence_cases.csv.gz')
def verify():
    d=p.set_index(['code','year'])
    tables=[]
    for horizon in [3,5]:
        a=case[(case.stage=='upper_completion')&(case.horizon==horizon)&case.school_expansion].copy()
        for k in ['upper_completion','upper_survey','upper_gross','upper_pupils','upper_teachers','upper_age','upper_private','lower_completion','upper_entry_pool']:
            for j in [0,1,2]:
                a[k+str(j)]=d[k].reindex(pd.MultiIndex.from_arrays([a.code,a.year+j*horizon])).values
        for cond in ['all_weak','no_new_jobs','real_income_loss','income_growth','no_income_no_wages']:
            for sample in ['all','LMIC']:
                f=a[a[cond]].copy()
                if sample=='LMIC':f=f[f.lmic]
                for k in ['upper_completion','upper_survey','upper_gross','upper_pupils','upper_teachers','upper_age','upper_private','lower_completion','upper_entry_pool']:
                    q=f.dropna(subset=[k+'1',k+'2']).copy()
                    q['gain']=q[k+'2']-q[k+'1']
                    q['continued']=q.gain>0
                    if q.empty:continue
                    r=q.groupby('code')[['gain','continued']].mean().mean()
                    tables.append(dict(horizon=horizon,condition=cond,sample=sample,outcome=k,countries=q.code.nunique(),periods=len(q),continued=q.continued.sum(),country_gain=r.gain,country_continue=100*r.continued))
        if horizon==3:a[a.all_weak].to_csv('weak_cases.csv',index=False)
    z=pd.DataFrame(tables)
    z.to_csv('crosscheck.csv',index=False)
    print(z.query("horizon==3 and condition=='all_weak'")[['outcome','sample','countries','periods','continued','country_gain']].round(2).to_string(index=False))
def tests():
    out=[]
    for h in [3,5]:
        a,at=windows(h)
        for st in stages:
            for y in [st+'_gross']+([st+'_completion'] if st!='tertiary' else []):
                base=a.copy()
                x=at(y,1)-at(y,0)
                e=at('gdp_pc',1)-at('gdp_pc',0)
                g=at('wage_growth',1)-at('wage_growth',0)
                f=at('nonfarm_growth',1)-at('nonfarm_growth',0)
                j=at('employment_growth',1)-at('employment_growth',0)
                for title,cond in [('gdp',e),('wage jobs',g),('nonfarm jobs',f),('employment',j),('all four',np.maximum.reduce([e,g,f,j]))]:
                    z=base.copy()
                    z['arm']=np.where(np.isfinite(cond)&np.isfinite(x),np.where((x>=2)&(cond<=0),1,np.where((x>=2)&(cond>0),0,np.nan)),np.nan)
                    z['income']=at('gdp_pc',0)
                    z['school0']=at(y,0)
                    z['school_trend']=at(y,0)-at(y,-1)
                    z['economic_trend']=at('gdp_pc',0)-at('gdp_pc',-1)
                    for k in [y,st+'_pupils',st+'_teachers',st+'_gross']:
                        if k==y and k==st+'_gross' and title=='all four':pass
                        z['initial']=at(k,0)
                        z['prior']=at(k,0)-at(k,-1)
                        z['trend']=z.prior
                        z['during']=at(k,1)-at(k,0)
                        z['after']=at(k,2)-at(k,1)
                        z['early']=at(k,-1)-at(k,-2)
                        q=z[support(at,y)].dropna(subset=['prior','during','after','arm'])
                        for mode in ['year','matched']:
                            for lead in [False,True]:
                                w=q.dropna(subset=['early']) if lead else q.drop(columns='early')
                                meta=dict(horizon=h,school=y,outcome=k,unit=unit(k),condition=title,lead_sample=lead)
                                row=compare(w,meta,mode,1,0,'weak vs growing among expanding')
                                if row:out.append(row)
    d=pd.DataFrame(out).drop_duplicates(['horizon','school','outcome','condition','method','lead_sample'])
    corrected(d).to_csv('weak_did.csv',index=False)
    print('weak comparisons',len(d),d.change_p.count(),sum(d.change_holm<.05))
    print(d.query("school=='upper_completion' and horizon==3 and outcome=='upper_completion' and lead_sample==False and method=='year'")[['condition','treated','controls','prior','during','after','change','change_lo','change_hi']].round(2).to_string(index=False))
if __name__=='__main__':
    verify()
    tests()
