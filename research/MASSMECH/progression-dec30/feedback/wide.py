from pathlib import Path
import pandas as pd,numpy as np
p=pd.read_csv('population_windows.csv').query("calendar=='disjoint' and measure=='survey'")
w=pd.read_csv('~/overnight-research-local/upper-secondary-mechanisms-dec26/wide_apr2026.csv',encoding='latin1',usecols=['iso_code','year','survey','category','trans_lowsec_m','comp_lowsec_v2_m','trans_lowsec_no','comp_lowsec_v2_no'])
w=w.query("category=='Total' and trans_lowsec_m>0 and comp_lowsec_v2_m>0").rename(columns={'iso_code':'iso'})
a=p.merge(w,left_on=['iso','second_start'],right_on=['iso','year']).merge(w,left_on=['iso','last','survey'],right_on=['iso','year','survey'],suffixes=['_a','_b'])
print(len(a),a.iso.nunique(),a.iso.unique())
print(a[['iso','second_start','last','survey']].head())
print(a.duplicated(['iso','first','middle','second_start','last']).sum())
for field in ['trans_lowsec_m','comp_lowsec_v2_m']:
    a[field]=100*np.log(a[field+'_b']/a[field+'_a'])/a.v
a['remainder']=a.net-a.trans_lowsec_m-a.comp_lowsec_v2_m
a.to_csv('wide_check.csv',index=False)
for s in [a,a[a.pupils_late>0],a[(a.gain==1)&(a.pupils_late>0)]]:
    m=s.groupby('iso')[['pupils_late','agecount_late','pipeline','comp_lowsec_v2_m','trans_lowsec_m','remainder']].mean().mean()
    print(s.iso.nunique(),len(s),m.round(2).tolist())
panel=pd.read_csv(Path(__file__).resolve().parents[2]/'trajectories/data/panel.csv.gz',usecols=['code','year','stage','roll','age']).query("stage=='upper' and age>0 and roll>0").rename(columns={'code':'iso'})
z=w[w.iso.isin(p.iso)].merge(panel,on=['iso','year']).sort_values('year')
z=z[~z.duplicated(['iso','survey','year'],keep=False)]
k=z.groupby(['iso','survey']).first().join(z.groupby(['iso','survey']).last(),lsuffix='_a',rsuffix='_b').reset_index()
k['years']=k.year_b-k.year_a
k=k[k.years>=2].copy()
for field in ['trans_lowsec_m','comp_lowsec_v2_m','age','roll']:
    k[field]=100*np.log(k[field+'_b']/k[field+'_a'])/k.years
k['remainder']=k['roll']-k.age-k.comp_lowsec_v2_m-k.trans_lowsec_m
k.to_csv('wide_extended.csv',index=False)
print(k[['iso','survey','years','roll','age','comp_lowsec_v2_m','trans_lowsec_m','remainder']].round(2).to_string(index=False))
print(k[k['roll']>0].groupby('iso')[['roll','age','comp_lowsec_v2_m','trans_lowsec_m','remainder']].mean().mean())
