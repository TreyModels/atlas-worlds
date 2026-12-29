"""Post-run overlap and sensitivity checks. Export aggregate rates only."""
from pathlib import Path
import sys
from itertools import product
import numpy as np, pandas as pd, pyreadstat
from scipy.stats import t
root=Path(sys.argv[1]).expanduser()
path,=root.glob('PHPR*/PHPR82FL.DTA')
v="hv005 hv021 hv022 hv103 hv104 hv105 hv121 sh17b sh20a sh20b sh20ca sh20cb".split()
d,_=pyreadstat.read_dta(path,usecols=v)
d=d[d.hv005.gt(0)].copy()
d['grade']=d.sh17b.map({204:0,205:1,302:2,304:2,306:2,308:2})
w=d.hv005
psu=d[['hv022','hv021']].drop_duplicates().sort_values(['hv022','hv021'])
m=psu.groupby('hv022').size().to_numpy()
assert (m>1).all()
rates=[]
for l,h in [(20,22),(23,24),(25,29),(30,39)]:
    ok=d.hv103.eq(1)&d.hv105.between(l,h)&d.grade.isin([0,1])
    if ok.sum()>=100 and d.hv021[ok].nunique()>=20 and d.grade[ok].value_counts().reindex([0,1],fill_value=0).min()>=10:
        rates.append([l,h,100*(w[ok]*d.grade[ok]).sum()/w[ok].sum()])
pd.DataFrame(rates,columns=['age_from','age_to','old_diploma_percent_of_codes_204_205']).to_csv('old_codes.csv',index=False,float_format='%.3f')
exposure=d.sh20ca.eq(1)|d.sh20cb.eq(1)
sg=d.sh20b.eq(1)&exposure
known=d.sh20b.eq(0)|(d.sh20b.eq(1)&(exposure|(d.sh20ca.eq(0)&d.sh20cb.eq(0))))
published=pd.read_csv('ndhs.csv')
out=[]
for name,y,ok in [('PhilHealth_paying',d.sh20a.eq(1),d.sh20a.between(1,5)),('SSS_or_GSIS',sg,known)]:
 for ages,sample in [(range(20,25),'all'),(range(20,24),'no_attendance'),(range(23,25),'all')]:
    dom=ok&d.hv103.eq(1)&d.hv105.isin(ages)
    if sample=='no_attendance':dom&=d.hv121.eq(0)
    z=[];enough=True
    for g in range(3):
        r=dom&d.grade.eq(g)
        if min((r&y).sum(),(r&~y).sum())<10 or r.sum()<100 or d.loc[r,'hv021'].nunique()<20:enough=False
        for a,s in product(ages,[1,2]):
            u=r&d.hv105.eq(a)&d.hv104.eq(s)
            if u.sum()<20: enough=False
            z.extend([w*u*y,w*u])
    if not enough: continue
    panel=pd.concat(z,axis=1).groupby([d.hv022,d.hv021],sort=True).sum().to_numpy()
    assert len(panel)==m.sum()
    def f(array):
        x=array.reshape(-1,3,len(ages)*2,2)
        p=100*(x[:,:,:,0]/x[:,:,:,1]).mean(axis=2)
        return np.column_stack([p,p[:,1]-p[:,0],p[:,2]-p[:,0],p[:,2]-p[:,1]])
    total=panel.sum(axis=0)
    means=f(total)[0]
    var=np.zeros(6)
    idx=0
    for n in m:
        block=panel[idx:idx+n]
        idx+=n
        reps=f(total+(block.sum(axis=0)-n*block)/(n-1))
        var+=(n-1)/n*np.sum((reps-means)**2,axis=0)
    err=t.ppf(.975,m.sum()-len(m))*np.sqrt(var)
    if len(ages)==5:
        orig=published[(published['sample']=='all')&(published.outcome==name)]
        assert np.allclose(means[:3],[orig.ref_pct.iloc[0],orig.ref_pct.iloc[1],orig.g12_pct.iloc[0]],atol=1e-4)
        assert np.allclose(np.sqrt(var[-2:]),orig.jack_se,rtol=.00001)
    for j,label in enumerate(['G10','old','G12','old_minus_G10','G12_minus_G10','G12_minus_old']):
        out.append([name,sample,ages.start,ages.stop-1,label,means[j],means[j]-err[j],means[j]+err[j]])
pd.DataFrame(out,columns=['outcome','sample','age_from','age_to','measure','estimate','lo','hi']).to_csv('overlap.csv',index=False,float_format='%.3f')
