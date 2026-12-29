"""Check World Bank ICR00005356 aggregates and reproduce the paired comparison."""
import pandas as pd
import numpy as np
from scipy.stats import t
import matplotlib.pyplot as plt
plt.rcParams['pdf.fonttype']=42
c=pd.read_csv('campaign.csv').set_index('measure').number
assert c.certificates_delivered==c.recipients
assert c.under5_narrative+c.over5_narrative==c.certificates_issued_narrative
print('Reported issued less delivered:', c.certificates_issued-c.certificates_delivered)
print('Delivered as fraction of issued:', c.certificates_delivered/c.certificates_issued)
print('Recipients relative to target:', c.recipients/c.target_recipients)
print('Under five in indicators and narrative:', c.recipients_under5/c.recipients,c.under5_narrative/c.certificates_issued_narrative)
print('Different reported amounts for under five:', c.recipients_under5-c.under5_narrative)
print('Issue and delivery per 100 reached:',100*c.certificates_issued/c.children_reached,100*c.certificates_delivered/c.children_reached)
summary=pd.read_csv('historical_reach_summary.csv').query("design=='common'").set_index('outcome')
pairs=pd.read_csv('historical_reach_pairs.csv').query("design=='common'")
for stage,g in pairs.groupby('stage'):
    assert len(g)==17 and len(set(g.higher)|set(g.lower))==34
    v=g.gain_difference
    h=t.ppf(.975,len(v)-1)*v.sem()
    row=[v.mean(),v.mean()-h,v.mean()+h,g.reach_gap.mean()]
    print(stage,row)
    assert np.allclose(row,summary.loc[stage,['mean','lo','hi','mean_reach_gap']].astype(float))
fig,ax=plt.subplots(figsize=(7.1,2.2),layout='constrained')
numbers=c.loc[['children_reached','certificates_issued','certificates_delivered']].to_numpy()
ax.barh([2,1,0],numbers/1e6,height=.52,color=['#7891A0','#162E42','#12665E'])
for y,n in zip([2,1,0],numbers):ax.text(n/1e6+.045,y,f'{n:,}',va='center',fontsize=10,color='#162E42',weight='bold')
ax.set_yticks([2,1,0],['Children reached','Certificates issued','Certificates delivered'],fontsize=10)
ax.set_xlim(0,3.05)
ax.set_xticks(np.arange(0,2.6,.5))
ax.set_xlabel('Campaign totals in millions',fontsize=10)
ax.spines[['top','right','left']].set_visible(False)
ax.spines['bottom'].set_color('#91A7B2')
ax.tick_params(axis='y',length=0)
ax.tick_params(axis='x',labelsize=9)
fig.savefig('figures/congo.pdf',metadata={'CreationDate':None})
