from matrix import *
a=pd.read_csv(cache/'EMP_TEMP_SEX_ECO_NB_A.csv.gz',low_memory=False)
a=a[(a.sex=='SEX_T')&a.classif1.isin(['ECO_SECTOR_AGR','ECO_SECTOR_TOTAL'])&~a.obs_status.isin(['B','U'])].drop_duplicates(['ref_area','source','time','classif1'],keep=False)
a=a.pivot(index=['ref_area','source','time'],columns='classif1',values='obs_value').dropna().reset_index()
a=a[(a.ECO_SECTOR_TOTAL>0)&(a.ECO_SECTOR_AGR>=0)&(a.ECO_SECTOR_AGR<=a.ECO_SECTOR_TOTAL)]
codes,stages=school_data()
a=a[a.ref_area.isin(codes)]
n=a.groupby(['ref_area','source']).size().rename('n').reset_index().sort_values(['n','source'],ascending=[False,True])
a=a.merge(n.drop_duplicates('ref_area')[['ref_area','source']])
a['share']=100*a.ECO_SECTOR_AGR/a.ECO_SECTOR_TOTAL
a['workers']=a.ECO_SECTOR_AGR*1000
a.to_csv(here/'farming_country_years.csv.gz',index=False)
lag=a.copy();lag.time+=5
pair=a.merge(lag,on=['ref_area','source','time'],suffixes=('','_prior')).sort_values('time').drop_duplicates('ref_area',keep='last')
pair.to_csv(here/'farming_latest_pairs.csv',index=False)
res=[]
for name,bounds in [('ECO_SECTOR_AGR',(0,np.inf)),('share',(0,100))]:
    table=a.pivot(index='ref_area',columns='time',values=name).reindex(index=codes,columns=years).to_numpy()
    if name!='share':table=np.log1p(table)
    for ix,(mode,arr) in enumerate([('observed',table[:,:,None]),('imputed',bridge(table,np.random.default_rng(852),bounds))]):
        e,l=changes(arr)
        for stage,s in stages.items():
            se,sl=changes(s[ix]);valid=np.isfinite(e[:,:,0]+l[:,:,0]+se[:,:,0]+sl[:,:,0])
            valid[:,valid.sum(0)<2]=False
            c,t=np.where(valid)
            for direct,x,y in [('school_first',se,l),('labour_first',e,sl)]:
                fit=estimate(x[c,t],y[c,t],c,t) if len(set(c))>=10 and len(c)>=20 and len(set(t))>=2 else {}
                res.append(dict(measure=name,stage=stage,mode=mode,direction=direct,systems=len(set(c)),windows=len(c),**fit))
df=pd.DataFrame(res)
for mode,g in df.groupby('mode'):
    q=g.p.fillna(1).sort_values();df.loc[q.index,'holm16']=(q*np.arange(16,0,-1)).cummax().clip(upper=1)
df.to_csv(here/'farming_scores.csv',index=False)
