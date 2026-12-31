from estimate import df,fit,root
import pandas as pd
import numpy as np
w=pd.read_csv(root.parent/'completion/wide.csv').query("program in ['DHS','MICS']")
p=pd.read_csv(root.parent/'youth-global/completion_exposure.csv')
p=p.rename(columns=lambda x:x.replace('_0','0').replace('_1','1'))
f=pd.read_csv(root.parent/'completion/pairs.csv.gz',low_memory=False)
f=f.query("source=='reported' and edition=='nov' and program0==program1 and program0 in ['DHS','MICS']")
keys=['code','stage','year','year1']
full=p.copy()
p=p.merge(f.drop(columns=['program']).rename(columns={'year0':'year','program0':'program'})[keys+['program','reported0','reported1']],on=keys)
q=df.dropna(subset=['youth_u0','youth_u1','gdp_log0','gdp_log1'])
checks=[]
def check(z,scope,model='full'):
    a=fit(z,scope=scope,model=model,skip=True,min_countries=7)
    if a:checks.append(a)
for stage,d in q.groupby('stage'):
    ordered=full[full.stage.eq(stage)].copy()
    ordered=ordered.assign(Total0=ordered.base,Total1=ordered.base+ordered.reported,program=ordered.same_program)
    check(ordered,'all UIS')
    check(ordered[ordered.same],'all UIS same programme')
    check(ordered[~ordered.same],'UIS switching or other')
    for name,programs in [('LFS',['EU-LFS','LFS']),('EU-LFS',['EU-LFS']),('ECLAC',['ECLAC'])]:
        check(ordered[ordered.same & ordered.program.isin(programs)],'UIS same '+name)
    u=p[p.stage.eq(stage)].dropna(subset=['youth_u0','youth_u1','gdp_log0','gdp_log1'])
    for model in ['full','compact']:
        check(d, 'WIDE',model)
        check(u.assign(Total0=u.reported0,Total1=u.reported1), 'parent UIS DHS MICS',model)
        a=d.merge(u[keys+['program','reported0','reported1','youth_u0','youth_u1']],on=keys+['program'],suffixes=('','_uis'))
        assert np.allclose(a.youth_u0,a.youth_u0_uis) and np.allclose(a.youth_u1,a.youth_u1_uis)
        check(a,'common WIDE',model)
        check(a.assign(Total0=a.reported0,Total1=a.reported1),'common UIS',model)
        check(d[~d.code.isin(['STP','TUR','MDG'])],'exclude three leverage cases',model)
        check(d[d.income.ne('High income countries')],'LMIC',model)
        check(d[d.year.ge(2004)],'2004 onwards',model)
        check(d[d.groupby('code').code.transform('size').ge(2)],'repeated countries',model)
        check(d[d.gap.ge(5)],'five or six years',model)
        check(d[abs(d.youth_u1-d.youth_u0).lt(5)],'under five points',model)
        check(d[abs(d.youth_u1-d.youth_u0).ge(2)],'at least two points',model)
    lic=d[d.income.eq('Low income countries')]
    for model in ['compact','raw']:
        check(lic,'low income',model)
        check(lic[lic.code.ne('MDG')],'low income excluding Madagascar',model)
        check(lic[lic.code.ne('MDG')&lic.code.ne('COD')],'low income excluding Madagascar and DRC',model)
        check(lic[lic.program.eq('DHS')],'low income DHS',model)
    a=d[d.program.eq('MICS')]
    for model in ['compact','raw']:
        check(a[a.code.ne('STP')],'MICS excluding Sao Tome and Principe',model)
        check(a[a.code.ne('TUN')],'MICS excluding Tunisia',model)
    d=d.copy()
    d['gain']=d.Total1-d.Total0
    d['delta']=d.youth_u1-d.youth_u0
    d['region']=d.region.fillna('none')
    d[['code','program','year','year1','duration','income','gain','delta','Total0','Total1','youth_u0','youth_u1','agree','shared']].to_csv(root/(stage+'_sample.csv'),index=False,float_format='%.8g')
out=pd.DataFrame(checks)
out.to_csv(root/'checks.csv',index=False,float_format='%.8g')
print(out.query("stage=='upper'")[['scope','model','systems','windows','estimate','low','high']].round(2).to_string(index=False))
