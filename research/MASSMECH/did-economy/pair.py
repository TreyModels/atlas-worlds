from econ import *
from scipy.spatial.distance import cdist
def compare(z,desc,mode,ca,cb,tag):
    z=z[z.arm.isin([ca,cb])].copy()
    if mode=='region':key=['year','region']
    else:key=['year']
    if mode=='matched':
        z=z.dropna(subset=['initial','income','trend','school0','economic_trend','school_trend'])
        groups=[]
        for yr,h in z.groupby('year'):
            a=h[h.arm==ca]
            b=h[h.arm==cb]
            if len(a)==0 or len(b)==0:continue
            vars=['initial','income','trend','school0','economic_trend','school_trend']
            scale=z[vars].std().clip(lower=.01)
            dist=cdist(a[vars]/scale,b[vars]/scale,metric='sqeuclidean')
            dist[np.abs(a.income.to_numpy()[:,None]-b.income.to_numpy()[None,:])>100]=np.inf
            dist[np.abs(a.school0.to_numpy()[:,None]-b.school0.to_numpy()[None,:])>20]=np.inf
            ix=np.argsort(dist,axis=1,kind='stable')[:,:3]
            i,j=np.nonzero(np.isfinite(np.take_along_axis(dist,ix,axis=1)))
            if not len(i):continue
            aa=a.iloc[np.unique(i)].copy()
            bb=b.iloc[ix[i,j]].copy()
            aa['match']=aa.code+'_'+str(yr)
            bb['match']=a.code.to_numpy()[i]+'_'+str(yr)
            groups.extend([aa,bb])
        if not groups:return None
        z=pd.concat(groups)
        key=['match']
    z=z[z.groupby(key).arm.transform('nunique')==2].copy()
    a=z[z.arm==ca].copy()
    b=z[z.arm==cb].copy()
    na,nb=a.code.nunique(),b.code.nunique()
    if min(na,nb)<4:return None
    a['w']=1/na/a.groupby('code').code.transform('size')
    b['w']=b.set_index(key).index.map(a.groupby(key).w.sum())/b.groupby(key).code.transform('size')
    assert np.isclose(b.w.sum(),1)
    rec=dict(**desc,method=mode,contrast=tag,treated=na,controls=nb,periods=len(a),control_periods=len(b))
    for k in ['prior','during','after','early','initial','income','school0','economic_trend','school_trend']:
        if k in z and z[k].notna().all():
            rec[k+'_A']=a[k]@a.w
            rec[k+'_B']=b[k]@b.w
            rec[k]=rec[k+'_A']-rec[k+'_B']
    z['change']=z.after-z.prior
    z['during_change']=z.during-z.prior
    if 'early' in z:z['placebo']=z.prior-z.early
    for k in ['change','during_change','placebo','prior','after','during']:
        if k not in z:continue
        u=z[z.arm==ca].copy()
        v=z[z.arm==cb].copy()
        u['w']=a.w.to_numpy()
        v['w']=b.w.to_numpy()
        est=u[k]@u.w-v[k]@v.w
        rec[k]=est
        ref=v.groupby(key)[k].mean()
        u['score']=u.w*(u[k]-u.set_index(key).index.map(ref)-est)
        v['score']=-v.w*(v[k]-v.set_index(key).index.map(ref))
        scores=pd.concat([u,v]).groupby('code').score.sum()
        n=len(scores)
        se=np.sqrt((scores**2).sum()*n/(n-1))
        if min(na,nb)>=8 and se>1e-10:
            crit=student.ppf(.975,min(na,nb)-1)
            rec[k+'_lo']=est-crit*se
            rec[k+'_hi']=est+crit*se
            rec[k+'_p']=2*student.sf(abs(est/se),min(na,nb)-1)
    return rec
def pair(h,school,economy='gdp_pc',rule='base',sample='all',lead=False,ys=None,modes=['year','matched']):
    a,at=windows(h)
    a['arm']=group(at,economy,school,rule)
    a['school0']=at(school,0)
    a['income']=at('gdp_pc',0)
    a['school_trend']=at(school,0)-at(school,-1)
    a['economic_trend']=at(economy,0)-at(economy,-1)
    valid=support(at,school)&a.arm.notna().to_numpy()
    if sample=='LMIC':valid&=a.lmic.to_numpy()
    if sample=='low':valid&=a.low.to_numpy()
    if sample=='middle':valid&=a['class'].str.contains('middle',na=False).to_numpy()
    if lead:valid&=np.isfinite(at(economy,-2))&np.isfinite(at(school,-2))
    a=a.loc[valid].copy()
    results=[]
    for y in (ys or main):
        if y in [school,economy]:continue
        z=a.copy()
        if y in observed:
            v=observed_intervals(y,h,lead)
            z=z.merge(v,on=['code','year'])
            z['initial']=z[y]
        else:
            z['initial']=at(y,0)[valid]
            z['prior']=(at(y,0)-at(y,-1))[valid]
            z['during']=(at(y,1)-at(y,0))[valid]
            z['after']=(at(y,2)-at(y,1))[valid]
            if lead:z['early']=(at(y,-1)-at(y,-2))[valid]
        z['trend']=z.prior
        z=z.dropna(subset=['prior','during','after'])
        if z.empty:continue
        meta=dict(horizon=h,school=school,economy=economy,rule=rule,sample=sample,lead_sample=lead,outcome=y,unit=unit(y))
        for mode in modes:
            for ca,cb,tag in [(3,2,'school_when_growing'),(1,0,'school_when_flat'),(3,1,'growth_with_school'),(2,0,'growth_without_school'),(3,0,'both_vs_neither')]:
                r=compare(z,meta,mode,ca,cb,tag)
                if r:results.append(r)
    return results
if __name__=='__main__':
    rows=[]
    for h in [2,3,5]:
        for school in ['primary_completion','lower_completion','upper_completion','tertiary_gross','upper_gross','lower_gross','primary_gross']:
            print(h,school,flush=True)
            if h==2:
                rows+=pair(h,school,ys=[y for y in observed if y!='formal_rate'],modes=['year','bin'] if False else ['year'])
            else:
                rows+=pair(h,school,ys=[y for y in observed if y!='formal_rate']+main[:14],modes=['year','matched'])
                rows+=pair(h,school,lead=True,ys=main[:14],modes=['year','matched'])
                rows+=pair(h,school,sample='LMIC',ys=main[:14],modes=['year','matched'])
    z=corrected(pd.DataFrame(rows))
    z.to_csv('pairs.csv.gz',index=False)
    print(len(z),z.change_p.count(),sum(z.change_holm<.05))
