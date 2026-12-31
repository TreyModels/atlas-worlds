from match import *
from scipy.stats import binomtest
# A labour shift is a joint change in national shares. It need not be the same workers changing jobs.
def series(st,h):
    a,at=windows(h)
    a['school']=at(st,0)
    a['income']=at('gdp_pc',0)
    a['education_pre']=at(st,0)-at(st,-1)
    a['income_pre']=at('gdp_pc',0)-at('gdp_pc',-1)
    a['farm0']=at('farm_share',0)
    a['wage0']=at('wage_share',0)
    a['school_change']=at(st,1)-at(st,0)
    a['income_change']=at('gdp_pc',1)-at('gdp_pc',0)
    for k in [st,'wage_share','farm_share','farm_growth','wage_growth','nonfarm_growth','employment_growth','urban_share','gdp_pc','wage_rate','farm_rate']:
        for j,n in enumerate(['lead','prior','during','after','later'],start=-2):
            a[k+'_'+n]=at(k,j+1)-at(k,j)
    a['f']=a.farm_share_during
    a['w']=a.wage_share_during
    a['nf']=a.nonfarm_growth_during
    a['fc']=a.farm_growth_during
    a['wc']=a.wage_growth_during
    a['shift']=((a.f<0)&(a.w>0))
    a['strong']=((a.f<=-1)&(a.w>=1))
    a['count_shift']=((a.fc<0)&(a.wc>0))
    a['flat']=((a.f>=0)&(a.w<=0))
    a['school_expands']=a.school_change.ge(3 if st.endswith('gross') else 2)
    a['school_flat']=a.school_change.le(0)
    a['status']=np.select([a['shift']&a.school_expands,a['shift']&a.school_flat,~a['shift']&a.school_expands,~a['shift']&a.school_flat],['both','shift_only','school_only','neither'],'intermediate')
    a=a[support(at,st)].dropna(subset=['f','w','fc','wc','school','income','income_pre','education_pre','school_change',st+'_after'])
    return a
def estimates(z,level,h,scope,kind,flag0,y,method,cal,baseline,prior):
    q=z.copy()
    q['arm']=flag0.loc[q.index]
    q=q.dropna(subset=['arm',y+'_prior',y+'_during',y+'_after'])
    if prior:q=q.dropna(subset=[y+'_lead'])
    if len(q)==0:return []
    q['arm']=q.arm.astype(int)
    if method=='year':
        q=q[q.groupby('year').arm.transform('nunique')==2].copy()
        if q.empty:return []
        a=q[q.arm==3].copy()
        b=q[q.arm==2].copy()
        a['wt']=1/a.code.nunique()/a.groupby('code').code.transform('size')
        b['wt']=b.year.map(a.groupby('year').wt.sum())/b.groupby('year').code.transform('size')
        q=pd.concat([a,b])
        q['set']=q.year
    else:
        q=match(q,(3,2),cal,baseline,region=(method=='region'))
    if q.empty:return []
    meta=dict(stage=level,horizon=h,sample=scope,design='timing',variant=method,arms='32',direction=kind,earlier_sample=prior)
    return analyze(q,(3,2),meta,[y])
def test_timing():
    rows=[]
    for level in levels:
        for h in [3,5]:
            d=series(level,h)
            for sample,z in subsets(d).items():
                if sample=='high' and level!='upper_completion':continue
                for label,treat,control in [
                    ('shares',z['shift'],~z['shift']),
                    ('large share shift',z.strong,z.flat),
                    ('farm counts down and wage counts up',z.count_shift,~z.count_shift),
                    ('both shares and counts',z['shift']&z.count_shift,~z['shift']),
                    ('farm share falls',z.f<0,z.f>=0),
                    ('wage share rises',z.w>0,z.w<=0),
                    ('wage jobs rise',z.wc>0,z.wc<=0),
                    ('nonfarm jobs rise',z.nf>0,z.nf<=0),
                    ('school first',z.school_expands,z.school_flat)]:
                    if label=='school first':
                        ys=['farm_share','wage_share','farm_growth','wage_growth','nonfarm_growth','urban_share']
                    else:ys=[level]
                    arm=pd.Series(np.select([treat,control],[3,2],np.nan),index=z.index)
                    for y in ys:
                        for mode,cal,base0 in [('year',(40,10),'levels'),('matched',(40,10),'levels'),('trend',(40,10),'trend'),('labour',(40,10),'labour'),('region',(40,10),'levels')]:
                            if label not in ['shares','farm counts down and wage counts up','school first'] and mode not in ['year','matched']:continue
                            if level not in ['upper_completion','upper_gross'] and mode in ['trend','labour','region']:continue
                            if sample in ['high','lower_middle','upper_middle'] and mode not in ['year','matched']:continue
                            if mode=='year' and label=='school first' and y not in ['farm_share','wage_share','farm_growth','wage_growth','nonfarm_growth','urban_share']:continue
                            for earlier in [True,False]:
                                if not earlier and mode not in ['year','matched']:continue
                                rows+=estimates(z,level,h,sample,label,arm,y,mode,cal,base0,earlier)
                print(level,h,sample,flush=True)
    f=pd.DataFrame(rows)
    pp=f.change_p.fillna(1).to_numpy()
    rank=np.argsort(pp)
    f['holm']=np.minimum(1,np.maximum.accumulate(pp[rank]*np.arange(len(pp),0,-1)))[np.argsort(rank)]
    f['by']=false_discovery_control(pp,method='by')
    f.to_csv(out/'timing.csv.gz',index=False)
    print('timing',len(f),f.change_p.count(),sum(f.holm<.05))
def ordered():
    rows=[]
    details=[]
    # First observed episodes in a common, fixed starting window, with the first spell required to be at risk.
    for level in levels:
        for h in [3,5]:
            d=series(level,h)
            for scope,z in subsets(d).items():
                for start in [2001,2004,2007]:
                    for kind in ['shares','counts','large']:
                        w=z[z.year.between(start,start+3*h)].copy()
                        if w.empty:continue
                        for code,q in w.groupby('code'):
                            q=q.sort_values('year')
                            if len(q)!=3*h+1:continue
                            x=q.school_expands
                            t=q['shift' if kind=='shares' else 'count_shift' if kind=='counts' else 'strong']
                            # Exclude left-censored episodes with either change under way at the first date.
                            if x.iloc[0] or t.iloc[0]:continue
                            if not x.any() or not t.any():continue
                            sy=int(q.loc[x,'year'].iloc[0])
                            jy=int(q.loc[t,'year'].iloc[0])
                            order='shift first' if jy+h<=sy else 'school first' if sy+h<=jy else 'overlap'
                            details.append(dict(stage=level,horizon=h,sample=scope,origin=start,definition=kind,code=code,shift=jy,school=sy,order=order))
    df=pd.DataFrame(details)
    df.to_csv(out/'first_dates.csv',index=False)
    for key,g in df.groupby(['stage','horizon','sample','origin','definition']):
        n0=(g.order=='shift first').sum()
        n1=(g.order=='school first').sum()
        rows.append(dict(zip(['stage','horizon','sample','origin','definition'],key),countries=len(g),shift_first=n0,school_first=n1,overlap=len(g)-n0-n1,p=binomtest(n0,n0+n1).pvalue if n0+n1 else np.nan))
    pd.DataFrame(rows).to_csv(out/'first_order.csv',index=False)
if __name__=='__main__':
    ordered()
    test_timing()
