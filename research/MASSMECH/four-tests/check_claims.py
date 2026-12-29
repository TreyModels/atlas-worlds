"""Check the scientific comparisons from archived or freshly replayed outputs.
Run in the source folder or provide the fresh build directory as argument."""
from pathlib import Path
import sys, json
import numpy as np
import pandas as pd
path=Path(sys.argv[1] if len(sys.argv)>1 else '.')
read=lambda name:pd.read_csv(path/name)
def close(actual,expected,tol=5.1e-3):
    assert abs(actual-expected)<=tol,(actual,expected)
def require(test,text):
    if not test: raise ValueError(text)
checks={}
a=read('01/results/predictions.csv').query("variant=='secondary'").copy()
require(len(a)==a.iso.nunique()==29,'one upper-secondary test per MICS country')
a['gap_delta']=100*((a.r1-a.p1)-(a.r0-a.p0))
np.testing.assert_allclose(a.gap_delta,a.actual,atol=.000001)
finite=a.query("0<p0<1 and 0<r0<1 and 0<p1<1 and 0<r1<1").copy()
odds=lambda p:p/(1-p)
rev=(finite.gap_delta>0)&(odds(finite.r1)/odds(finite.p1)<odds(finite.r0)/odds(finite.p0))
bands=finite.p0<.05
require([int(bands.sum()),int(rev[bands].sum()),int((~bands).sum()),int(rev[~bands].sum())]==[11,7,17,1],'MICS contrasts')
mae={k:float(np.abs(a[k]-a.gap_delta).mean()) for k in ['fixed','persist','drift']}
for k,expected in zip(mae,[10.33,11.12,13.60]): close(mae[k],expected)
require(not read('01/results/paired.csv').joint_gain.any(),'MICS gain rule')
checks['01']={'upper_secondary_mae':mae,'countries':len(a),'reversals':int(rev.sum()),'finite':len(finite)}
pr=read('01/results/progression.csv')
require(len(pr)==pr.iso.nunique()==30,'matched ages')
np.testing.assert_allclose(pr.primary+pr.conditional,pr.total,atol=1e-7)
for col,expected in [('primary',-1.99),('conditional',-3.22),('total',-5.21)]:close(pr[col].mean(),expected)
checks['01']['progression_30']=pr[['primary','conditional','total']].mean().to_dict()
b=read('03/scores/national.csv')
require(len(b)==855 and b.code.nunique()==110,'UIS sample')
def errors(x,k):
    ss=np.log(x.actual/x[k])**2
    return pd.DataFrame({'sq':ss,'ae':abs(x.actual-x[k])}).groupby(x.code).mean()
a0,a1=errors(b,'base'),errors(b,'intake')
rel=100*(a1.sq.mean()/a0.sq.mean()-1)
pupils=a1.ae.mean()-a0.ae.mean()
close(rel,-12.96);close(pupils,2404,.51)
require((a1.sq<a0.sq).sum()==74,'national wins')
t=read('03/scores/texas.csv')
require(len(t)==7 and (abs(t.actual-t.intake)>abs(t.actual-t.base)).sum()==6,'Texas')
checks['03']={'systems':len(a0),'forecast_dates':len(b),'squared_log_percent_change':rel,'mean_absolute_pupil_error_change':pupils}
d=read('06/new_blocks.csv')
require(len(d)==80*2*14*6,'simulation counts')
comp=d.query("shock=='shared' and assignment=='binary' and dose==2").pivot(index='block',columns='method',values='reject')
cost=(comp['Asia']-comp['learned'])*100/250
close(cost.mean(),7.835); close(cost.sem(),.344)
null=d.query("shock=='shared' and assignment=='zero' and method=='learned'")
require((null.reject.sum(),null.ind_cut_reject.sum())==(998,4700),'zero simulation')
f=read('06/validation_blocks.csv').query("method=='learned'").pivot(index='block',columns='target',values='gain')
close(f.A.mean(),2.51);close(f.B.mean(),-.25);close((f.A-f.B).mean(),2.75)
np.testing.assert_allclose(f.A-f.B,f['A minus B'],atol=1e-9)
checks['06']={'loss_detection_pp':cost.mean(),'MCSE':cost.sem(),'frozen_rule_same_history':f.A.mean(),'independent_history':f.B.mean(),'truth':f.truth.mean()}
sub=read('08/inputs/followup.csv')
cycle=read('08/inputs/cycle_audit.csv').set_index('group')
require(sub.jobs.sum()==40 and sub.ads.sum()==223 and cycle.loc['initial','firms']==24,'Subic denominator')
require(cycle.loc['initial','mentions']==0,'Subic education cycles')
mask=read('08/inputs/masked.csv')
agree=sum(r[r.code] for _,r in mask.iterrows())
total=mask.drop(columns=['period','code']).to_numpy().sum()
require((agree,total)==(32,36),'blind agreement')
checks['08']={'recurring_jobs':int(sub.jobs.sum()),'post_ads':int(sub.ads.sum()),'masked_agreement':int(agree),'masked_count':int(total)}
positions=read("08/inputs/public_positions.csv")
route=positions["class"]=="college_to_grade12"
require(len(positions)==positions.item.nunique()==9 and route.sum()==6,"PRC positions")
require((route & positions.office_before.eq(positions.office_after)).sum()==2,"PRC stable office")
require(positions.loc[route,"education_before"].eq("Two years of college").all() and positions.loc[route,"education_after"].str.contains("Grade 12").all(),"PRC change")
checks["08"].update(public_positions=len(positions),college_to_grade12=int(route.sum()),same_office=2)
print(json.dumps(checks,indent=2))
