"""Exploratory accounting after scoring. Split the change in a gross ratio exactly."""
from models import *
x=panel()
g=x.groupby(['code','stage'])
keys=['code','year','stage']
for f in ['roll','age']:
    x[f+'1']=g[f].shift(-3)
q=pd.read_csv(R/'predictions.csv').query("outcome=='E'")[keys+['actual','motor']].merge(
    x[keys+['roll','roll1','age','age1']],on=keys,validate='1:1')
q['roll_part']=50*(q.roll1-q.roll)*(1/q.age1+1/q.age)
q['age_part']=50*(q.roll+q.roll1)*(1/q.age1-1/q.age)
q['count_change']=q.roll1-q.roll
q['age_change']=q.age1-q.age
np.testing.assert_allclose(q.roll_part+q.age_part,q.actual,atol=1e-8)
save(q,'ratios')
s=q.groupby(['code','stage']).agg(windows=('actual','size'),change=('actual','mean'),
      motor=('motor','mean'),roll_part=('roll_part','mean'),age_part=('age_part','mean'),
      count_change=('count_change','mean'),age_change=('age_change','mean')).reset_index()
save(s,'ratio_systems')
rows=[]
for kind,t in [('windows',q.rename(columns={'actual':'change'})),('systems',s),('all_five_years',s[s.windows==5])]:
    for stage,r in t.groupby('stage'):
        for side,vals in [('all',r),('up',r[r.change>0]),('down',r[r.change<0])]:
            if not len(vals):continue
            rows.append(dict(unit=kind,stage=stage,ratio=side,n=len(vals),increased_count=(vals.count_change>0).sum(),
                        decreased_count=(vals.count_change<0).sum(),change=vals.change.mean(),motor=vals.motor.mean(),
                        roll_part=vals.roll_part.mean(),age_part=vals.age_part.mean()))
save(pd.DataFrame(rows),'ratio_summary')
