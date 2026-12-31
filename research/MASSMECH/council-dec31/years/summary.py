"""Country-weighted direct accounting, progression and timing checks."""
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import t
import statsmodels.api as sm
from statsmodels.stats.multitest import multipletests
out=Path(__file__).resolve().parent
data=pd.read_csv(out/'windows.csv.gz')
rows=[]
effects=[]
def summarize(g,tag,fields):
    x=g.dropna(subset=fields)
    for group,z in [('gain',x[x.gain]),('stable',x[x.small]),('all',x)]:
        if not len(z):continue
        m=z.groupby('code')[fields].mean()
        rows.append(dict(edition=z.edition.iloc[0],h=z.h.iloc[0],tag=tag,group=group,systems=len(m),windows=len(z),**m.mean().to_dict()))
def contrast(g,tag,outcome,controls):
    x=g[g.gain|g.small].dropna(subset=[outcome,*controls]).copy()
    n=x.code.nunique()
    if n<10 or x[x.gain].code.nunique()<5:return
    x['exposure']=x.gain.astype(float)
    X=sm.add_constant(x[['exposure']+controls])
    weights=1/x.groupby('code').year.transform('size')
    fit=sm.WLS(x[outcome],X,weights=weights).fit(cov_type='cluster',cov_kwds={'groups':x.code},use_t=True)
    b=fit.params.exposure
    se=fit.bse.exposure
    ci=t.ppf(.975,n-1)*se
    effects.append(dict(edition=x.edition.iloc[0],tag=tag,outcome=outcome,controls=' '.join(controls),systems=n,windows=len(x),gain=x[x.gain].code.nunique(),stable=x[x.small].code.nunique(),estimate=b,lo=b-ci,hi=b+ci,p=2*t.sf(abs(b/se),n-1)))
direct=['dnet','pany','proll','prepeat','pnonrepeat','dshare','repeat_only','repeat_majority','other_rise','repeat_rise']
upper=['upper_growth','upper_rise','upper_age_growth','upper_gross_change']
grade=['first_change','final_change','fixed_change','excess','first_rise','final_rise']
for (ed,h),g in data.groupby(['edition','h']):
    for name,z in [('all',g),('flat',g[g.flat]),('tight',g[g.tight]),('clean flat',g[g.clean&g.flat]),('matched general',g[g.aligned&g.flat]),('no extreme',g[g.flat&g.dnet.abs().le(20)]),('without Cambodia',g[g.flat&g.code.ne('KHM')])]:
        summarize(z,name,direct)
    for name,z in [('grade',g[g.trace]),('grade flat',g[g.trace&g.flat]),('grade clean',g[g.trace&g.clean])]:
        summarize(z,name,grade)
        z.to_csv(out/f'grade-{ed}-{h}-{name.replace(" ","_")}.csv',index=False)
    if h!=3:continue
    for name,z in [('all',g),('flat',g[g.flat]),('both flat',g[g.flat&g.same_age]),('flat clean',g[g.flat&g.clean]),('flat no extreme',g[g.flat&g.dnet.abs().le(20)]),('flat known ages',g[g.flat&g.duration.ge(3)])]:
        keep=z[z.upper_stable]
        summarize(keep,name+' upper',upper)
        summarize(keep[keep.upper_net_ok],name+' upper net',upper+['upper_net_change'])
        summarize(keep,name+' timing',upper+['upper_now','upper_before','upper_now_rise','upper_before_rise','upper_later','upper_later_rise'])
        for y in ['reported_change','modelled_change']:
            summarize(z,name+' '+y,[y])
        controls=['year','net0','upper_current','upper_now','upper_before','upper_age_growth']
        for y in ['upper_growth','upper_rise','upper_gross_change']:
            contrast(keep,name,y,controls)
        contrast(keep[keep.upper_net_ok],name,'upper_net_change',controls)
        for y in ['upper_before','upper_now','upper_later']:
            contrast(keep,name,y,['year','net0','upper_prior_gross'])
        for y in ['reported_change','modelled_change']:
            contrast(z,name,y,['year','net0','earlier_net'])
    for k in ['prepeat','pnonrepeat','proll','pany','dshare']:
        contrast(g[g.flat],'direct',k,['year','net0','earlier_net','demographic'])
    g=g[g.flat&g.upper_stable].dropna(subset=['upper_before','upper_now','upper_later','upper_growth','upper_age_growth']).copy()
    for k in ['upper_before','upper_now','upper_growth','upper_later']:
        contrast(g,'common timing',k,['year','net0','upper_prior_gross'])
    g['acceleration']=g.upper_growth-g.upper_now
    g['acceleration_before']=g.upper_now-g.upper_before
    for k in ['acceleration','acceleration_before']:
        contrast(g,'common timing',k,['year','net0','upper_prior_gross'])
    contrast(g,'common timing','upper_growth',['year','net0','upper_prior_gross','upper_now','upper_before','upper_age_growth'])
r=pd.DataFrame(rows)
r.to_csv(out/'summary.csv',index=False)
p=pd.DataFrame(effects)
use=p.edition.eq('nov')&p.tag.eq('flat')&p.outcome.isin(['upper_growth','upper_gross_change','upper_net_change','reported_change'])
p.loc[use,'holm']=multipletests(p.loc[use,'p'],method='holm')[1]
p.to_csv(out/'effects.csv',index=False)
print(p.query("edition=='nov' and tag in ['direct','flat','common timing']")[['tag','outcome','systems','windows','gain','estimate','lo','hi','holm']].round(3).to_string(index=False))
