"""Read stored test decisions and reconstruct pilot performance independently."""
import numpy as np
import pandas as pd
from pair_core import AUDIT, summary, paired_check

pilot=AUDIT.parent/'pilot'
df=pd.read_csv(pilot/'predictions.csv.gz')
assert len(df)==3136*3*3*2*2
assert not df.duplicated(['stage','method','stress','period','world']).any()
known=df.groupby(['world','period']).true
assert known.nunique().max()==1
assigned=known.first().unstack('period')
assert len(assigned)==3136 and assigned.groupby(['initial','later']).size().eq(64).all()
assert assigned.initial.nunique()==assigned.later.nunique()==7
df=df.join(assigned,on='world').rename(columns={'method':'report','family_minus_state':'margin'})
df['signal']=df.stress.map({0:'distinct',1:'blend'})
df['report']=df.report.replace({'historical':'observed'})
df[['initial','later']]=df[['initial','later']].replace({'family':'households'})
assert df.loc[df.predicted.eq('family'),'margin'].min()>=0
assert df.loc[df.predicted.eq('state'),'margin'].max()<=0
paired_check(df)
overall=[]
for (stage,phase,signal,report),part in df.groupby(['stage','period','signal','report']):
    ordered=part.sort_values(['initial','later','world'])
    recall=(part.predicted==part.true).groupby(part.true).mean()
    assert len(recall)==7 and part.groupby('true').size().eq(448).all()
    n, hit, se=summary((ordered.predicted==ordered.true).to_numpy().reshape(49,64).astype(float))
    np.testing.assert_allclose(hit,recall.mean())
    overall.append(dict(stage=stage,period=phase,signal=signal,report=report,n=n,accuracy=hit,
                      mcse=se,minimum_recall=recall.min(),weakest=recall.idxmin(),
                      shuffled=(part.shuffled==part.predicted).mean(),passed=(hit>=.7 and recall.min()>=.5)))
out=pd.DataFrame(overall)
out.to_csv(AUDIT/'independent_scores.csv',index=False,float_format='%.10g')
print(out.query('report=="observed"').round(4).to_string(index=False))
print('Any test ties in the family vs state comparison:',bool(df.margin.eq(0).any()))
