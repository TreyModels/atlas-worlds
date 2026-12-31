from screen import adjust
from pathlib import Path
import pandas as pd,numpy as np
import shutil
folder=Path('screen')
frames=[]
for key in ['corrected','new_tests','focus','gdp','survey_check']:
    frame=pd.read_csv(folder/(key+'.csv'))
    frame['family']=key
    frames.append(frame)
j=pd.concat(frames,ignore_index=True)
for k in ['holm_all','by_all','bh_all']:
    j[k.replace('_all','_family')]=j[k]
adjust(j)
j.to_csv(folder/'all_tests.csv',index=False)
t=pd.read_csv(folder/'trends.csv')
cols=['ID','contrast','method','kind','sample']
t=t.merge(j[(j.family=='corrected')&(j.holm_family<.05)][cols+['holm_all','by_all','bh_all']],on=cols,validate='one_to_one')
t=t.rename(columns={'holm':'holm_4380','holm_all':'holm_5856','by_all':'by_5856','bh_all':'bh_5856'})
t['prior_check']=np.select([t.lead_p.isna(),t.lead_p<.05,t.same_p.isna(),t.same_p>=.05],['Unavailable','Earlier difference','No comparable interval','Same-history interval includes zero'],'No detected earlier difference')
t['scope']=np.select([t.kind.eq('during'),t.kind.eq('during to after'),t.ID.isin(['M033','M034','M035','M041']),t.contrast.str.contains('entry_pool')],['Concurrent','Selected on an earlier change','Cohort','Constructed entry pool'],'Subsequent')
t.to_csv(folder/'screened.csv',index=False)
print('Joint',len(j),sum(j.holm_all<.05),sum(j.by_all<.05),sum(j.bh_all<.05))
print(t.groupby('prior_check').size())
assert len(t)==127
assert len(j)==5856
assert np.isclose(t.query("ID=='M011' and kind=='growth'").holm_4380.iloc[0],.04719,atol=.00001)
assert np.allclose(t.same_change.dropna(),(t.same_end-t.same_start).dropna())
assert np.allclose(t.lead_change.dropna(),(t.lead_end-t.lead_start).dropna())
f=pd.read_csv(folder/'gdp.csv')
for _,q in f.groupby('mode'):
    assert np.isclose(q.did.iloc[0]+q.did.iloc[1],q.did.iloc[2])
r=pd.read_csv('review/estimates.csv')
assert len(r)==4380
assert r.loc[r.ID=='M103','p'].count()==2
print('Rows in common trend check',sum(t.prior_check=='No detected earlier difference'))
print('Subsequent only',len(t.query("prior_check=='No detected earlier difference' and scope=='Subsequent'")))
print('Test counts',j.groupby('family').p.count().to_dict())
for x in ['screen.py','trend.py','follow.py','decompose.py','focused_follow.py','synthesis.py','run268.py','matrix.py','extras.py']:
    shutil.copyfile(x,folder/x)
