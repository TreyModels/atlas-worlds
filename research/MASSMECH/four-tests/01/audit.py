"""After the frozen analysis. Archive diagnostics and influence, no changes to scoring."""
import pandas as pd
import numpy as np
from pathlib import Path
from scipy.special import expit,logit
from statistics import median

root=Path(__file__).resolve().parent
out=root/'results'
scores=pd.read_csv(out/'predictions.csv')
raw=pd.read_csv(root/'inputs/mics.csv')
dhs=pd.read_csv(root/'inputs/changes.csv')
dhs_preds=pd.read_csv(root/'inputs/predictions.csv')
progress=pd.read_csv(out/'progression.csv')
stages=['primary','lower','secondary','higher']
# Each cell's level is evaluated against its own age band only.
audit=[]
for row in scores[scores.variant.isin(stages)].itertuples():
    prefix=['comp_prim_1524','comp_lowsec_1524','comp_upsec_2029','comp_higher_2yrs_2529'][stages.index(row.variant)]
    x=raw[raw.iso_code.eq(row.iso)]
    vals=[]
    for y in [row.start,row.end]:
        w=x[x.year.eq(y)].dropna(subset=[prefix+'_m']).sort_values('wealth')
        assert len(w)==4 and (w[prefix+'_no']>=50).all()
        vals.append(w[prefix+'_m'].to_numpy())
    a,b=vals
    p,r,u,v=[pair.mean() for pair in np.array(vals).reshape(4,2)]
    assert np.allclose([p,r,u,v],[row.p0,row.r0,row.p1,row.r1])
    def predict(t):
        q=.001+.998*t
        odds=q/(1-q)*np.exp(.05*(row.end-row.start))
        return max(0,min(1,(odds/(1+odds)-.001)/.998))
    assert abs(100*(predict(r)-predict(p)-r+p)-row.fixed)<1e-8
    if row.variant!='lower':
        rates=[(t.top1-t.bottom1-t.top0+t.bottom0)/(t.end-t.start)
               for t in dhs.itertuples() if t.stage==row.variant and t.iso3!=row.iso]
        assert abs(np.clip(row.gap0+median(rates)*(row.end-row.start),-100,100)-row.gap0-row.drift)<1e-8
    audit.append(dict(stage=row.variant,iso=row.iso,start=row.start,end=row.end,
                      all_zero_start=not a.any(),all_zero_end=not b.any(),
                      any_boundary=((a==0)|(b==0)|(a==1)|(b==1)).any(),
                      poor_change_pp=100*(u-p),rich_change_pp=100*(v-r),
                      large_move=100*max(abs(u-p),abs(v-r))>=40,
                      max_quintile_move_pp=100*abs(b-a).max(),negative_start_gap=r<p,negative_end_gap=v<u))
audit=pd.DataFrame(audit)
audit.to_csv(out/'source_screen.csv',index=False,float_format='%.12g')
print(audit[audit.large_move|audit.all_zero_start|audit.all_zero_end].to_string(index=False))
# Every deletion within its own stage sample. Keep the historical comparator frozen.
loo=[]
for stage in stages:
    t=scores[scores.variant.eq(stage)]
    for i in t.iso:
        w=t[t.iso.ne(i)]
        d=progress[progress.iso.ne(i)] if stage=='lower' else None
        loo.append(dict(stage=stage,omit=i,n=len(w),mae_fixed=w.fixed_abs.mean(),
                        less_persistence=(w.fixed_abs-w.persist_abs).mean(),
                        less_drift=(w.fixed_abs-w.drift_abs).mean(),
                        reversals=((w.actual>0)&(w.d_logOR<0)).sum() if stage=='secondary' else None,
                        **({k:d[k].mean() for k in ('primary','conditional','total')} if d is not None else {})))
loo=pd.DataFrame(loo)
loo.to_csv(out/'influence.csv',index=False,float_format='%.12g')
print(loo.groupby('stage').agg({'less_persistence':['min','max'],'less_drift':['min','max'],
                                'primary':['min','max'],'conditional':['min','max'],'total':['min','max']}).T)
print(loo[loo.omit.eq('NPL')])
assert set(scores[scores.variant.eq('lower')].iso)==set(progress.iso)
for col in ['persist','fixed','drift']:
    for k,r in pd.read_csv(out/'scores.csv').set_index('sample').iterrows():
        t=scores[scores.variant.eq(k)]
        if not len(t) or t[col].isna().all(): continue
        assert int(r[col+'_hits'])==sum(np.sign(t[col].round(6))==np.sign(t.actual.round(6)))
for row in dhs_preds.query("model=='fixed'").itertuples():
    rec=dhs[dhs.iso3.eq(row.iso3)&dhs.stage.eq(row.stage)].iloc[0]
    probs=np.array([rec.bottom0,rec.top0])/100
    future=np.clip((expit(logit(.001+.998*probs)+.05*(rec.end-rec.start))-.001)/.998,0,1)
    assert abs(100*np.diff(future-probs)[0]-row.predicted)<1e-7
for source,d,g,r0,r1,count in [(dhs[dhs.stage.eq('secondary')],'d','absolute_pp','top0','top1',19),
                                (scores[scores.variant.eq('secondary')],'d_logOR','actual','r0','r1',8)]:
    rev=source[(source[d]<0)&(source[g]>0)]
    assert len(rev)==count and (rev[r1]>rev[r0]).all()
print('Independent forecast and cell checks passed.')
