"""Select regional comparisons using only 1995 characteristics and the frozen group labels."""
from pathlib import Path
import numpy as np
import pandas as pd

out=Path(__file__).resolve().parent
s=pd.read_csv(out.parent/'entry-validation/systems.csv')
share=pd.read_csv(out.parent/'entry-validation/participation.csv')
b=pd.read_csv(out/'baseline_cells.csv')
assert not b.duplicated(['country_code','sex','education']).any()
g=b.groupby('country_code')
assert g.epop.count().eq(12).all()
v=b.pivot_table(index='country_code',columns='education',values='epop',aggfunc='sum')
N=v.sum(axis=1)
df=pd.DataFrame({'primary':100*(N-v['Incomplete Primary']-v['No Education'])/N,
                 'lower':100*(v['Lower Secondary']+v['Upper Secondary']+v['Post Secondary'])/N,
                 'upper':100*(v['Upper Secondary']+v['Post Secondary'])/N,'cohort':N})
d=s[['code','country_code','name','region']].merge(share[['code','share_call','share_call_stress']],on='code').merge(df,on='country_code').merge(pd.read_csv(out/'income_1995.csv'),on='code',how='left').set_index('code').sort_index()
d['log_size']=np.log(d.cohort); d['log_income']=np.log(d.gdp_1995)
cases=d[d.share_call_stress=='rise']
controls=d[d.share_call=='open']
assert len(cases)==9 and len(controls)==134
rows=[]
for code,case in cases.iterrows():
    pool=controls[controls.region==case.region]
    for design in ['main','schooling_only']:
        fields=['primary','lower','upper']
        if design=='main':
            fields+=['log_size']
            if pd.notna(case.log_income):
                fields+=['log_income']
        distances=((pool[fields]-case[fields])/d[fields].std())**2
        rank=distances.mean(axis=1,skipna=False).pow(.5).dropna().sort_values(kind='stable')
        for i,(other,dist) in enumerate(rank.items(),1):
            row=dict(case=code,control=other,design=design,rank=i,distance=dist,fields=' '.join(fields))
            for f in ['primary','lower','upper','cohort','gdp_1995']:
                row['case_'+f]=case[f];row['control_'+f]=d.at[other,f]
            rows.append(row)
pd.DataFrame(rows).to_csv(out/'matches.csv',index=False,float_format='%.8g')
