import pandas as pd,numpy as np
from pathlib import Path
tables=['estimates','cross','extensions','primary','focused','persistence','pauses']
a=pd.concat([pd.read_csv(n+'.csv').assign(file=n) for n in tables],ignore_index=True)
print('Specifications',len(a),'with intervals',a.effect_lo.notna().sum())
for k in ['effect','placebo']:
    assert a[k].notna().all()
assert np.allclose(a.effect,a.treated_change-a.control_change)
assert (a.treated<=a.available).all()
assert (a.events>=a.treated).all()
a['unit']=np.where(a.outcome.str.startswith('log_')|a.outcome.isin(['staff','population','pupils','pupils_per_teacher','pupil_density','staff_density','percapita','real','expected','roll','age']),'log points','percentage points')
a.loc[a.outcome=='fertility','unit']='births per woman'
a.loc[a.outcome=='teacher_density','unit']='teachers per 100 school-age children'
a.loc[a.study=='consumption_fall','unit']='log points'
a.loc[a.outcome.str.endswith('_grows'),'unit']='percentage points'
a.loc[a.outcome.str.endswith('_continues'),'unit']='percentage points'
a.loc[a.outcome=='private_share','unit']='percentage points'
a.loc[a.outcome=='pupil_teacher','unit']='pupils per teacher'
a.loc[a.outcome.isin(['both','both2','restart']),'unit']='percentage points'
a.loc[a.outcome=='log_pupil_teacher','unit']='log points'
a.loc[a.file.isin(['persistence','pauses']),[c for c in a.columns if c.startswith('adjusted')]]=np.nan
a.to_csv('all_results.csv',index=False)
print(a.groupby('file').size())
print(a.query("file=='pauses' and detail=='all' and outcome=='roll_grows'")[['stage','treated_change','control_change','effect','effect_lo','effect_hi']].round(2).to_string(index=False))
print(a.query("study=='any_comp' and stage=='primary' and outcome=='enrolment' and detail=='main'")[['variant','effect','placebo']].round(2))
